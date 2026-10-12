---
title: Native Life Cycle Replacement (V0) - Plan
type: feat
date: 2026-10-05
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Native Life Cycle Replacement (V0) - Plan

**Target repo:** `DayTrace`, a new Swift project created as a sibling of this repository (`/Volumes/SSD/GitHub/DayTrace`). All file paths below are relative to that repo. This plan file lives in `TimeAnalysis` because that is where the decisions were made.

---

## Goal Capsule

- **Objective:** The owner can stop opening Life Cycle because a phone app of their own records where they are, how they move and when they sleep, remembers the names they give places, and holds their full history.
- **Means:** A native SwiftUI app with a background recorder, built on free Apple signing and a weekly re-install (KTD1), with a pure-Swift core package for everything that can be tested without a phone (KTD2).
- **Authority:** Product Contract first, then Key Technical Decisions. Units override neither.
- **Stop conditions:** Stop and return to the owner if U1 shows that background recording does not work on a free profile, or that a re-install loses the app's data, because either invalidates the means. An unreadable expiry date is not a stop; U8 falls back to the owner entering the install date.
- **Ships:** V0 is Life Cycle parity only. Taps, gap filling, tasks and any Mac sync are V1.

---

## Product Contract

### Summary

A personal iPhone app that records a continuous timeline of places, movement and sleep, replacing Life Cycle. It runs beside Life Cycle at first (shadow mode) and the owner switches once its data matches Life Cycle's. V0 keeps all data on the phone.

### Problem Frame

The current web app can only record what the owner taps, and it depends on a manual Life Cycle export and import each evening. That moves the friction without removing it. Life Cycle's value is the automatic part: it knows where the owner is without being told. Only a native app can do that in the background.

### Key Decisions

- **Free Apple signing with a weekly re-install.** (session-settled: user-directed — chosen over a paid $99/year account and over an auto-refresh tool: costs nothing and the owner accepts a weekly step.) Governs R12, R13.
- **No data leaves the phone in V0.** (session-settled: user-directed — chosen over a day-file export and over automatic sync: the Mac side is handled later.) Governs R14. The R16 backup is an owner-initiated safety copy, not a Mac export.
- **New places are named later, from a list.** (session-settled: user-directed — chosen over an arrival notification: nothing interrupts the owner.) Governs R4, R5.
- **Shadow mode before switching.** (session-settled: user-approved — chosen over building everything then switching: tests the riskiest unknown first and never risks data.) Governs R15.
- **V0 is parity only.** (session-settled: user-directed — chosen over also carrying taps, gaps and tasks.) Governs scope.

### Requirements

**Recording**
- R1. The app records stays at places automatically in the background, without opening it.
- R2. Between stays, the app records the trip as one block typed Walk, Cycle, Transport or Run.
- R3. The app infers sleep blocks automatically, so wake and sleep times exist for each night.

**Places**
- R4. A stay at an unrecognised place appears as an unnamed stay; the owner names it later from a list, and the name applies to that place from then on.
- R5. Naming a place also renames earlier stays at that place.
- R6. Names offered when naming come from the owner's Life Cycle vocabulary (Home, Work, Salat, Friends and so on).

**Timeline**
- R7. The owner can view each day as a sequence of blocks.
- R8. The owner can change a block's label, move its boundaries, split it, merge it with a neighbour, or delete it, and those edits survive any later recomputation.

**History**
- R9. The owner can import `LC_export.csv` once, and importing it again adds nothing twice.
- R10. The owner can import the hand-logged day files once. Where they exist for a date they win over Life Cycle data and over recorded data.

**Reliability**
- R11. The app shows when it last received a location event and flags periods where nothing was recorded.
- R12. The app warns the owner before its signing expires.
- R13. After a weekly re-install the app resumes recording without the owner doing anything, and keeps all data.
- R14. All data stays on the phone; V0 has no export or sync to the Mac. The only way data leaves the app is the owner-initiated backup in R16.

**Switching**
- R15. The app can compare its own days against the imported Life Cycle days over the same dates, so the owner can judge when to switch.
- R16. The owner can save a backup of the app's data to Files and restore it on a fresh install, as insurance against loss.

### Success Criteria

- Over a trial week running beside Life Cycle, the owner judges the new timeline close enough to stop opening Life Cycle.
- A weekly re-install loses no data and recording resumes on its own.

### Scope Boundaries

**Deferred to V1:** one-tap activities, gap filling, tasks and reviews, any export or sync to the Mac and the Python notebook.

**Deferred to Follow-Up Work:** an auto-refresh tool for signing; widgets or extensions (they would need App Groups, unavailable on free signing).

**Outside this product:** a paid-account feature set, other platforms, sharing data with anyone.

---

## Planning Contract

### Research and Evidence

- Free Apple ID limits: 7-day profile, 3 apps per device. HealthKit, iCloud, App Groups, push and the "Background Modes" capability are unavailable to free accounts (Apple, `developer.apple.com/help/account/reference/supported-capabilities-ios`).
- Whether background location and Always authorization work under free signing is unverified. Background modes are an Info.plist key rather than a signed entitlement, which suggests they do, but no official statement was found. U1 settles this.
- Visit monitoring is the low-power place signal. It reports arrival and departure with coordinates and no place name. An arrival has `departureDate = distantFuture` until the visit closes, and delivery lags by minutes. Significant-location-change relaunches a terminated app and works as a safety net.
- CoreMotion reports walking, running, cycling, automotive and stationary, with no transit class. Its history is about 7 days (unverified officially), so the app must catch up at least weekly.
- HealthKit sleep is unavailable, so sleep is a heuristic.
- Whether data survives a re-install over the same bundle ID is unverified. U1 and U8 cover it.
- Existing data shapes to reuse: Life Cycle CSV columns `START TIME(LOCAL)`, `END TIME(LOCAL)`, `NAME`, `LOCATION` (see `TimeAnalysis/app/core/lifecycle.js`), and the day JSON schema `{date, day_name, wake_time, sleep_time, activities}` in `TimeAnalysis/data/days/`.
- `LC_export.csv` holds street text, not coordinates, so imported history cannot seed the place library's coordinates.

### Key Technical Decisions

- KTD1. **Native SwiftUI app, iOS deployment target 17 or later, free Personal Team signing.** Chosen over a web app because only native code can record in the background. (session-settled: user-directed — chosen over keeping the web app and automating the Life Cycle transfer: only native code replaces Life Cycle's automatic detection.)
- KTD2. **Pure-Swift core package plus a thin app target.** All logic that does not touch the phone (block derivation, merging, imports, place matching, sleep inference, comparison) lives in a Swift package tested on the Mac. The app target holds the recorder, persistence wiring and screens. This keeps most of the work testable without a device.
- KTD3. **Store raw observations and derive blocks.** Visits, motion segments and imported rows are stored as observations; blocks are computed from them, and owner edits are a separate override layer that always wins. This lets detection rules improve and be re-run without destroying edits, and it makes the shadow comparison possible.
- KTD4. **GRDB (SQLite) for storage.** Chosen over SwiftData because background writes and explicit migrations matter for a years-long dataset, and the file is inspectable. Cost is one third-party dependency.
- KTD5. **Place identity is a coordinate circle with a name.** A visit matches the nearest named place within a radius; otherwise it is unnamed. The default radius is a deferred tuning decision.
- KTD6. **Source precedence within a date: owner edit, then imported seed day, then recorded data, then Life Cycle import.** The Life Cycle layer exists mainly as the shadow-comparison reference and as history for dates with nothing else.
- KTD7. **Sleep is inferred, never measured.** The heuristic combines a long stationary period overnight, presence at a place named like home, and charging state. Exact thresholds are deferred.
- KTD8. **Expiry date comes from the embedded provisioning profile.** The app reads it at launch and schedules local notifications before it. (Unverified that the file is readable on a free profile; U1 checks.)

### High-Level Technical Design

```mermaid
flowchart TB
  subgraph Phone["App target"]
    REC["Recorder: visits, significant change, motion catch-up"]
    DB[("SQLite store")]
    UI["SwiftUI: timeline, places list, import, health, compare"]
  end
  subgraph Core["Core package (tested on the Mac)"]
    OBS["Observations"]
    DER["Block derivation"]
    PLC["Place matching"]
    SLP["Sleep inference"]
    EDT["Edit overrides"]
    IMP["Importers: LC CSV, day JSON"]
    CMP["Shadow comparison"]
  end
  REC --> DB
  IMP --> DB
  DB --> OBS --> DER
  PLC --> DER
  SLP --> DER
  EDT --> DER
  DER --> UI
  DER --> CMP
```

Recomputation is idempotent: the same observations plus the same overrides always give the same blocks.

### Assumptions

- A free profile can use Always location authorization and the location background mode. Unverified; U1 is the gate.
- Reinstalling over the same bundle ID and team keeps the app's data and permissions. Unverified; U1 checks and U8 provides insurance.
- The owner's iPhone runs iOS 17 or later. Unverified.

### Open Questions (deferred to implementation)

- Place match radius and the minimum stay length to count as a visit.
- Sleep thresholds, and whether charging state is worth the battery-monitoring cost.
- How to merge a visit's delayed departure with a block already displayed.
- How the shadow comparison scores a match (overlap of place-time, per day).

### Risks

- **Free signing may not allow reliable background recording.** Mitigated by U1 as a hard gate before any other work.
- **Missed days while the app is expired or not re-installed.** Recording gaps are shown (R11); the expiry warning (R12) reduces them. Motion history can be caught up for at most about 7 days; place visits cannot be recovered.
- **Visit delivery delay and noise** can produce short or misplaced stays. Mitigated by editing (R8) and tuning during the shadow week.
- **Sleep heuristic will be wrong some nights.** Editing covers it.

---

## Output Structure

```text
DayTrace/
  DayTrace.xcodeproj
  DayTraceTests/               # app-target tests
  DayTrace/                    # app target
    App/DayTraceApp.swift
    Recording/                 # location + motion recorders, expiry
    Storage/                   # GRDB database, migrations
    UI/                        # timeline, places, import, health, compare
  Packages/DayTraceCore/       # pure Swift package
    Sources/DayTraceCore/
      Observations/ Blocks/ Places/ Sleep/ Edits/ Import/ Compare/
    Tests/DayTraceCoreTests/
      Fixtures/                # small LC CSV and day JSON samples
  README.md
```

---

## Implementation Units

### U1. Background-recording feasibility spike (gate)

- **Goal:** Prove on the owner's phone that a free-signed build records visits in the background and survives a re-install.
- **Requirements:** R1, R13; gates the whole plan.
- **Dependencies:** none.
- **Files:** `DayTrace/App/DayTraceApp.swift`, `DayTrace/Recording/SpikeRecorder.swift`, `README.md`.
- **Approach:**
  1. Create the project with free signing and a fixed bundle ID.
  2. Request Always location and Motion permission, start visit monitoring and significant-change, and append every event with a timestamp to a plain log file.
  3. Read the provisioning profile's expiry date and show it.
  4. Carry the phone for a day, then re-install over the app and confirm the log and permissions survive.
- **Execution note:** Throwaway code; the spike's findings, not its code, are the deliverable. Record results in `README.md`.
- **Test scenarios:**
  - Test expectation: none -- device experiment; verification is manual.
- **Verification:** After a full day the log holds visit events captured with the app closed, including at least one relaunch; a re-install keeps the log and the permission; the expiry date is readable. If background recording fails or the re-install loses data, stop and report per the stop condition; an unreadable expiry date only triggers the manual install-date fallback in U8.

### U2. Core package: observations, blocks and the data model

- **Goal:** Define observations, blocks, places and edits, and derive a day's blocks from them.
- **Requirements:** R2, R3, R7, R8; KTD2, KTD3, KTD6.
- **Dependencies:** U1.
- **Files:** `Packages/DayTraceCore/Sources/DayTraceCore/Blocks/BlockDerivation.swift`, `.../Observations/Observation.swift`, `.../Edits/EditOverrides.swift`, `Packages/DayTraceCore/Tests/DayTraceCoreTests/BlockDerivationTests.swift`.
- **Approach:**
  1. Observation types: visit, motion segment, imported Life Cycle row, imported seed day.
  2. Derive blocks per day applying the KTD6 precedence, then trips typed by dominant motion class (automotive maps to Transport).
  3. Edits apply last and key on stable block identity so they survive recomputation.
  4. A day runs from the end of the main Sleep block ending on that date to the start of the next date's main Sleep block, with 04:00 as the fallback when a date has no Sleep block, as in `TimeAnalysis/app/core/timeline.js`. Sleep is one of the observation types U2 defines; U5 produces them and imported Life Cycle Sleep rows supply them for history, so U2 does not depend on U5's code.
  5. Expose derivation per single source layer (recorded only, or Life Cycle only, with no edits) as well as the merged result, so U9 can compare sources.
- **Patterns to follow:** `TimeAnalysis/app/core/timeline.js` for day cutting and precedence.
- **Test scenarios:**
  - A visit and a following walk motion segment give a place block then a Walk block.
  - A seed day overrides a recorded visit on the same date.
  - An owner label edit survives re-deriving from the same observations.
  - A split and a merge each produce the expected blocks and survive recomputation.
  - A stay still open (departure unknown) ends at "now" and does not extend past it.
  - A day with a Sleep block ending at 07:00 starts at 07:00 and ends where the next night's Sleep block starts.
  - A date with no Sleep block falls back to the 04:00 boundary.
  - Derivation from the recorded layer alone ignores seed days, Life Cycle rows and edits.
  - Overlapping observations from two sources resolve by precedence with no overlap in output.
- **Verification:** The package's tests pass on the Mac without a device.

### U3. Core package: places and naming

- **Goal:** Match visits to remembered places and apply a name retroactively.
- **Requirements:** R4, R5, R6; KTD5.
- **Dependencies:** U2.
- **Files:** `.../Places/PlaceMatcher.swift`, `.../Places/PlaceVocabulary.swift`, `.../Tests/PlaceMatcherTests.swift`.
- **Approach:**
  1. Match a visit to the nearest named place within the radius; otherwise create or reuse an unnamed place cluster so repeat visits to the same spot group together.
  2. Naming a place relabels every past visit assigned to it.
  3. Build the suggestion list from the imported Life Cycle names, ordered by frequency, excluding trip types (Walk, Cycle, Transport, Run, Commute to work, Commute to home) and Sleep.
- **Test scenarios:**
  - A visit 40 m from a named place gets its name; one 400 m away stays unnamed.
  - Two visits to the same unknown spot share one unnamed place.
  - Naming that place renames both earlier visits.
  - The suggestion list is ordered by how often each name appears in the imported history.
  - A visit within the radius of two named places picks the nearer.
  - A visit exactly equidistant from two named places picks the one with the lower place id.
  - Walk and Sleep never appear in the suggestions.
- **Verification:** Tests pass; no place name is stored on individual visits, only on places.

### U4. Core package: importers

- **Goal:** Load `LC_export.csv` and the hand-logged day files into observations, safely and repeatably.
- **Requirements:** R9, R10.
- **Dependencies:** U2.
- **Files:** `.../Import/LifeCycleCSVImporter.swift`, `.../Import/DayJSONImporter.swift`, `.../Tests/ImporterTests.swift`, `.../Tests/Fixtures/`.
- **Approach:**
  1. Parse the CSV columns listed above, rejecting unknown or missing columns as the web importer does.
  2. Identify a row by start time and name so a second import adds nothing and an open block is updated by a newer export.
  3. Day JSON importer reads the existing schema and marks every activity as a seed observation.
- **Patterns to follow:** `TimeAnalysis/app/core/lifecycle.js` for parsing and block identity.
- **Test scenarios:**
  - Importing the same CSV twice leaves the same rows.
  - A newer export extends a block that was still open in the older one.
  - A CSV with an unknown column is rejected with a clear message and imports nothing.
  - A malformed row aborts the whole import.
  - A day JSON file produces seed observations covering wake to sleep with no gap.
  - Quoted fields with commas in `LOCATION` parse correctly.
- **Verification:** A fixture built from a few real days produces the expected blocks; no real personal data is committed to the repo.

### U5. Core package: sleep inference

- **Goal:** Produce sleep blocks and wake/sleep times from the available signals.
- **Requirements:** R3; KTD7.
- **Dependencies:** U2, U3.
- **Files:** `.../Sleep/SleepInference.swift`, `.../Tests/SleepInferenceTests.swift`.
- **Approach:** Take the longest stationary period overnight at a home-named place, optionally refined by charging state, and emit it as a Sleep observation that block derivation (U2) consumes. Inference stays inert until a place is named like home. Thresholds are tuned on recorded nights during the shadow week (deferred).
- **Test scenarios:**
  - A night stationary at home from 23:30 to 07:00 gives that Sleep block.
  - A night away from home with no home-named place yields no Sleep block rather than a guess at home.
  - Two stationary stretches overnight choose the longer.
  - A midnight phone-use interruption shorter than the threshold does not split the night.
- **Verification:** Unit tests with synthetic observations pass. Agreement with Life Cycle's Sleep blocks is measured on recorded nights in U9; imported history has no coordinates or motion, so it cannot feed this unit.

### U6. Storage and background recorder

- **Goal:** Persist observations and record visits, significant changes and motion in the background.
- **Requirements:** R1, R2, R11, R13; KTD4.
- **Dependencies:** U1, U2.
- **Files:** `DayTrace/Storage/Database.swift`, `DayTrace/Storage/Migrations.swift`, `DayTrace/Recording/LocationRecorder.swift`, `DayTrace/Recording/MotionRecorder.swift`, `DayTraceTests/StorageTests.swift`.
- **Approach:**
  1. SQLite via GRDB with explicit migrations and a single writer.
  2. The recorder restarts visit and significant-change monitoring at every launch, including background relaunches.
  3. On every launch, query CoreMotion history since the last stored segment and store it.
  4. Record a heartbeat of the last event time for R11.
- **Technical design:** Directional only; the recorder is a thin adapter that converts system callbacks into core observations and appends them, never computing blocks itself.
- **Test scenarios:**
  - Observations written then read back are identical.
  - A migration from the first schema to a later one keeps existing rows.
  - A burst of writes from a background relaunch and the foreground does not lose or duplicate rows.
  - The motion catch-up on launch stores only segments newer than the last stored one.
  - A relaunch with no new events leaves storage unchanged.
- **Verification:** Storage tests pass on the Mac; recording is confirmed on the phone during the shadow week.

### U7. Timeline, places and import screens

- **Goal:** Let the owner see days, edit blocks, name places and run imports.
- **Requirements:** R4, R5, R7, R8, R9, R10.
- **Dependencies:** U2, U3, U4, U5, U6.
- **Files:** `DayTrace/UI/TimelineView.swift`, `DayTrace/UI/BlockEditView.swift`, `DayTrace/UI/PlacesView.swift`, `DayTrace/UI/ImportView.swift`.
- **Approach:**
  1. A day view as a vertical sequence of blocks with place name, type and times, and a day picker.
  2. A places list showing unnamed places first, each with the vocabulary suggestions.
  3. An edit sheet for label, boundaries, split, merge and delete.
  4. Import from Files for the CSV and the day JSON files, with a result summary.
- **Test scenarios:**
  - Test expectation: none for pure layout; behaviour is covered by the core tests.
  - Smoke: naming a place in the list updates earlier days' blocks without reopening the app.
  - Smoke: an edit made on a block is still there after force-quitting and relaunching.
- **Verification:** A full path on the phone: import history, name a place, edit a block, relaunch, and the edit and name persist.

### U8. Health, expiry warning and backup

- **Goal:** Make recording failure and signing expiry visible, and give the owner a data backup.
- **Requirements:** R11, R12, R13, R16; KTD8.
- **Dependencies:** U6.
- **Files:** `DayTrace/Recording/ExpiryMonitor.swift`, `DayTrace/UI/HealthView.swift`, `DayTrace/Storage/Backup.swift`, `DayTraceTests/ExpiryAndBackupTests.swift`.
- **Approach:**
  1. The health screen shows the last event time, recording gaps per day, permission state and signing expiry.
  2. Schedule local notifications 2 days and 1 day before expiry, rescheduled at each launch.
  3. The backup action writes a copy of the database file to Files through the share sheet, and a restore action replaces the database from a chosen backup file after confirmation.
  4. If the provisioning profile's expiry date cannot be read (KTD8), the owner enters the install date and the app counts 7 days from it.
- **Test scenarios:**
  - An expiry date 5 days out schedules the 2-day and 1-day notifications at the right times.
  - An expiry date already past shows an expired state and schedules nothing.
  - A gap computation over a day with a 6-hour hole in observations reports exactly that hole.
  - The backup file opens as a valid database with the same row counts.
  - Restoring a backup into an empty database reproduces the original rows.
  - A manually entered install date 3 days ago gives an expiry 4 days out.
- **Verification:** After a re-install the new expiry date is read and notifications reset; a backup restores on a second install.

### U9. Shadow comparison

- **Goal:** Let the owner judge parity with Life Cycle over the same days.
- **Requirements:** R15.
- **Dependencies:** U2, U4, U5, U6.
- **Files:** `.../Compare/ShadowComparison.swift`, `.../Tests/ShadowComparisonTests.swift`, `DayTrace/UI/CompareView.swift`.
- **Approach:** Compare U2's recorded-only derivation against its Life Cycle-only derivation, with owner edits and seed days excluded from both. Normalise both sides through a label map ported from `DEFAULT_LABEL_MAP` in `TimeAnalysis/app/core/timeline.js`, treating Commute to work, Commute to home and Flight as Transport. For each date with both recorded and Life Cycle data, report the share of the day where the place name agrees, the walk/cycle/transport agreement, and the difference in sleep and wake times. Show per-day and a trial-week summary.
- **Test scenarios:**
  - Identical day shows 100% place agreement.
  - A recorded day with one wrong stay shows agreement reduced by that stay's duration.
  - Wake time 20 minutes later than Life Cycle is reported as a 20-minute difference.
  - A date with only one source is skipped, not scored as zero.
  - A Life Cycle "Commute to work" block matches a recorded Transport block.
  - An owner edit on a recorded block does not change the score.
- **Verification:** After the shadow week the summary table is readable and the owner can decide to switch.

---

## Verification Contract

| Gate | How | Applies to |
|---|---|---|
| Core logic | Run the Swift package's test suite on the Mac | U2, U3, U4, U5, U9 |
| App build | Build the app target for a device with Xcode | U1, U6, U7, U8 |
| Storage | Run the app target's unit tests | U6, U8 |
| Device feasibility | Manual day-long background test and a re-install | U1 |
| Shadow week | Run beside Life Cycle for 7 days and review the comparison | whole plan |

## Definition of Done

- U1 recorded results confirm background recording and re-install survival, or the plan was stopped and the owner told.
- All core package tests pass; the app builds for the device.
- The owner has run the app beside Life Cycle for a week and the comparison view reports agreement the owner accepts.
- A weekly re-install kept all data and recording resumed on its own.
- Spike code from U1 is removed or clearly isolated, and no personal data is committed to the `DayTrace` repo.
