---
name: gme-dtcc-daily
description: Scan DTCC SEC daily equities records for GameStop common-stock and warrant derivative events, preserve matching records, and summarize NEWT, MODI, CORR and TERM activity with source provenance.
---

# GME DTCC daily review

Run a bounded daily scan, not a census of outstanding swaps. Use the bundled standard-library Python script for extraction rather than asking a model to read millions of rows.

Use Python 3.11+ with a system time zone database or installed tzdata. No specific model is required. Resolve the script path from this skill folder and run in the chosen output project.

## Storage and download notification

Run from the intended research project, or pass its directory with `--base`.

Before downloading, tell the user the requested date and that raw downloads will be saved under the project's **To be discarded** folder. All downloaded ZIPs, CSVs, partial responses and optional extracted raw files belong there, never in Findings. The script streams the CSV without extracting it. Keep compact matched native records, CSVs, manifests and reports under **Findings**. Do not delete or trash downloads automatically: the folder is a staging area for the user to discard them. State the actual download/copied archive path and size when finished. If reusing a supplied archive, say it is being copied instead of claiming a new download.

## Run

Resolve “yesterday” in UTC by default, or in the requested IANA zone with `--timezone` and state its calendar date. Honor explicit dates. For a range, run each calendar date separately and list missing dates; do not silently substitute the preceding business day. No recurring schedule is created merely by invoking this skill.

```sh
python3 "/path/to/gme-dtcc-daily/scripts/scan.py" --date YYYY-MM-DD --timezone UTC
```

`--archive /absolute/path/file.zip` reuses an existing archive, copying it into the discard folder. `--base /absolute/path` is for explicitly requested alternative output locations or isolated tests. Run the command with filesystem/network permission when required by the environment; a failed permission/download is not a zero-match scan.

Primary page: https://pddata.dtcc.com/ppd/secdashboard → Cumulative Reports → Equities.

Script source: `https://kgc0418-tdw-data-0.s3.amazonaws.com/sec/eod/SEC_CUMULATIVE_EQUITIES_YYYY_MM_DD.zip`.
If unavailable, inspect the official dashboard for the requested date and alternate official download route. Retry at most twice; report unresolved missing coverage. Preserve error manifests/partial responses in their designated locations. Never treat HTTP failure, invalid ZIP, unexpected source date or missing schema as absence of swaps.

## Identity and classification

- Common stock: ISIN `US36467W1099`, CUSIP `36467W109`.
- Warrants: ISIN `US36467W1172`, CUSIP `36467W117`.
- CONFIRMED requires an exact identifier in the underlier ID fields. Common stock and warrants must stay separate.
- `GME.N` is the NYSE Reuters/LSEG common-stock code; current script retains ticker/name-only matches as POSSIBLE pending record identifier-source validation. Do not describe it as a different share class. Validate a mapping before upgrading classification and record the source.
- Warrant ticker variants such as GME.WS or GME WT are separate POSSIBLE warrant matches, never silently classified as common stock.
- A name elsewhere in a row is not sufficient; the scanner checks underlier fields. Undisclosed basket constituents and events omitting target identifiers can be missed.

## Verify and explain

Read the manifest and matched outputs before answering. Require COMPLETE status, correct archive member/date, SHA256, all-row count and usable columns. Report confirmed and possible counts separately by instrument and action; include zero NEWT when applicable. Inspect conflicts flagged in `conflicting_event_ids` before treating counts as unique events. Exact duplicate rows are removed; materially different revisions are preserved.

For requested NEWT timing, use Execution Timestamp and show the original timestamp and its conversion in the selected time zone. Report the zone from the manifest. Event timestamp is not repository receipt time. NEWT does not by itself prove a newly created economic arrangement; compare its execution/effective date. MODI/CORR/TERM refer to lifecycle reports, not additional independent positions. Follow Original Dissemination Identifier for investigation, but do not infer which specific report a CORR corrects from timing alone.

Never add repeated lifecycle notionals or different currencies as exposure. Preserve cap/placeholder values as text; do not infer price from rounded/capped amounts. Distinguish notional, quantity, market value and actual hedge shares. A 9999 expiration is not literal economic maturity. Compare warrant terms before interpreting derivative expirations beyond underlying warrant maturity. Do not infer parties, long/short direction, manipulation or price causation from these rows.

Each run has a unique directory: reruns cannot overwrite history. Revised daily archives are separate snapshots, not additional trading volume. A full cross-day lifecycle or chain-only search is additional work; label the ordinary screen's limits rather than claiming it performs one.

Return a compact count table, notable verified fields, links to stock/warrant CSVs and findings, coverage limitations, and raw download location/size. Keep full native matched rows and manifest so findings survive disposal of the large archive. The scan is on demand unless the user separately requests scheduling.
