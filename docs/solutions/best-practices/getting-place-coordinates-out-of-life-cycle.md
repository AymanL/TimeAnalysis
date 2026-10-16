---
title: "Getting place coordinates and history out of Life Cycle: the CSV export has none, the database does"
date: 2026-10-05
last_updated: 2026-10-16
module: life cycle data import
component: tooling
problem_type: best_practice
severity: medium
applies_when:
  - "A feature needs coordinates for the places in a Life Cycle (com.northcube.life) history, and only the CSV export is at hand"
  - "Someone proposes geocoding the street text in the export's LOCATION column"
  - "Visit counts or time per place are computed by summing Life Cycle's activity rows"
  - "A full iPhone backup is about to be made or read for one app's data"
symptoms:
  - "LC_export.csv has name, times and a street name, but no latitude or longitude"
  - "Time at Home came out at 678 days of a 735-day history"
tags:
  - life-cycle
  - ios-backup
  - sqlite
  - geocoding
  - data-import
  - privacy
related_components:
  - development_workflow
---

# Getting place coordinates and history out of Life Cycle: the CSV export has none, the database does

## Context

DayTrace (a sibling repo, `../DayTrace`) replaces Life Cycle and needs its places with real coordinates. The CSV export (`data/LC_export.csv`) cannot supply them. Its columns are start and end in UTC and local time, duration, name, location and note, and `LOCATION` is street text only: 230 distinct strings, median 12 characters, almost never a number or a city. Geocoding "Rue Example" without a city is a guess, and a wrong guess mislabels real visits. Life Cycle's own settings have no other export.

## Guidance

1. **Read the app's database from an iPhone backup.** Life Cycle keeps everything in `Library/life.db` (app domain `AppDomain-com.northcube.life`; `lifed.db` holds only a log table). Nothing about this is in the CSV, but the data is complete: places with coordinates, 4,700 raw visits, activities, sleep events and about 88,000 motion rows.
2. **Make the backup with `idevicebackup2`, not by reading Finder's folder.** `~/Library/Application Support/MobileSync/Backup` is blocked for a terminal by macOS (it needs Full Disk Access; do not work around it). `idevicebackup2 backup --full <dir>` (libimobiledevice) writes to any folder you choose. The first backup copies the whole phone (9.8 GB here, unencrypted) and sits at about 1.6 MB until the phone is unlocked and the passcode entered. The Mac's internal disk was 99% full, so the target was an external SSD, outside every git repo: `/Volumes/SSD/iPhoneBackup`. Later backups to the same folder (`idevicebackup2 -u <UDID> backup <dir>`, UDID from `idevice_id -l`) are incremental and take a few minutes.
3. **Find the file through `Manifest.db`, then keep only that file.** `select fileID from Files where domain='AppDomain-com.northcube.life' and relativePath='Library/life.db'`; the file is at `<first two characters of fileID>/<fileID>`. Copy `life.db` (8 MB) into the ignored `data/lifecycle/`, dated (`life-YYYY-MM-DD.db`) so each pull sits beside the earlier ones. The backup itself is kept on the SSD between pulls, by the owner's choice (16 Oct 2026), so the weekly comparison can back up incrementally. It contains everything on the phone, not just this app: it stays outside every git repo, only the latest backup is kept, and nothing is read from it beyond Life Cycle's two files.
4. **Ask the owner before reading the backup, naming what will be read and where it will be written.** In this session the harness blocked writing the extracted data until the owner said to go ahead. A backup is a sensitive source even when the target app is the owner's own.
5. **Map the schema once.** `LocationPosition` holds latitude, longitude, accuracy and `activityTypeId`, and `ActivityType.name` is the place's real name (Home, Work, Salat). `LocationName` holds the 230 street names. `Activity.locationId` points at `LocationPosition.id` (5,366 rows), which gives usage per position. `Visit` has raw visits with coordinates from October 2024.
6. **Never sum activity durations per position as they are.** A Home block already spans the night, and the Sleep block sits inside it, so adding both counted that time twice: Home read 678 days of a 735-day history, and 490 days once Sleep (`activityTypeId = 2`) was excluded from both the visit count and the time. The same overlap exists between a place block and the trips inside it.
7. **Expect several positions per name, and weight them.** 945 positions existed, 375 had real use. Dedupe within the match radius (100 m), let the most visited name claim a spot first, skip clashes between different names instead of guessing (27 here), and skip positions with accuracy above 150 m (accuracy reaches 2,000 m).
8. **Remember what the motion table is.** `Motion` has a row only when the state changes, and only from July 2026; visits and activities go back to October 2024. A phone lying still all night writes nothing, which matters for any logic that treats "no rows" as stillness (see the backtest notes in `../DayTrace/README.md`).

## Why This Matters

Without the database, the choices are guessing coordinates from street text, or naming 230 places by hand. With it, 272 places arrived named with exact positions and usage, and the same file later supported a backtest of DayTrace's logic against two years of Life Cycle's own labels. The double-counting trap is easy to miss because every individual number looks plausible until the totals are compared with the length of the history.

## When to Apply

- Before adding any geocoding of the CSV's `LOCATION` column.
- When seeding or tuning anything from Life Cycle history: re-run `../DayTrace/Tools/extract_lifecycle_places.py` on a copy already in `data/lifecycle/` instead of making another backup.
- When the latest weeks are needed (comparing DayTrace with Life Cycle), make a fresh incremental backup: see [Comparing a week of DayTrace with Life Cycle](../workflow-issues/weekly-daytrace-vs-life-cycle-comparison.md), which also maps the `Activity`, `ActivityType` and `ActivityCategory` columns the comparison reads.
- When Life Cycle updates: the schema was read from version 3.2.7; re-check table names before trusting the extractor.

## Examples

Extraction (the tool reads the database read-only and writes a git-ignored seed file):

```bash
python3 ../DayTrace/Tools/extract_lifecycle_places.py data/lifecycle/life.db data/LC_places.json
```

Sanity check that caught the double count: total place time should be below the length of the history (629 of about 735 days after the fix; 837 days, more than the history itself, before it).
