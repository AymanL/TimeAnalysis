---
title: "Comparing a week of DayTrace with Life Cycle: fetch both databases, score minute by minute, check with the owner"
date: 2026-10-16
category: workflow-issues
module: DayTrace vs Life Cycle weekly comparison
problem_type: workflow_issue
component: tooling
severity: medium
applies_when:
  - "The owner asks to compare this week's DayTrace timeline with Life Cycle's data"
  - "A fresh Life Cycle database is needed and only an older export is on the Mac"
  - "The WeekCompare dumper or the scoring script has to be rebuilt because it lived only in DerivedData or a scratchpad"
  - "A disagreement between DayTrace and Life Cycle is about to be blamed on DayTrace's sleep, trip or mode detection"
  - "WeekCompare output shows 0-minute blocks or a commute with an unexpected mode"
symptoms:
  - "The previous scoring script was gone with its scratchpad and had to be recovered from old Claude transcripts"
  - "WeekCompare lived only in git-ignored DayTrace/DerivedData/WeekCompare"
  - "Most disagreement minutes were sleep, where Life Cycle, not DayTrace, turned out to be wrong"
root_cause: inadequate_documentation
resolution_type: documentation_update
related_components:
  - development_workflow
tags: [daytrace, life-cycle, shadow-week, ios-backup, devicectl, sqlite, timeline-scoring, ground-truth]
---

# Comparing a week of DayTrace with Life Cycle

## Context

DayTrace (`/Volumes/SSD/GitHub/DayTrace`) is the iPhone app replacing Life Cycle. During the shadow weeks the owner asks, about once a week, for "this week's DayTrace compared with Life Cycle". The first comparison (6-11 Oct 2026, recorded in `DayTrace/docs/plans/2026-10-11-1455-feat-shadow-week-fixes-plan.md`) came out at 86% minute agreement. Its method was never written down. When the owner asked again on 16 Oct:

- the scoring script had lived only in that session's scratchpad and was gone. It had to be dug back out of old Claude transcripts (`~/.claude/projects/-Volumes-SSD-GitHub-TimeAnalysis/*.jsonl`) by grepping the Bash commands;
- the timeline dumper `WeekCompare` lives only in `DayTrace/DerivedData/WeekCompare`, which is git-ignored and disappears on a clean;
- there was no fresh Life Cycle export on the Mac (the newest was from 11 Oct), so the data had to come from a new iPhone backup.

This doc holds the whole procedure, including both tools in full, so the next run starts from here.

## Guidance

Work in a scratch directory (`$W` below). Private data stays in `TimeAnalysis/data/` (git-ignored) or the scratch directory, never in a tracked file. Per the owner's standing rule, temp files, builds and backups go on `/Volumes/SSD`.

### 1. Life Cycle's database: incremental backup, then pull two files by fileID

`~/Library/Application Support/MobileSync/Backup` is blocked by TCC ("Operation not permitted"), so back up to the SSD with libimobiledevice:

```sh
UDID=$(idevice_id -l)                  # the phone, connected and unlocked
idevicebackup2 -u "$UDID" backup /Volumes/SSD/iPhoneBackup
# incremental on top of the last backup; takes minutes, ~1900 files received, ends with "Backup Successful."
B=/Volumes/SSD/iPhoneBackup/$UDID
sqlite3 "$B/Manifest.db" "select fileID, relativePath from Files where domain like '%northcube%' \
  and (relativePath like '%life.db' or relativePath like '%lifed.db')"
# 8c597d1359fe2831109fb0f9787f3f72a360ed04  Library/life.db
# 5961f7eea56800b8ec15ad54fe62bf3ae725f7af  Library/lifed.db
D=$(date +%F)
L=/Volumes/SSD/GitHub/TimeAnalysis/data/lifecycle
cp "$B/8c/8c597d1359fe2831109fb0f9787f3f72a360ed04" "$L/life-$D.db"
cp "$B/59/5961f7eea56800b8ec15ad54fe62bf3ae725f7af" "$L/lifed-$D.db"
```

(Backup files sit under `<first two hex chars of fileID>/<fileID>`. Run the Manifest query again if the IDs ever stop matching.) The first backup of a phone is full (about 10 GB, a few minutes); later ones only send what changed, so keep `/Volumes/SSD/iPhoneBackup` between weekly runs. A backup that sits at about 1.6 MB is waiting for the owner to tap Trust and enter the passcode on the phone (session history).

Dump Life Cycle's timeline to `lc.tsv`. Times are unix seconds. `status` nonzero appears to mark a block the owner confirmed (inferred from the data, not documented by Life Cycle), and the category `Transport` marks trips:

```sh
FROM=$(date -j -f "%Y-%m-%d %H:%M" "2026-10-12 04:00" +%s)
sqlite3 -separator $'\t' "file:$L/life-$D.db?mode=ro" "select
  strftime('%Y-%m-%d %H:%M',a.timestamp,'unixepoch','localtime'),
  strftime('%Y-%m-%d %H:%M',a.timestampEnd,'unixepoch','localtime'),
  (a.timestampEnd-a.timestamp)/60, t.name, coalesce(c.name,''),
  a.status, a.source, a.locationId, coalesce(a.metaJson,'')
from Activity a join ActivityType t on t.id=a.activityTypeId
left join ActivityCategory c on c.id=t.categoryId
where a.deletedTimestamp=0 and a.timestampEnd>$FROM order by a.timestamp" > "$W/lc.tsv"
```

The scorer reads columns 0, 1, 3 (name) and 4 (category).

### 2. DayTrace's database: copy it off the phone with devicectl

```sh
DEV=<device id>                        # from `xcrun devicectl list devices` (the iPhone 12, "available (paired)")
xcrun devicectl device copy from --device "$DEV" \
  --domain-type appDataContainer --domain-identifier dev.ayman.daytrace \
  --source Documents/daytrace.sqlite --destination "$W/daytrace.sqlite"
cp "$W/daytrace.sqlite" "$W/work.sqlite"   # always work on a copy
```

The devicectl device id is not the UDID that xcodebuild and `idevicebackup2` use; look each up with its own command. Also try `Documents/daytrace.sqlite-wal` and `-shm`: when they exist they hold the most recent writes and must sit next to the copy (the 12 Oct pull had them, per session history). On 16 Oct there were none, and the resulting error 7000 is harmless.

### 3. DayTrace's merged timeline: WeekCompare

WeekCompare opens the copy through `DayStore` (the app's migrations run) and prints what the app shows: `DayStore.allSpans` passed through `BlockDerivation.merge`. If it is missing, recreate it at `/Volumes/SSD/GitHub/DayTrace/DerivedData/WeekCompare`.

`Package.swift`:

```swift
// swift-tools-version: 5.9
import PackageDescription
let package = Package(
    name: "WeekCompare",
    platforms: [.macOS(.v14)],
    dependencies: [
        .package(path: "/Volumes/SSD/GitHub/DayTrace/Packages/DayTraceCore"),
        .package(path: "/Volumes/SSD/GitHub/DayTrace/Packages/DayTraceStore"),
    ],
    targets: [.executableTarget(name: "WeekCompare", dependencies: ["DayTraceCore", "DayTraceStore"])]
)
```

`Sources/WeekCompare/main.swift`:

```swift
import Foundation
import DayTraceCore
import DayTraceStore

// Usage: WeekCompare <copy of daytrace.sqlite> <now unix> <from unix> [to unix]  — with 4 args, list raw spans in the window
let a = CommandLine.arguments
let store = try DayStore(path: a[1])
let now = Date(timeIntervalSince1970: Double(a[2])!), from = Date(timeIntervalSince1970: Double(a[3])!)
let config = DayConfig()
let spans = try store.allSpans(now: now, config: config)
let f = DateFormatter(); f.dateFormat = "yyyy-MM-dd HH:mm"; f.timeZone = config.timeZone
if a.count > 4 {
    let to = Date(timeIntervalSince1970: Double(a[4])!)
    for s in spans.sorted(by: { $0.start < $1.start }) where s.end > from && s.start < to {
        print([f.string(from: s.start), f.string(from: s.end), s.kind.rawValue, s.label, "\(s.source)", "rev \(s.revision)", s.id].joined(separator: "\t"))
    }
    exit(0)
}
for s in BlockDerivation.merge(spans) where s.end > from {
    print([f.string(from: s.start), f.string(from: s.end), String(Int(s.end.timeIntervalSince(s.start) / 60)), s.kind.rawValue, s.label, "\(s.source)", s.mode ?? "", s.place ?? ""].joined(separator: "\t"))
}
```

Build and run:

```sh
cd /Volumes/SSD/GitHub/DayTrace/DerivedData/WeekCompare
swift build -c release            # after DayTraceCore gains a file: rm -rf .build first
WC=.build/release/WeekCompare
NOW=$(date +%s)
$WC "$W/work.sqlite" $NOW $FROM > "$W/dt.tsv"
# columns: start end minutes kind label source mode place
$WC "$W/work.sqlite" $NOW "$T0" "$T1"
# raw spans in [T0,T1): start end kind label source revision id
```

The four-argument form lists the raw spans (with source, revision and id) under a block. Use it whenever a block looks wrong.

### 4. Score minute by minute

Use the same rules every week so the percentages can be compared:

- A DayTrace `activity` at Home (or with no place) counts as `Home`. An activity at any other place counts as its activity label, not the place text.
- Every trip, on either side, counts as `trip`. Modes are not compared.
- When Life Cycle blocks overlap, sleep wins over a named place, a named place over a trip, and a trip over Home. Inside a tier a commute wins over the legs inside it, so a commute's minutes score as `trip`.
- Life Cycle names go through DayTrace's 13 Oct rename map: Taff→Work from Home, Friends→Social, Football→Five, Salat→Mosquée, Lunch/Dinner→Repas, Courses/Groceries→Shopping. If that map changes in DayTrace, update `RENAME` to match.
- A night belongs to the day before: minutes are bucketed by the date of t−4h, matching DayTrace's 04:00 cutoff (`DayConfig(timeZone: paris, cutoffHour: 4)`, `Tools/Replay/Sources/Replay/main.swift:15`).
- Report overall %, per-day %, the top disagreement pairs, and the contiguous disagreement stretches of 5 minutes or more.

`score.py` (keep a copy next to the TSVs; run with `python3 -I`):

```python
"""Minute-by-minute agreement between DayTrace (dt.tsv) and Life Cycle (lc.tsv).

Same rules as the 6-11 Oct comparison: any activity DayTrace labelled at home
counts as Home, every trip counts as "trip", Life Cycle overlaps are resolved
sleep > named place > trip > Home. Life Cycle names go through the 13 Oct
DayTrace rename (Friends -> Social, ...).
usage: score.py dt.tsv lc.tsv START END   (yyyy-mm-ddTHH:MM)
"""
import csv, sys, datetime as dt, collections

F = "%Y-%m-%d %H:%M"
RENAME = {"Taff": "Work from Home", "Friends": "Social", "Football": "Five",
          "Salat": "Mosquée", "Lunch": "Repas", "Dinner": "Repas",
          "Courses": "Shopping", "Groceries": "Shopping"}


def load(path, lc):
    rows = []
    for r in csv.reader(open(path), delimiter="\t"):
        s, e = dt.datetime.strptime(r[0], F), dt.datetime.strptime(r[1], F)
        if lc:
            lab = RENAME.get(r[3], r[3])
            kind = "trip" if r[4] == "Transport" else ("sleep" if lab == "Sleep" else "place")
        else:
            kind, lab = r[3], r[4]
            if kind == "activity":
                kind, lab = "place", ("Home" if r[7] in ("", "Home") else lab)
        rows.append((s, e, kind, lab))
    return rows


def at(rows, t):
    best = None
    for s, e, k, l in rows:
        if s <= t < e:
            key = (3 if (k == "place" and l == "Home") else {"sleep": 0, "place": 1, "trip": 2}[k],
                   not l.startswith("Commute"))
            if best is None or key < best[0]:
                best = (key, k, l)
    return ("trip" if best[1] == "trip" else best[2]) if best else "-"


dtr, lcr = load(sys.argv[1], False), load(sys.argv[2], True)
t, end = dt.datetime.fromisoformat(sys.argv[3]), dt.datetime.fromisoformat(sys.argv[4])
agree = tot = 0
dis = collections.Counter(); day = collections.defaultdict(lambda: [0, 0])
runs = []  # contiguous disagreement stretches
while t < end:
    a, b = at(dtr, t), at(lcr, t)
    d = (t - dt.timedelta(hours=4)).date()  # a night belongs to the day before
    tot += 1; day[d][1] += 1
    if a == b:
        agree += 1; day[d][0] += 1
    else:
        dis[(a, b)] += 1
        if runs and runs[-1][1] == t and tuple(runs[-1][2:]) == (a, b):
            runs[-1][1] = t + dt.timedelta(minutes=1)
        else:
            runs.append([t, t + dt.timedelta(minutes=1), a, b])
    t += dt.timedelta(minutes=1)
print(f"agree {agree}/{tot} min = {agree/tot:.1%}")
for d, (g, n) in sorted(day.items()):
    print(f"  {d:%a %d}  {g/n:.0%}  ({n-g} min differ)")
print("\nby pair")
for (x, y), n in dis.most_common(20):
    print(f"{n:5d}  DayTrace {x:22s} LifeCycle {y}")
print("\nstretches >= 5 min")
for s, e, a, b in runs:
    m = int((e - s).total_seconds() // 60)
    if m >= 5:
        print(f"  {s:%a %d %H:%M}-{e:%H:%M} {m:4d}  DayTrace {a:20s} LifeCycle {b}")
```

```sh
python3 -I score.py "$W/dt.tsv" "$W/lc.tsv" 2026-10-12T04:00 2026-10-16T18:00
```

Keep `tuple(runs[-1][2:])` as it is. A list slice compared with a tuple is always unequal in Python, so without `tuple(...)` no stretch ever merges and every disagreeing minute prints as its own run (this bug came up on 16 Oct).

Also work out agreement with sleep left out (subtract the sleep pairs in "by pair" from the differing minutes). Sleep is where most of the disagreement sits, and the waking-hours number is what shows whether places and trips are right.

### 5. Judge the result against the owner, not against Life Cycle

Life Cycle is a reference, not ground truth. Turn the disagreements into a numbered list of concrete questions the owner can answer from memory:

- for each night: "DayTrace says asleep HH:MM-HH:MM, Life Cycle says HH:MM-HH:MM; which is right?";
- for each disputed trip: "the trip at HH:MM, walk, bike or train?";
- for each disputed stop: "HH:MM-HH:MM, were you at X or Y, doing what?".

Work out each weekday with `date -j -f %Y-%m-%d 2026-10-06 "+%a %d %b"` before writing it into a question: on 11 Oct a Tuesday was called Monday from memory, and the owner's answers about "Monday" were about another day (session history). Ask, wait for the answers, and only then call a difference a DayTrace bug. Fix the confirmed bugs on DayTrace main, one commit each, and install them on the phone.

### Misreadings to avoid (each came up on 16 Oct)

1. **"0-minute" blocks are seconds, not zero.** WeekCompare truncates minutes to an integer. On 16 Oct these were 22-45 second slivers: a home label ending seconds before inferred sleep, or an older edit running 45 s past a newer one. Since 350c1bf (DayTrace main), `BlockDerivation.absorbingSlivers` merges any block under 60 s into the block it touches (`Packages/DayTraceCore/Sources/DayTraceCore/Blocks/BlockDerivation.swift:75,80-101`, called from `merge` at :71).
2. **A commute shown as "Walk" does not mean the train was missed.** The raw spans had the right legs (Walk / Transport / Walk, as in Life Cycle). Only the commute's displayed mode was wrong, because it was picked by most minutes. Since f12f170 (DayTrace main), a ride leg (Cycle or Transport) of `rideMinimum` = 3 min or more sets the commute's mode (`BlockDerivation.swift:65-70,111`). Before blaming trip detection, list the raw spans (4-arg WeekCompare) and the `motion` table.
3. **A bike ride can look like a ride in a vehicle.** On a bike the phone reports mostly `unknown` with short `cycling` bursts, and the transit logic read that as Transport. Since fc2bf78 (DayTrace main), a Transport leg with at least `cyclingEvidence` = 60 s of cycling, and more cycling than automotive, becomes Cycle (`Packages/DayTraceCore/Sources/DayTraceCore/Observations/Motion.swift:121,214-223`). In Tools/Backtest Cycle went from 46.8% to 66.0% and trip labels overall from 51.2% to 52.6%. Thresholds of 30 s and 120 s scored lower.
4. **Motion times are unix seconds stored as REAL** (`CREATE TABLE motion (start REAL PRIMARY KEY, end REAL NOT NULL, kind TEXT NOT NULL)`, `Packages/DayTraceStore/Sources/DayTraceStore/DayStore.swift:24`). Filters built with `strftime('%s', …, 'utc')` returned nothing. Compute bounds in the shell: `date -j -f "%Y-%m-%d %H:%M" "2026-10-13 08:00" +%s`.
5. **zsh does not word-split unquoted variables.** `for w in "a b c"; do set -- $w` gives one argument. Use `for d a b in …` or `${=w}`.
6. **A stale SwiftPM build after DayTraceCore gains a file.** WeekCompare failed with "cannot find 'StayHabit' in scope" until `rm -rf .build`, because SwiftPM had kept a stale list of the dependency's sources.
7. **Rules gated by a meta "since" key do not touch older days.** Migrations write the key as "now" the first time a database opens: `namesSince` (`DayStore.swift:97`), `cutSince` (:101), `habitsSince` (:109, migration `v13-habits-since`). For example, `StayHabit.lunch` (weekday 12:30-13:30 inside a Work stay shows as Social, `Packages/DayTraceCore/Sources/DayTraceCore/Places/StayHabit.swift:26`) returns nothing for stays that started before `habitsSince` (:28-34; called at `DayStore.swift:784`). To replay such a rule on a copy, first open the copy once through DayStore (run WeekCompare) so the migration runs, THEN `sqlite3 work.sqlite "update meta set value=<unix> where key='habitsSince'"`. If you write the key before the migration runs, the migration overwrites it. `Tools/Replay` sets all three keys itself (`Tools/Replay/Sources/Replay/main.swift:122-124`).
8. **"No activity" is not a missing place.** Since 2f972b7 (DayTrace main), shortening a block at a known place leaves the freed time as `EditOverrides.noActivityLabel` = "No activity" at that place, not "Unknown place" (`Packages/DayTraceCore/Sources/DayTraceCore/Edits/EditOverrides.swift:86,91-100`). It is an edit result waiting for the owner to name an activity, not a detection gap.

## Why This Matters

- Without the scorer and the dumper in a tracked doc, each weekly comparison starts with transcript archaeology, and a rewritten scorer with slightly different rules gives percentages that cannot be compared with last week's.
- Treating Life Cycle as the truth would have pushed DayTrace in the wrong direction. On 12-16 Oct agreement was 87.8% (98% outside sleep), and 703 of the 836 differing minutes were sleep. The owner confirmed that DayTrace's sleep was right on all five nights and Life Cycle's was wrong on four. Two of Life Cycle's nights were flat 6-hour blocks that look like default fills. Life Cycle had also called three bike rides walks (it did the same to both rides of 6-11 Oct, per session history), and in about 40 work days its Work blocks ran straight through a lunch that was spent otherwise.
- Each misreading above was a near-miss for a wrong diagnosis. Raw spans and the owner's answers are what told the real bugs apart from display artefacts.

## When to Apply

- The owner asks to compare this week's (or any window's) DayTrace data with Life Cycle.
- A DayTrace change needs checking against a stretch of real days before or after it ships.
- Any time you read WeekCompare output, the `motion` table, or a replayed copy of `daytrace.sqlite`.

## Examples

Shape of the scorer's output (16 Oct: 87.8% overall, 836 differing minutes, 703 of them sleep):

```
agree <n>/<total> min = 87.8%
  <Day dd>  <pct>  (<n> min differ)        one line per day
by pair
  <minutes>  DayTrace <label>  LifeCycle <label>
stretches >= 5 min
  <Day dd HH:MM>-<HH:MM> <min>  DayTrace <label>  LifeCycle <label>
```

How the stretches turned into owner questions and fixes:

| Disagreement seen | Raw-span / owner check | Outcome |
|---|---|---|
| Sleep boundaries differ by hours on 4 nights | Owner: DayTrace right on all 5 nights | No change; Life Cycle wrong |
| Commute shows Walk, Life Cycle has a train | Raw spans: Walk/Transport/Walk under the commute | f12f170 commute mode (DayTrace main) |
| Ride shows Transport, owner says bike | `motion`: mostly unknown with cycling bursts | fc2bf78 cycling (DayTrace main) |
| 0-minute blocks at bedtime / after an edit | 4-arg dump: 22-45 s slivers | 350c1bf slivers (DayTrace main) |
| Work runs through lunch in both apps | Owner: weekday lunch with colleagues | b7beb0f StayHabit lunch → Social (DayTrace main) |
| "Unknown place" after shortening a Work block | Owner: place known, activity not | 2f972b7 "No activity" (DayTrace main) |

Before (16 Oct, first attempt): with `runs[-1][2:] == (a, b)` stretches never merged, so the ">= 5 min" list hid every long disagreement. After `tuple(runs[-1][2:]) == (a, b)` the long stretches showed up, and each became an owner question.

## Related

- [Getting place coordinates out of Life Cycle](../best-practices/getting-place-coordinates-out-of-life-cycle.md): the first backup + `Manifest.db` extraction and Life Cycle's schema.
- [Shadow-week fixes plan](../../../../DayTrace/docs/plans/2026-10-11-1455-feat-shadow-week-fixes-plan.md) (DayTrace): the 6-11 Oct comparison (86%) and the rule "each step is checked against the owner's own labels, not against Life Cycle".
- [Sleep start too early](../../../../DayTrace/docs/solutions/logic-errors/sleep-start-too-early-evening-stillness-joined-to-night.md) (DayTrace): `Tools/Backtest` usage and checking sleep against the owner's labels.
- [Label tab offered away activities](../../../../DayTrace/docs/solutions/logic-errors/label-tab-offered-away-activities-for-home-time.md) (DayTrace): another Life Cycle comparison pitfall (local vs UTC columns).
- [Publishing a repo that once tracked personal data](publishing-a-repo-that-once-tracked-personal-data.md): why backups, TSVs and device identifiers stay out of tracked files.
- DayTrace main commits from this run: 350c1bf, b7beb0f, f12f170, 2f972b7, fc2bf78, 0a6c78c (README backtest row).
