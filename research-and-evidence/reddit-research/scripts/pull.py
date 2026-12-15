#!/usr/bin/env python3
"""Collect local Reddit snapshots from the public Arctic Shift archive."""

import argparse
from datetime import date, datetime, timezone
import heapq
import json
import os
from pathlib import Path
import re
import ssl
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener

API = "https://arctic-shift.photon-reddit.com/api"
PAGE_SIZE = 100
MAX_RESPONSE = 16 * 1024 * 1024
POST_FIELDS = "id,subreddit,title,selftext,score,num_comments,created_utc,over_18,author"
COMMENT_FIELDS = "id,body,score,created_utc,author,link_id"
SUB_FIELDS = "display_name,created_utc,over18,subscribers"
REMOVED = {"[deleted]", "[removed]"}
SUBREDDIT = re.compile(r"[A-Za-z0-9_]{2,32}")
NICHE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
REDDIT_ID = re.compile(r"[0-9a-z]{1,16}")


class ArchiveError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class ArcticShift:
    def __init__(self):
        context = ssl.create_default_context()
        paths = ssl.get_default_verify_paths()
        system_ca = Path("/etc/ssl/cert.pem")
        # Some framework Python installs lack their own CA bundle.
        if not (paths.cafile or paths.capath) and system_ca.is_file():
            context.load_verify_locations(cafile=str(system_ca))
        self.opener = build_opener(NoRedirect(), HTTPSHandler(context=context))
        self.next_request = 0

    def get(self, endpoint, **params):
        time.sleep(max(0, self.next_request - time.monotonic()))
        request = Request(
            f"{API}/{endpoint}?{urlencode(params)}",
            headers={"Accept": "application/json", "User-Agent": "codex-reddit-research/1.0"},
        )
        try:
            with self.opener.open(request, timeout=30) as response:
                payload = response.read(MAX_RESPONSE + 1)
        except HTTPError as error:
            with error:
                if error.code == 429:
                    reset = error.headers.get("Retry-After") or error.headers.get("X-RateLimit-Reset", "")
                    wait = f" (retry after {reset} seconds)" if reset.isdecimal() and len(reset) <= 8 else ""
                    raise ArchiveError(f"Arctic Shift rate limit reached{wait}. Resume the same pull later.") from error
                raise ArchiveError(f"Arctic Shift returned HTTP {error.code} for {endpoint}.") from error
        except (URLError, OSError) as error:
            if isinstance(getattr(error, "reason", error), ssl.SSLCertVerificationError):
                raise ArchiveError("TLS verification failed. Check Python's trusted certificate bundle.") from error
            raise ArchiveError(f"Could not reach Arctic Shift for {endpoint}. Resume the same pull later.") from error
        finally:
            self.next_request = time.monotonic() + 0.75
        if len(payload) > MAX_RESPONSE:
            raise ArchiveError(f"Arctic Shift response exceeded the size limit for {endpoint}.")
        try:
            result = json.loads(payload)
        except (ValueError, UnicodeError) as error:
            raise ArchiveError(f"Arctic Shift returned invalid JSON for {endpoint}.") from error
        rows = result.get("data") if isinstance(result, dict) and not result.get("error") else None
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise ArchiveError(f"Arctic Shift returned an unexpected response for {endpoint}.")
        return rows


def parse_subreddit(value):
    value = value.lower().removeprefix("r/").removeprefix("/r/")
    if not SUBREDDIT.fullmatch(value):
        raise argparse.ArgumentTypeError("use a subreddit name such as r/espresso")
    return value


def parse_niche(value):
    if len(value) > 64 or not NICHE.fullmatch(value):
        raise argparse.ArgumentTypeError("use a kebab-case niche key up to 64 characters")
    return value


def bounded_integer(minimum, maximum):
    def parse(value):
        number = int(value)
        if not minimum <= number <= maximum:
            raise argparse.ArgumentTypeError(f"use an integer from {minimum} to {maximum}")
        return number

    return parse


def subreddit_info(api, subreddit):
    rows = api.get("subreddits/search", subreddit=subreddit, limit=1, fields=SUB_FIELDS)
    return next((row for row in rows if str(row.get("display_name", "")).lower() == subreddit), None)


def utc_seconds(day):
    return int(datetime(day.year, day.month, day.day, tzinfo=timezone.utc).timestamp())


def month_ranges(start, end):
    while start < end:
        if start.month == 12:
            boundary = date(start.year + 1, 1, 1)
        else:
            boundary = date(start.year, start.month + 1, 1)
        next_start = min(end, boundary)
        yield start, next_start
        start = next_start


def post_rows(api, subreddit, start, end):
    first, before = utc_seconds(start), utc_seconds(end)
    cursor = first - 1
    seen = set()
    while True:
        page = api.get("posts/search", subreddit=subreddit, after=cursor, before=before,
                       sort="asc", limit=PAGE_SIZE, fields=POST_FIELDS)
        previous = cursor
        for row in page:
            stamp = row.get("created_utc")
            post_id = row.get("id")
            if type(stamp) is not int or not isinstance(post_id, str) or not REDDIT_ID.fullmatch(post_id):
                raise ArchiveError(f"Arctic Shift returned an invalid post record for r/{subreddit}.")
            if stamp < previous:
                raise ArchiveError(f"Arctic Shift returned posts out of order for r/{subreddit}.")
            previous = stamp
            if first <= stamp < before and post_id not in seen:
                if str(row.get("subreddit", "")).lower() != subreddit:
                    raise ArchiveError(f"Arctic Shift returned a post outside r/{subreddit}.")
                seen.add(post_id)
                yield row
        if len(page) < PAGE_SIZE:
            return
        # Revisit the boundary second so a page split cannot silently discard its other posts.
        if previous - 1 <= cursor:
            raise ArchiveError(f"Pagination stalled for r/{subreddit} near Unix second {previous}. "
                               "This slice was not saved.")
        cursor = previous - 1


def integer(value):
    return value if type(value) is int else 0


def usable_text(text):
    return isinstance(text, str) and text.strip().lower() not in REMOVED


def excluded_author(value):
    return isinstance(value, str) and value.lower() in {"automoderator", "[deleted]"}


def ranked_posts(api, subreddit, start, end, args):
    posts_seen = 0

    def eligible():
        nonlocal posts_seen
        for row in post_rows(api, subreddit, start, end):
            posts_seen += 1
            if (row.get("over_18") is not True and not excluded_author(row.get("author"))
                    and usable_text(row.get("title")) and row["title"].strip()
                    and (row.get("selftext") is None or usable_text(row["selftext"]))
                    and integer(row.get("score")) >= args.min_score):
                yield row

    def rank(row):
        return (integer(row.get("score")) + integer(row.get("num_comments")),
                row["created_utc"], row["id"])

    posts = heapq.nlargest(args.top_per_month, eligible(), key=rank)
    return posts, posts_seen


def top_comments(api, post_id, thread_url, count):
    if count == 0:
        return [], 0
    link_id = f"t3_{post_id}"
    rows = api.get("comments/search", link_id=link_id, sort="desc", limit=PAGE_SIZE, fields=COMMENT_FIELDS)
    comments = {}
    for row in rows:
        comment_id = row.get("id")
        body = row.get("body")
        if (isinstance(comment_id, str) and REDDIT_ID.fullmatch(comment_id) and usable_text(body)
                and body.strip() and not excluded_author(row.get("author"))
                and row.get("link_id", link_id) in (link_id, post_id)):
            comments[comment_id] = {
                "id": comment_id, "body": body, "score": integer(row.get("score")),
                "created_utc": row.get("created_utc"), "link": f"{thread_url}{comment_id}/",
            }
    return heapq.nlargest(count, comments.values(), key=lambda row: (row["score"], row["id"])), len(rows)


def post_record(api, subreddit, row, comment_count):
    post_id = row["id"]
    link = f"https://www.reddit.com/r/{subreddit}/comments/{post_id}/"
    comments, scanned = top_comments(api, post_id, link, comment_count)
    fields = ("id", "title", "selftext", "score", "num_comments", "created_utc")
    return {
        **{key: row.get(key) for key in fields},
        "link": link,
        "archived_comments_sampled": scanned,
        "comments": comments,
    }


def snapshot_folder(repo, niche, subreddit):
    folder = repo
    for component in ("niches", niche, "arctic-shift", subreddit):
        folder = folder / component
        if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
            raise ArchiveError(f"Expected a regular archive directory under the library at {folder}.")
    return folder


def snapshot_exists(path):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ArchiveError(f"Expected a regular snapshot file at {path}.")
    return path.is_file()


def save_snapshot(path, data, refresh):
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = tempfile.NamedTemporaryFile(dir=path.parent, prefix=".pull-", mode="w",
                                         encoding="utf-8", delete=False)
    pending = Path(stream.name)
    try:
        with stream:
            json.dump(data, stream, ensure_ascii=False)
            stream.write("\n")
        if refresh:
            os.replace(pending, path)
        else:
            try:
                os.link(pending, path)
            except FileExistsError:
                if not snapshot_exists(path):
                    raise
                return False
    finally:
        pending.unlink(missing_ok=True)
    return True


def pull(api, args):
    repo = args.repo.expanduser().resolve()
    if repo.exists() and not repo.is_dir():
        raise ArchiveError("The local library path must be a directory.")
    for subreddit in dict.fromkeys(args.subs):
        folder = snapshot_folder(repo, args.niche, subreddit)
        verified = False
        for start, end in month_ranges(args.since, args.until):
            name = f"{start}_{end}_p{args.top_per_month}_c{args.comments}_s{args.min_score}.json"
            path = folder / name
            if snapshot_exists(path) and not args.refresh:
                print(f"Skipped r/{subreddit} {start} to {end} (local snapshot exists).", flush=True)
                continue
            if not verified:
                info = subreddit_info(api, subreddit)
                if info is None or info.get("over18") is not False:
                    raise ArchiveError(f"Arctic Shift did not confirm r/{subreddit} as a non-adult community.")
                verified = True
            try:
                posts, seen = ranked_posts(api, subreddit, start, end, args)
                snapshot = {
                    "source": "Arctic Shift", "subreddit": subreddit, "niche": args.niche,
                    "since": str(start), "until": str(end), "saved_at": datetime.now(timezone.utc).isoformat(),
                    "top_per_month": args.top_per_month, "comments_per_post": args.comments,
                    "min_score": args.min_score, "posts_seen": seen,
                    "posts": [post_record(api, subreddit, row, args.comments) for row in posts],
                }
                saved = save_snapshot(path, snapshot, args.refresh)
            except (ArchiveError, OSError) as error:
                raise ArchiveError(f"r/{subreddit} {start} to {end}: {error}") from error
            action = f"saved {len(posts)} of {seen} archived posts to {path}" if saved else "snapshot already saved"
            print(f"r/{subreddit} {start} to {end}: {action}.", flush=True)


def main(argv=None, *, api=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="Look up subreddit metadata in the archive")
    check.add_argument("subs", nargs="+", type=parse_subreddit)
    archive = commands.add_parser("pull", help="Save monthly samples to the local library")
    archive.add_argument("--repo", required=True, type=Path, help="Local library directory")
    archive.add_argument("--niche", required=True, type=parse_niche)
    archive.add_argument("--subs", required=True, nargs="+", type=parse_subreddit)
    archive.add_argument("--since", required=True, type=date.fromisoformat, help="First UTC day, inclusive")
    archive.add_argument("--until", type=date.fromisoformat, help="End UTC day, exclusive (default today)")
    archive.add_argument("--top-per-month", type=bounded_integer(1, 1000), default=40)
    archive.add_argument("--comments", type=bounded_integer(0, PAGE_SIZE), default=15)
    archive.add_argument("--min-score", type=int, default=5)
    archive.add_argument("--refresh", action="store_true", help="Replace any matching snapshots after a complete pull")
    args = parser.parse_args(argv)
    if args.command == "pull":
        today = datetime.now(timezone.utc).date()
        args.until = args.until or today
        if not date(2005, 1, 1) <= args.since < args.until <= today:
            parser.error("use a nonempty range from 2005 onward ending no later than today (UTC)")
    try:
        archive_api = api if api is not None else ArcticShift()
        if args.command == "check":
            for subreddit in dict.fromkeys(args.subs):
                info = subreddit_info(archive_api, subreddit)
                print(json.dumps({"subreddit": subreddit, "archive_metadata": info}, ensure_ascii=False))
        else:
            pull(archive_api, args)
    except (ArchiveError, OSError) as error:
        print(f"Archive pull stopped: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
