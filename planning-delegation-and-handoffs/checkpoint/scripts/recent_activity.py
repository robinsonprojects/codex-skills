#!/usr/bin/env python3
"""Inventory a bounded activity window; acknowledge only a reviewed snapshot."""
from __future__ import annotations
import argparse
import datetime as dt
import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

CODEX_HOME = Path(os.environ.get('CODEX_HOME', Path.home() / '.codex'))
DB_PATH = Path(os.environ.get('CHECKPOINT_DB_PATH', CODEX_HOME / 'state_5.sqlite'))
STATE_PATH = Path(os.environ.get('CHECKPOINT_STATE_PATH', CODEX_HOME / 'checkpoint/checkpoint-state.json'))

def utc_now():
    return dt.datetime.now(dt.timezone.utc)

def parse_iso(value):
    parsed = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt.timezone.utc)

def load_state():
    if not STATE_PATH.exists():
        return {}
    state = json.loads(STATE_PATH.read_text())
    if not isinstance(state, dict):
        raise ValueError('state must be a JSON object')
    if state.get('last_successful_scan'):
        parse_iso(state['last_successful_scan'])
    return state

def atomic_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.' + path.name, dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(payload, stream, indent=2)
            stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)

def recent_threads(cutoff, until):
    if not DB_PATH.is_file():
        raise ValueError(f'Codex thread database not found: {DB_PATH}')
    with sqlite3.connect(DB_PATH.resolve().as_uri() + '?mode=ro', uri=True) as conn:
        conn.row_factory = sqlite3.Row
        columns = {row[1] for row in conn.execute('pragma table_info(threads)')}
        required = {'id', 'title', 'cwd', 'updated_at', 'archived'}
        if not required <= columns:
            raise ValueError('incompatible thread database schema')
        return [dict(row) for row in conn.execute(
            'select id,title,cwd,updated_at,archived from threads '
            'where updated_at >= ? and updated_at <= ? order by updated_at desc',
            (int(cutoff.timestamp()), int(until.timestamp())))]

def acknowledge(snapshot, state):
    required = {'schema_version', 'state_before', 'state_path', 'since', 'until', 'threads', 'collection_status'}
    if not isinstance(snapshot, dict) or not required <= snapshot.keys():
        raise ValueError('not a checkpoint inventory')
    if snapshot['schema_version'] != 2 or snapshot['collection_status'] != 'complete':
        raise ValueError('cannot acknowledge incomplete collection')
    if snapshot['state_path'] != str(STATE_PATH.resolve()) or snapshot['state_before'] != state:
        raise ValueError('state changed or inventory belongs to a different state path; inventory again')
    since, until = parse_iso(snapshot['since']), parse_iso(snapshot['until'])
    if since > until or until > utc_now():
        raise ValueError('invalid inventory window')
    if state.get('last_successful_scan') and since != parse_iso(state['last_successful_scan']):
        raise ValueError('inventory skips an unreviewed window')
    threads = snapshot['threads']
    if not isinstance(threads, list) or any(not isinstance(t, dict) or not isinstance(t.get('id'), str)
            or not isinstance(t.get('updated_at'), (int, float))
            or not int(since.timestamp()) <= t['updated_at'] <= int(until.timestamp()) for t in threads):
        raise ValueError('invalid inventory threads')
    atomic_json(STATE_PATH, {'schema_version': 2, 'last_successful_scan': snapshot['until'],
                            'processed_thread_ids': list(dict.fromkeys(t['id'] for t in threads))})
    print(f'Updated {STATE_PATH}; reviewed through {snapshot["until"]}')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--days', type=int, default=7)
    parser.add_argument('--format', choices=('markdown', 'json'), default='markdown')
    parser.add_argument('--inventory-out', type=Path)
    parser.add_argument('--mark-processed', action='store_true')
    parser.add_argument('--inventory', type=Path, help='Exact snapshot whose entire window was reviewed')
    args = parser.parse_args()
    if args.days <= 0:
        parser.error('--days must be positive')
    if args.mark_processed != bool(args.inventory) or (args.mark_processed and args.inventory_out):
        parser.error('acknowledgement requires --mark-processed --inventory PATH; do not combine with inventory-out')
    try:
        state = load_state()
        if args.mark_processed:
            acknowledge(json.loads(args.inventory.read_text()), state)
            return 0
        until = utc_now()
        since = parse_iso(state['last_successful_scan']) if state.get('last_successful_scan') else until - dt.timedelta(days=args.days)
        threads = recent_threads(since, until)
        snapshot = {'schema_version': 2, 'collection_status': 'complete', 'state_before': state,
                    'state_path': str(STATE_PATH.resolve()), 'since': since.isoformat(),
                    'until': until.isoformat(), 'threads': threads}
        if args.inventory_out:
            if args.inventory_out.resolve() in {STATE_PATH.resolve(), DB_PATH.resolve()}:
                raise ValueError('inventory path must differ from state and database')
            if args.inventory_out.exists():
                raise ValueError('inventory already exists; use a new snapshot filename')
            atomic_json(args.inventory_out, snapshot)
        if args.format == 'json':
            print(json.dumps(snapshot, indent=2))
        else:
            print(f'# Activity {snapshot["since"]} through {snapshot["until"]}\nThreads: {len(threads)}')
            for thread in threads:
                thread_id, project, title = (
                    json.dumps(thread[field], ensure_ascii=False) for field in ('id', 'cwd', 'title')
                )
                print(f'\n## {thread_id}\n- Project: {project}\n- Title: {title}')
        return 0
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error) as exc:
        print(f'Checkpoint failed; state not advanced: {exc}', file=sys.stderr)
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
