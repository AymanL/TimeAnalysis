---
title: Time Capture and Task Review - Plan
type: feat
date: 2026-10-04
topic: time-capture-and-task-review
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Time Capture and Task Review - Plan

## Goal Capsule

- **Objective:** The user can see where their time went without writing a log by hand, and keeps an open task list whose unfinished items each carry a reason at the end of the period, so they feel clear-headed about what to do next.
- **Product authority:** The user (sole actor). This plan covers both parts, time capture and the task list, as one piece of work by the user's choice. Time quotas, caps and penalties are not active scope.
- **Means:** An installable web app on the phone, local-first, with a file hand-off to this repo's existing `days/` pipeline (KTD1, KTD2).
- **Open blockers:** None.

---

## Product Contract

### Summary

A phone page the user adds to their home screen, with two parts. The first is a one-tap logger for what they do at home. A Life Cycle export fills in everything outside the home, a Work block counts as Taff, and any home time they forgot to tap is split on an evening backfill screen. The second is an open task list at day, week and month level. At the end of each period every undone task gets a written reason.

### Problem Frame

Today the user keeps a handwritten log and transcribes it into `Planning.md`, which `planning_to_json.py` turns into `days/*.json` for `Analyse_semaine.ipynb`. The analysis works. The weak point is capture: pen and paper are often out of reach, and each delay makes the later catch-up harder, so gaps snowball until the user can no longer reconstruct what they did.

The user already has about two years of Life Cycle data (`LC_export.csv`) with labelled places such as Work, Grimpe, Salat, Football, Sleep, Commute and Home. It covers everything outside the home but cannot say what happens inside a long Home block, and that is where Scroll, Dofus, Lecture and Vidéos happen.

The user also wants a place to keep what they intend to do, at day, week and month level. It should serve as a menu when they feel like being productive, and at the end of a period it should explain why something did not get done. They want to understand a miss, not be penalised for it.

### Key Decisions

- **Tap on activity transitions as the primary capture** (session-settled: user-directed — chosen over periodic check-in pings, passive device data, and a faster note format: the user confirmed it as workable).
- **Life Cycle as the skeleton for time outside the home** (session-settled: user-approved — chosen over logging everything by hand: the user proposed completing Life Cycle with their own notes). Governs R3, R4, R5.
- **Backfill screen for forgotten taps** (session-settled: user-approved — chosen over reminder pings and leaving gaps as unknown). Governs R6.
- **Manual daily Life Cycle export for now** (session-settled: user-directed — chosen over modifying the Life Cycle app or building an automatic sync: start with the daily export and revisit later). Governs R3.
- **Task list stays separate from the time log** (session-settled: user-directed — chosen over per-task time tracking and inferring tasks from time). Governs R11.
- **Both parts in one plan** (session-settled: user-directed — chosen over capture-first: the user wants them together). Capture is the part that has to work first.
- **Accountability means a reason, not a score.** No quotas, streaks or penalties. Governs R10.
- **The user chooses per task whether an undone task carries over or closes** (session-settled: user-approved — chosen over automatic carry-forward and automatic closing). Governs R10.

### Actors

- A1. The user, who logs, imports, backfills and reviews tasks. They are the only person using the system.
- A2. Life Cycle, an external app whose exported CSV supplies place-based time blocks.

### Requirements

**Capture at home**

- R1. One tap on an activity button ends the previous activity and starts the new one, timestamped at the tap, so the user never types a time.
- R2. The activity buttons come from the user's own category list (Scroll, Dofus, Lecture, Vidéos and so on), which the user can edit.
- R3. The user imports a Life Cycle CSV export, and its time blocks appear on the timeline with no further input. The import can be repeated as new exports are made, without creating duplicates.
- R4. A Life Cycle Work block counts as Taff unless the user logs a different activity inside it.
- R5. Time in a block Life Cycle labels Home counts as "needs the user's activity", wherever that home is.
- R6. Home time with no tap is shown as a gap on a backfill screen, where the user can split it into activities with a few taps. No gap is dropped silently.
- R7. Where a user tap and a Life Cycle block overlap, the user's tap wins.
- R8. The resulting day timelines are readable by the existing analysis (`days/` format and `Analyse_semaine.ipynb`) as they are today, and the existing history from `Planning.md` stays.

**Task list and review**

- R9. The user can add, edit, tick and remove tasks in separate day, week and month lists.
- R10. When a period ends, each undone task prompts for a written reason, which is kept with the task and can be read later. After writing the reason, the user chooses per task whether to carry it into the next period or close it.
- R11. The task list does not depend on the time log. Tasks carry no tracked hours.
- R12. A "what now" view shows the day's tasks together with open tasks from the current week and month.

**Surface**

- R13. Logging, backfill and the task list are all on one page the user can add to their phone's home screen. The page is also usable on a laptop.

### Key Flows

- F1. Tap during the day at home
  - **Trigger:** The user switches activity while at home.
  - **Actors:** A1
  - **Steps:** Open the page, tap the new activity. The previous activity ends at that moment.
  - **Covered by:** R1, R2

- F2. Evening import and backfill
  - **Trigger:** The user does their daily review in the evening.
  - **Actors:** A1, A2
  - **Steps:** Export from Life Cycle and import it. The timeline fills with outside-the-home blocks and shows any untapped home gaps. The user splits each gap with a few taps.
  - **Covered by:** R3, R4, R5, R6, R7

- F3. Period-end review
  - **Trigger:** A day, week or month ends with undone tasks.
  - **Actors:** A1
  - **Steps:** The page lists each undone task, and the user writes a reason for each.
  - **Covered by:** R10

### Acceptance Examples

- AE1. **Covers R4, R6.** Given Life Cycle shows Work 09:20–12:20 and the user logs a Scroll break from 11:00 to 11:15, when the timeline is built, then 09:20–11:00 and 11:15–12:20 count as Taff and 11:00–11:15 as Scroll.
- AE2. **Covers R5, R6.** Given Life Cycle shows Home 14:00–18:00 and the user tapped Dofus at 15:00 and Lecture at 16:00, when they open the backfill screen, then 14:00–15:00 and 16:00–18:00 are shown as gaps to fill.
- AE3. **Covers R3.** Given the user imports an export, then imports a newer export that includes the same days, when the timeline is built, then no block appears twice.
- AE4. **Covers R7.** Given Life Cycle shows Home 14:00–18:00 and the user tapped Dofus at 15:00, when the timeline is built, then Dofus is shown from 15:00 and Home is not shown over it.
- AE5. **Covers R10.** Given the week ends with two undone tasks, when the user opens the review, then both are listed and neither is closed until a reason is entered.

### Success Criteria

- The user feels clear-headed about where their time went and what to do next. This is a felt outcome, so no numeric target is set.
- Signs that it is working: most days have a complete timeline, the evening backfill stays short, and the user picks up the "what now" view when they feel like being active.
- Signs that it is failing: gaps pile up for several days, the backfill is skipped, or period-end reasons are left empty.

### Scope Boundaries

**Deferred for later**

- Reading Life Cycle data automatically, for example through Apple Health, which is unverified.
- Building Life Cycle's location-based place detection into this page.

**Outside this plan**

- Time quotas, caps, streaks and penalties.
- Tracking hours per task.
- Modifying or re-signing the Life Cycle app.
- Logging anything outside the home by hand.

### Dependencies / Assumptions

- Life Cycle exports a CSV by hand (Settings → Advanced → Database → Export database), with no automatic sync, API, or Shortcuts support found. The existing `LC_export.csv` has columns for local start and end time, name, location and note, and covers Oct 2024 to today. The export date range is not confirmed beyond that file.
- The daily manual export is acceptable, so the Life Cycle skeleton can lag by up to a day.
- Work blocks are Taff unless the user logs a break. The user says breaks at work are rare.
- The handwritten and `Planning.md` flow is retired once this works. It does not run alongside it.

### Outstanding Questions

**Needs the user before the first push**

- Should `days/` and `Planning.md` be tracked in a repository that goes to GitHub, given they hold place names, and should the repository be private? This does not block U1 to U3, which can be built locally.

**Deferred to Implementation**

- How many short Life Cycle Walk blocks (the export has about 1,700) are merged into their neighbours, and the cut-off length.
- Which route moves the hand-off file from phone to Mac (AirDrop, iCloud Drive or the share sheet).
- Whether the user's GitHub account can publish Pages from a private repository, or the page code needs a separate public repository.

### Sources / Research

- `LC_export.csv`: about 7,700 entries; names include Home, Walk, Sleep, Salat, Work, Grimpe, Football, Commute to work/home, with place labels in the location column.
- `README.md`, `planning_to_json.py`, `Analyse_semaine.ipynb`: the current log → JSON → notebook pipeline.
- [Life Cycle – Track Your Time (App Store)](https://apps.apple.com/us/app/life-cycle-track-your-time/id1064955217): Apple Health integration and in-app backup, no mention of Shortcuts or an API.
- [Can I export my data? (Life Cycle support)](https://lifecycle.zendesk.com/hc/en-us/articles/115002584125-Can-I-export-my-data): the CSV export path, known only from search summaries because the page returned 403.

Product Contract preservation: unchanged. Resolved Deferred-to-Planning questions are answered by KTD3, KTD4 and KTD5.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **A static, installable web app with plain HTML and ES modules, no build step.** Data stays on the phone in the browser's persistent storage, and the installed home-screen app is exempt from Safari's 7-day storage cleanup. (session-settled: user-directed — chosen over a native Swift app, a Mac-hosted server, and a hosted backend: you want local-first data and a web app, and Swift was offered and not chosen). Governs R1, R9, R13.
- KTD2. **The merge logic exists once, in the page.** It combines Life Cycle blocks, taps and backfill into finished days. The Python side only converts the hand-off file into `days/*.json`, so the two cannot disagree about a day. Governs R3 to R8.
- KTD3. **Overlapping blocks resolve by specificity.** Precedence, highest first: the user's taps, then Life Cycle's Work, Salat, Grimpe, Football, then Commute, Transport and Cycle, then Walk and Friends, then Sleep, then Home. Within a tier the block that starts later wins. A name outside this list ranks with Walk and Friends. Sleep inside a Home block is therefore sleep and never an untapped gap. (session-settled: user-approved — chosen over leaving Sleep as a gap inside Home). Governs R5, R6, R7.
- KTD3a. **A tap lasts until the next tap or the end of the Home or uncovered span it started in, whichever comes first.** A tap never paints over a Life Cycle block that starts after it, so Dofus tapped at 22:00 does not cover a later Sleep or Commute. Gaps are Home time left after taps, plus any stretch inside the day's bounds that Life Cycle does not cover (the export has about 2,900 such stretches, mostly short). Governs R1, R5, R6, R7.
- KTD4. **Life Cycle names map to the user's own activity labels through an editable table.** Defaults follow the labels used in `days/` today: Work to Taff, Grimpe to Grimpe, Football to Five, Salat to Mosquée, Commute and Transport and Cycle to Trajet, Walk to Marche, Friends to Social, and Sleep outside the main night sleep to Sieste. An unmapped name passes through unchanged, so nothing is lost. Governs R2, R3, R4.
- KTD5. **A day runs from the wake time to the sleep time, and the exported day has no holes.** The main night sleep is the longest Sleep block ending that day, or a run of Sleep blocks separated by short gaps. The export has 1,134 Sleep blocks and 359 are under two hours, so first-or-last is wrong. For a day handed off in the evening, before any Sleep block exists, `sleep_time` is null and the day ends at the last block's end, as `days/2026-08-22.json` already does. The next export supplies the Sleep block and the writer rewrites that date. The notebook rebuilds each day's timeline from `wake_time` plus durations, so a hole would shift everything after it. Any gap still unfilled at export is written as a block labelled "Non renseigné", which lands in the notebook's "Autre" category. This keeps R6's rule that no gap is dropped silently. A tap belongs to the day it was made in until a cutoff hour (default 04:00, editable), so late-night taps stay with the evening before. Governs R6, R8.
- KTD6. **The page is published by a GitHub Actions workflow that deploys only the `app/` folder.** Publishing the whole repository would expose `LC_export.csv`, `days/` and `Planning.md`, which contain place names and a home address. (session-settled: user-approved — chosen over other static hosts; the user accepted GitHub Pages). Governs R13.
- KTD7. **No new dependencies for tests.** The page's logic is tested with Node's built-in test runner and the Python writer with `unittest`. `pytest` is not installed here and the repo's `requirements.txt` stays unchanged.
- KTD8. **Test fixtures are synthetic.** The repository will be pushed to GitHub, so the real `LC_export.csv` is never used as a committed fixture. Fixtures copy its shape (columns, overlapping entries, French and Arabic place names, UTC and local times) with invented places.

### High-Level Technical Design

The flow is one-way from phone to Mac. This sketch shows ownership of each step and is directional.

```mermaid
flowchart TB
  subgraph Phone["Phone: installed web app"]
    T[Taps and backfill] --> M[Merge into finished days]
    L[Life Cycle CSV import] --> M
    K[Task lists and reasons] --> X
    M --> X[Hand-off file]
  end
  X -->|AirDrop or iCloud Drive| W[Python writer on Mac]
  W --> D[days/*.json]
  D --> N[Analyse_semaine.ipynb]
  W --> B[Task backup file]
```

### Assumptions

- The user's phone is an iPhone running iOS 16.4 or later. Life Cycle is iOS-only, which supports this.
- The installed home-screen app keeps its data without the 7-day cleanup that applies to Safari tabs ([WebKit tracking prevention](https://webkit.org/tracking-prevention/)). The app also asks the browser for persistent storage as a second safeguard, and the hand-off file doubles as a backup.
- The daily reminder is an iOS Shortcuts personal automation that opens the page each evening. The plan documents the setup in `README.md` and builds no push server (user-directed: only an evening reminder is wanted).

### Risks and Dependencies

- **Personal data reaches GitHub.** `LC_export.csv` holds place names and an address and is currently untracked and not ignored. Before the first push, ignore it and the hand-off files, and decide whether `days/` and `Planning.md` should be tracked at all. Covered by U6.
- **Pages from a private repository** may need a paid GitHub plan. If so, the fallback is a separate public repository that holds only `app/`. KTD6 is unchanged either way.
- **Life Cycle's export format could change.** The importer reads columns by name and fails with a clear message on unknown columns, so a format change is noticed immediately.
- **The evening reminder may open Safari instead of the installed app.** The two keep separate storage, so a Shortcuts link could land on an empty copy. U4 makes the page show a banner when it is not running as the installed app, and U6 documents how to set the reminder up.
- **iOS caching.** An installed web app can keep serving an old version until the service worker updates. U4 includes a visible version label so the user can tell which build is running.

---

## Implementation Units

### U7. Keep personal data out of the repository

- **Goal:** Make sure no personal data can be pushed, before anything is published. This unit comes first.
- **Requirements:** R13.
- **Dependencies:** None.
- **Files:** `.gitignore`.
- **Approach:**
  - Ignore `LC_export.csv`, the hand-off files and the task backup.
  - The decision on whether `days/` and `Planning.md` are tracked belongs to the user (see Outstanding Questions) and is made before the first push. This unit applies it.
- **Test expectation:** none — ignore rules. Verify with `git status` that the ignored files no longer show.

### U1. Day-building core

- **Goal:** Turn a Life Cycle CSV plus the user's taps into finished, gap-free days with the gaps identified.
- **Requirements:** R1, R3, R4, R5, R6, R7. Covers AE1, AE2, AE3, AE4.
- **Dependencies:** None.
- **Files:** `app/core/lifecycle.js`, `app/core/timeline.js`, `app/tests/lifecycle.test.mjs`, `app/tests/timeline.test.mjs`, `app/tests/fixtures/lc_sample.csv`.
- **Approach:**
  - Read the Life Cycle CSV by column name, using the local start and end times, and make a repeat import idempotent by keying each block on its start and name, with the latest end replacing an earlier one, because an open Home block grows between exports (R3, AE3).
  - Apply the label table from KTD4, with Work blocks counting as Taff (R4).
  - Resolve overlaps with the precedence in KTD3 and the tap limit in KTD3a, split blocks around the winning ones, and report the gaps KTD3a defines (R5, R6, R7).
  - Pick the main night sleep and bound each day per KTD5, and fill any unfilled gap with "Non renseigné" only when producing the export, never while the user can still backfill.
- **Execution note:** Write the overlap and gap cases test-first. They are the rules the user will notice if wrong.
- **Patterns to follow:** The existing day shape in `planning_to_json.py` (`date`, `day_name`, `wake_time`, `sleep_time`, `activities` with `activity`, `start`, `end`) and French weekday names from `FR_WEEKDAYS`.
- **Test scenarios:**
  - Covers AE1. Work 09:20–12:20 with a Scroll tap 11:00–11:15 yields Taff, Scroll, Taff with no overlap.
  - Covers AE2. Home 14:00–18:00 with Dofus from 15:00 and Lecture from 16:00 reports gaps 14:00–15:00 and 16:00–18:00.
  - Covers AE3. Importing the same file twice, and importing a newer file that repeats earlier days, produces no duplicate blocks.
  - Covers AE4. A tap starting inside a Home block replaces Home from that moment on.
  - Sleep overlapping Home removes that span from the gaps.
  - A walk overlapping a commute resolves to the commute, and a Work block overlapping Commute to home resolves to Work when it starts later (KTD3).
  - A tap at 22:00 followed by a Sleep block starting at 23:30 ends at 23:30, and a tap followed by a Commute starting inside the Home block ends where the Commute starts (KTD3a).
  - A stretch inside the day that Life Cycle does not cover is reported as a gap.
  - A night with three Sleep fragments picks the longest as the main sleep, and a daytime Sleep block becomes Sieste.
  - An evening import of a partial day, then a fuller export of the same day, leaves one Home block with the later end and one day file with the sleep time filled in.
  - An unmapped Life Cycle name passes through as its own label.
  - A day crossing midnight, such as sleep at 00:10, keeps all times in order and the right date.
  - A CSV with an unknown column or a missing required column fails with a message naming the column.
  - A day with no Sleep block uses the first and last block as its bounds and says so.
  - Export of a day with unfilled gaps leaves no hole and labels each filled span "Non renseigné".

### U2. Phone data store

- **Goal:** Keep taps, imported blocks, label table, tasks and reasons on the phone and survive restarts.
- **Requirements:** R1, R2, R9, R10, R11.
- **Dependencies:** U1.
- **Files:** `app/core/store.js`, `app/core/tasks.js`, `app/tests/tasks.test.mjs`, `app/tests/store.test.mjs`.
- **Approach:**
  - Keep the store behind a small interface so the tests use an in-memory version and the app uses the browser's persistent storage per KTD1.
  - Ask the browser for persistent storage at first launch.
  - Model tasks as day, week or month items with a done flag, an optional reason and a carry-or-close choice made at review (R10). Tasks hold no time (R11).
  - Compute which tasks are due for review from the current date and each task's period.
- **Test scenarios:**
  - Covers AE5. A week ending with two undone tasks lists both for review, and neither can be closed without a reason.
  - A carried task reappears in the next period with its earlier reason still attached.
  - A task closed at review stays readable later with its reason.
  - Editing the label table changes how a later import maps names and leaves earlier days as they were.
  - The "what now" list shows the day's tasks plus open week and month tasks, and hides closed ones (R12).
  - Store round-trip: values written come back identical after reopening the in-memory store.
  - Test expectation for the browser-storage adapter itself: none — it is a thin wrapper, checked in U3's phone smoke test.

### U3. Phone interface

- **Goal:** One page with the logging, backfill, import, tasks and review screens.
- **Requirements:** R1, R2, R6, R9, R10, R12, R13.
- **Dependencies:** U1, U2.
- **Files:** `app/index.html`, `app/ui/app.js`, `app/ui/today.js`, `app/ui/backfill.js`, `app/ui/tasks.js`, `app/ui/settings.js`, `app/ui/styles.css`, `app/tests/viewmodel.test.mjs`.
- **Approach:**
  - **Navigation:** a bottom tab bar with Today, Backfill, Tasks and Settings. Today is the default. When the page opens in the evening, or while any gap or ended period is pending, it opens on Backfill or the review prompt.
  - **Today:** activity buttons from the user's label list, ordered as in Settings, with the current activity and its elapsed time (F1). It shows today's taps with undo-last, and edit or delete on any tap. It has a Stop button for the end of the day. Before the first tap of a day it shows an empty state with the buttons ready. A tap belongs to the day per KTD5.
  - **Backfill:** lists the days with unresolved gaps, newest first, so an earlier missed evening can still be filled. Each gap is filled by choosing an activity and a duration from quick chips (5, 15, 30, 60 minutes) or a minute stepper, filling from the gap's start, with a whole-gap fill and undo. States: not yet imported (a prompt to import), import done (days and blocks added or skipped), import error naming the column, and a completed mark once a day has no gaps (F2).
  - **Export:** a section on Backfill listing days not yet exported with their gap counts and a warning on days that will carry "Non renseigné", a Share button, and the last-exported time (U5).
  - **Tasks:** a Day, Week and Month switch, an add field, tap to tick, an edit menu with remove, and the "what now" list grouped by period. A carried task shows its earlier reason, and a Past reasons list is reachable from the screen, with empty states.
  - **Review:** when a period has ended, a prompt card on Today and a badge on Tasks. It shows one undone task at a time with a reason field and Carry or Close. When a day, week and month end together, the shortest period comes first. A task can be left pending, and it stays in "what now" marked overdue, so no empty reasons are forced.
  - **Settings:** the activity list (add, rename, reorder, hide), the Life Cycle label table with unmapped names from the last import listed for mapping, and the day cutoff hour. Renaming or hiding a category leaves past taps unchanged.
  - Keep screen logic in small view-model functions so the tests need no browser. Layout is a single column, tap targets of at least 44 points, primary buttons in the bottom thumb zone inside the safe area, double-tap zoom disabled, and the current activity marked by text as well as colour. Usable at laptop width.
- **Execution note:** This unit is mostly presentation. Verify it by using the installed page on the phone for a real day, and cover only the view-model logic with automated tests.
- **Test scenarios:**
  - Tapping an activity ends the previous one at the tap time and starts the new one.
  - Tapping the same activity twice does not create a zero-length block.
  - Undo-last removes the latest tap and restores the previous activity as current.
  - A tap made at 00:30 belongs to the previous day, and one at 04:30 to the new day (default cutoff).
  - Backfill lists a gap from two days ago when an earlier evening was skipped, and a day with no gaps is marked complete.
  - A pending review task stays in "what now" marked overdue and is never closed without a reason.
  - When a day, week and month end on the same day, the review lists the day tasks first.
  - Splitting a gap into two activities with a chosen boundary leaves no remaining gap.
  - A backfill split that would overlap an existing tap is rejected with a message.
  - The review list stays empty when no task is undone.
  - Test expectation for layout and styling: none — checked by hand on the phone and on a laptop.

### U4. Installable shell and publishing

- **Goal:** The page installs on the iPhone home screen, works offline and is published without exposing personal data.
- **Requirements:** R13.
- **Dependencies:** U3, U7.
- **Files:** `app/manifest.webmanifest`, `app/sw.js`, `app/icons/`, `.github/workflows/pages.yml`.
- **Approach:**
  - Declare the app as standalone, which is what earns the storage exemption in KTD1.
  - Cache the app files for offline use, and show a visible version label so a stale copy is easy to spot.
  - The publishing workflow uploads only `app/` per KTD6.
  - Show a banner when the page is running in a browser tab instead of as the installed app, since the two keep separate storage.
- **Test scenarios:**
  - Test expectation: none for the workflow and manifest as code; verify by installing the published page, putting the phone in airplane mode, and confirming a tap and a task edit still work.
  - Verify the published site contains no file outside `app/`.

### U5. Hand-off export and Mac writer

- **Goal:** Move finished days and tasks from the phone to `days/*.json` in the format the notebook reads.
- **Requirements:** R8, R10.
- **Dependencies:** U1, U2.
- **Files:** `app/core/export.js`, `app/tests/export.test.mjs`, `handoff_to_days.py`, `tests/test_handoff_to_days.py`.
- **Approach:**
  - The page exports one file holding the finished days, with unfilled gaps filled per KTD5, plus the task lists. It offers it through the phone's share sheet.
  - The writer validates the file, writes one `days/<date>.json` per day in the existing schema, and writes the tasks to a separate backup file. It touches only the dates in the hand-off file and leaves every other file in `days/` alone.
  - Re-running the writer on the same file produces identical output.
  - A day handed off before its Sleep block exists is written with `sleep_time` null, and a later hand-off of the same date replaces it.
- **Patterns to follow:** `planning_to_json.py` for argument handling, the JSON layout (UTF-8, two-space indent, trailing newline) and stderr messages.
- **Test scenarios:**
  - A hand-off file with two days writes exactly two day files in the existing schema, and existing day files for other dates are unchanged.
  - Each written day has contiguous activities from `wake_time` to `sleep_time` with no hole and no overlap.
  - Writing the same file twice gives byte-identical output.
  - A later hand-off that adds the sleep time to an already written day replaces that day file and touches no other date.
  - A hand-off file with an unknown version or a missing field fails with a message naming it, and writes nothing.
  - A generated day loads in the same way the notebook's first cell loads `days/*.json`.

### U6. Documentation

- **Goal:** Document the daily routine and how to publish.
- **Requirements:** R3, R13.
- **Dependencies:** U1 to U5.
- **Files:** `README.md`.
- **Approach:**
  - Record in `README.md` the evening routine (export from Life Cycle, import, backfill, hand off, run the writer), the Shortcuts reminder setup, and how to publish.
  - State clearly what the published site contains and what stays private.
  - Explain that the evening reminder must open the installed home-screen app and not Safari.
- **Test expectation:** none — documentation.

---

## Verification Contract

| Check | Command | Proves |
|---|---|---|
| Page logic | `node --test app/tests/` | U1, U2, U3 view-models and U5 export, including AE1 to AE5 |
| Mac writer | `python3 -m unittest discover -s tests` | U5 writer output and idempotence |
| Existing pipeline | `python3 planning_to_json.py Planning.md --out-dir <temporary directory>` | The old converter still runs, unchanged |
| Phone smoke test | Manual, on the installed page, in airplane mode | U3 and U4: taps, backfill, import, tasks and review work offline |
| Privacy check | List the files in the published site | Only `app/` content is public |

## Definition of Done

- Every requirement R1 to R13 is traceable to a unit and every Acceptance Example AE1 to AE5 has a test scenario that covers it.
- Both test commands above pass.
- A real day was logged on the phone, handed off, written to `days/`, and the notebook drew it without edits to the notebook.
- The published site contains only `app/`, `LC_export.csv` and the hand-off files are ignored by git, and the user's decision on `days/` and `Planning.md` is applied before the first push.
- Abandoned experiments and unused files from the build are removed.
