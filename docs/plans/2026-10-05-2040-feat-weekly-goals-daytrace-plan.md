---
title: Weekly Goals in DayTrace - Plan
type: feat
date: 2026-10-05
topic: weekly-goals-daytrace
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Weekly Goals in DayTrace - Plan

**Target repo:** `DayTrace` (sibling of this repository, `/Volumes/SSD/GitHub/DayTrace`). All file paths below are relative to that repo. This plan file lives in `TimeAnalysis`, like the native replacement plan, because that is where the decisions were made.

---

## Goal Capsule

- **Objective:** Each week the owner can state what they want to get done, see at a glance how the week is going, and, when a week ends with something undone, say why and decide whether it still matters, so they understand their misses instead of silently losing them.
- **Means:** A manual weekly checklist stored on the phone, with a reason-then-carry-or-drop review on the next app open (KTD1, KTD3).
- **Authority:** Product Contract first, then Planning Contract. Units override neither.
- **Stop conditions:** None expected. If adding a table to the live database would risk the existing recorded data, stop and return to the owner (KTD2).
- **Ships:** Goals tab, weekly review sheet, history. Auto-measured goals, notifications, other periods and any sync with the web app's tasks are not active scope.

---

## Product Contract

### Summary

DayTrace gets a Goals tab. The owner writes a few goals for the current week and ticks them off by hand. The first time the app opens after a week has ended, each unticked goal from that week asks why it was missed, then asks whether to carry it into the new week or drop it. Past weeks stay viewable with their goals, outcomes and reasons.

### Problem Frame

The owner already keeps week-level tasks in the web app, with an end-of-week reason for each miss. DayTrace, the native phone app, has no task or goal concept in V0, and the native replacement plan lists tasks as a V1 item. The owner wants the weekly part of that on the phone, where the app is used every day, so that intentions and the reasons they slipped live next to the recorded time. The aim is to understand a miss, not to be penalised for it.

### Key Decisions

- **Goals are ticked by hand, not measured from recorded places or sleep.** (session-settled: user-directed — chosen over auto-measured targets and over a mix of both: the owner wants a plain checklist.) Governs R1, R2.
- **A missed goal gets a reason first, then carry-or-drop.** (session-settled: user-directed — chosen over reason-only, carry-only and archive-only reviews.) Governs R4, R5, R6.
- **Weeks run Monday to Sunday and the review shows on the next app open, with no notification.** (assumed default, not yet confirmed by the owner.) Governs R3, R4.
- **Goals get their own tab.** (session-settled: user-approved — chosen over a section inside Recap: a Recap section would sit in a screen opened for charts.) Governs R1.

### Requirements

**Writing and ticking goals**

- R1. The owner can add, rename, tick, untick and delete goals for the current week from a Goals tab.
- R2. A goal is a short title and a done flag. Nothing else is required to add one.
- R3. Every goal belongs to exactly one week, Monday to Sunday, and a week ends at the same local cut-off hour that already ends days and Recap periods.

**Reviewing a week that ended**

- R4. When the app is opened after a week has ended and it holds unticked goals from that week, it asks about them before anything else on the Goals tab. Nothing is asked for a week with no unticked goals.
- R5. For each such goal the owner enters a reason, choosing a past reason with one tap or typing a new one, and then chooses carry or drop.
- R6. Carrying a goal creates it, unticked, in the current week. The missed week keeps the original, marked missed with its reason. Dropping leaves it marked missed and dropped with its reason.
- R7. The owner can postpone the review. A postponed goal is asked about again at the next open and is never lost or silently dropped.

**History**

- R8. Past weeks are listed newest first, each showing every goal with ticked, missed-and-carried or missed-and-dropped, and its reason. Past weeks are read-only.
- R9. Goals and reasons are stored on the phone only, alongside the rest of DayTrace's data, and survive app updates and weekly re-installs exactly as that data does.

### Acceptance Examples

- AE1. **Covers R4, R5, R6.** Given last week held "Climb twice" (ticked) and "Call the bank" (unticked), when the owner opens the app on Monday, then only "Call the bank" is asked about. After a reason and "carry", this week shows an unticked "Call the bank" and last week shows it as missed and carried with the reason.
- AE2. **Covers R5.** Given two earlier reasons "Too tired" and "Forgot", when a new goal is reviewed, then both appear as one-tap choices and a new typed reason is offered the same way next time.
- AE3. **Covers R7.** Given three missed goals, when the owner answers one and postpones the rest, then the other two are asked about again at the next open.
- AE4. **Covers R3.** Given a goal ticked at 01:30 on a Monday, when the cut-off hour is 04:00, then it is ticked in the week that just ended, not the new one.

### Success Criteria

- A week's goals can be written in under a minute and ticked in one tap each.
- After a week with misses, every miss has a reason and an explicit carry-or-drop outcome in history.

### Scope Boundaries

**Deferred to Follow-Up Work**

- Day and month goals, and recurring goals that return every week by themselves.
- Showing a reason next to the recorded time it relates to.

**Outside this plan**

- Targets measured automatically from places or sleep.
- Notifications or reminders.
- Syncing goals with the web app's tasks.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **The week logic is a pure type in `DayTraceCore`, tested without a phone.** It follows the structure the other features use (logic in the core package, storage in the store package, thin SwiftUI on top). (session-settled: user-approved — chosen over putting the logic in the app target: the project's own plan makes testing without a phone the default.)
- KTD2. **Goals go in one new table added by a new migration, `v4-goals`.** Existing migrations and tables are not touched. A migration that only creates a table cannot alter recorded visits, motion or edits. Rows are never deleted by the review.
- KTD3. **A week is identified by the local date of its Monday.** The week boundary comes from the existing Recap period interval, so a week ends at the cut-off hour like days do. Goals store this date string, which makes "an earlier week" a plain string comparison. Cites R3.
- KTD4. **A goal's outcome is stored on the goal, and carrying inserts a new goal.** The goal row holds `done`, an optional resolution (`carried` or `dropped`) and an optional reason, and a carried goal's new row points back to the original. History is therefore never rewritten by a later week. Cites R6, R8.
- KTD5. **A goal is due for review when its week is earlier than the current week, it is not ticked, and it has no resolution.** The review reads this from the data every time, so a postponed or interrupted review resumes by itself with no extra state. Cites R4, R7.
- KTD6. **Reasons are free text; the one-tap list is the distinct reasons already stored, most recent first.** Nothing new is stored for them. Cites R5.
- KTD7. **The review is a sheet shown from the Goals tab when something is due, and the tab carries a count badge.** This avoids a launch-time modal over the recording status screens. Cites R4.

### High-Level Technical Design

```mermaid
flowchart TB
  A[App opens or becomes active] --> B[Reload goals]
  B --> C{Goals in an earlier week, unticked, no resolution?}
  C -- no --> D[Goals tab shows this week]
  C -- yes --> E[Tab badge + review sheet]
  E --> F[Owner picks or types a reason]
  F --> G{Carry or drop}
  G -- carry --> H[Original marked carried; new goal in this week]
  G -- drop --> I[Original marked dropped]
  E -- Later --> D
  H --> C
  I --> C
```

### Implementation Constraints

- Follow the existing store conventions: serial `DatabaseQueue`, one transaction per change, `meta`-style plain SQL via GRDB.
- New Swift files in the app target are picked up automatically (the Xcode project uses a synchronized group), so no project file edit is expected.
- Dates in goal rows use the same local-date string format as `DayConfig.dateString`.

---

## Implementation Units

### U1. Weekly goal logic in the core package

- **Goal:** A pure, tested model of goals, weeks, review-due selection and carry-or-drop outcomes.
- **Requirements:** R1, R2, R3, R4, R5, R6, R7, KTD1, KTD3, KTD4, KTD5, KTD6.
- **Dependencies:** none.
- **Files:** `Packages/DayTraceCore/Sources/DayTraceCore/Goals/WeeklyGoals.swift` (new), `Packages/DayTraceCore/Tests/DayTraceCoreTests/WeeklyGoalsTests.swift` (new).
- **Approach:** A `Goal` value type and a `WeeklyGoals` namespace following the style of `RecapBuilder` in `Packages/DayTraceCore/Sources/DayTraceCore/Compare/Recap.swift`. It provides: the week key for a date, using `RecapBuilder.interval(for: .week, containing:config:)`; the goals of the current week; the goals due for review; applying a review outcome (reason plus carry or drop) as a pure transformation returning the changed and new goals; the list of distinct past reasons, most recent first; and past weeks grouped newest first for history.
- **Patterns to follow:** `Packages/DayTraceCore/Sources/DayTraceCore/Compare/Recap.swift` for week intervals and Monday weeks; `Packages/DayTraceCore/Tests/DayTraceCoreTests/RecapTests.swift` and `TestSupport.swift` for test dates in Europe/Paris.
- **Test scenarios:**
  - Happy path: a goal created on Wednesday has Monday's date as its week key.
  - Edge (AE4): 01:30 on a Monday with cut-off 04:00 belongs to the previous week; 04:30 belongs to the new one.
  - Edge: a week crossing a month and a year boundary gets the right Monday.
  - Review due (AE1): in the new week, an unticked goal from last week is due; a ticked one is not; a goal already carried or dropped is not; a goal in the current week is not.
  - Carry (AE1): carrying marks the original carried with its reason and returns a new unticked goal in the current week pointing back to it; the original keeps its week.
  - Drop: dropping marks the original dropped with its reason and returns no new goal.
  - Reasons (AE2): distinct past reasons come back most recent first, with different capitalisation or trailing spaces treated as one; an empty reason is rejected.
  - Error: a title that is empty or only spaces is rejected.
  - History: past weeks list newest first and the current week is excluded.
- **Verification:** `swift test` in `Packages/DayTraceCore` passes with the new tests.

### U2. Goals storage

- **Goal:** Goals and their outcomes persist in the phone's database.
- **Requirements:** R1, R6, R8, R9, KTD2, KTD4.
- **Dependencies:** U1.
- **Files:** `Packages/DayTraceStore/Sources/DayTraceStore/DayStore.swift` (modify), `Packages/DayTraceStore/Tests/DayTraceStoreTests/DayStoreTests.swift` (modify, or a new `GoalStoreTests.swift` beside it).
- **Approach:** Register a `v4-goals` migration that creates a goal table after `v3-place-stats`. Add store methods to read all goals, insert a goal, update a goal's title or done flag, delete a goal, and save a review outcome, which changes the original and inserts any carried goal in one transaction.
- **Patterns to follow:** the existing migrations and `meta` / `namePlace` methods in `DayStore.swift`; in-memory `DayStore()` in `DayStoreTests.swift`.
- **Test scenarios:**
  - Round trip: an added goal reads back with the same title, week and flags.
  - Migration safety: a database already holding visits and edits opens after the migration with that data unchanged.
  - Review outcome: carrying stores the original as carried and the new goal in one step; a simulated failure between them leaves neither change.
  - Delete: removing a current-week goal removes only that goal.
  - Persistence: reopening a file-backed store returns the same goals.
- **Verification:** `swift test` in `Packages/DayTraceStore` passes.

### U3. App model wiring

- **Goal:** The app model exposes the current week's goals, what is due for review and history, and refreshes them when the app opens.
- **Requirements:** R4, R7, KTD5.
- **Dependencies:** U1, U2.
- **Files:** `DayTrace/AppModel.swift` (modify).
- **Approach:** Add published goal state loaded in `reload()` alongside days and places, and actions for add, rename, tick, delete and answer-a-review that call the store then reload. Due-for-review is recomputed from the data on every reload, so `didBecomeActive` already refreshes it after a week boundary passes while the app was in the background.
- **Patterns to follow:** existing `reload()` and `name(_:as:)` in `DayTrace/AppModel.swift`.
- **Test scenarios:** Test expectation: none -- the app target has no test target in this repo; behavior is covered by U1 and U2 and checked in the simulator in U4.
- **Verification:** the app target builds for the simulator.

### U4. Goals tab

- **Goal:** The owner can write, tick, edit and delete this week's goals and browse past weeks.
- **Requirements:** R1, R2, R8, KTD7.
- **Dependencies:** U3.
- **Files:** `DayTrace/UI/GoalsView.swift` (new), `DayTrace/UI/RootView.swift` (modify).
- **Approach:** A new tab in `RootView` with a list for the current week (add field, tap to tick, swipe to delete, tap title to rename) and a history section of past weeks, each with outcome and reason per goal. The tab shows a badge with the number of goals due for review.
- **Patterns to follow:** `DayTrace/UI/PlacesView.swift` (NavigationStack, List, sections, naming sheet) and the tab declarations in `DayTrace/UI/RootView.swift`.
- **Test scenarios:** Test expectation: none -- SwiftUI screen with no logic of its own; checked in the simulator with seeded goals (add, tick, rename, delete, empty week, a week of history).
- **Verification:** the app builds; the screen renders in the simulator for an empty week, a week with goals, and a history of two past weeks.

### U5. Weekly review sheet

- **Goal:** After a week ends, the owner is walked through each unticked goal: reason, then carry or drop, or later.
- **Requirements:** R4, R5, R6, R7, KTD6, KTD7.
- **Dependencies:** U4.
- **Files:** `DayTrace/UI/GoalReviewView.swift` (new), `DayTrace/UI/GoalsView.swift` (modify).
- **Approach:** A sheet presented from the Goals tab when something is due. It shows one goal at a time with the past reasons as tappable choices, a text field for a new reason, and Carry, Drop and Later buttons. Carry and Drop need a non-empty reason. Later moves to the next goal without changing the data. When no goal is due the sheet closes.
- **Patterns to follow:** the naming sheet in `DayTrace/UI/PlacesView.swift`.
- **Test scenarios:** Test expectation: none -- the outcomes are covered by U1 and U2. Simulator check: AE1, AE2 and AE3 end to end with goals seeded in last week, including closing and reopening the app between answers.
- **Verification:** the app builds; the three acceptance examples hold in the simulator.

---

## Verification Contract

| What | Command | Applies to |
|---|---|---|
| Core logic tests | `swift test` in `Packages/DayTraceCore` | U1 |
| Store tests | `swift test` in `Packages/DayTraceStore` | U2 |
| App builds | `xcodebuild -project DayTrace.xcodeproj -scheme DayTrace -destination 'generic/platform=iOS Simulator' build` | U3, U4, U5 |
| Screens and review flow | run in the iOS simulator, using the `-startTab` launch argument and seeded goals | U4, U5 |

Device testing is grouped at the end by the owner's choice and is not part of this plan's verification.

## Definition of Done

- All requirements hold: R1 to R9 and the four acceptance examples.
- Both package test suites pass, and the app builds for the simulator.
- Existing tests still pass and the existing migrations are unchanged.
- No dead-end or experimental code from abandoned attempts is left in the diff.

---

## Risks & Dependencies

- **Existing data:** the only change to the live database is one new table. Mitigated by KTD2 and the migration-safety test in U2.
- **Week boundary:** using the cut-off hour means a goal ticked in the small hours of Monday counts for the week just ended. This is deliberate (R3, AE4) and matches how days work today.
- **Assumed defaults:** Monday to Sunday weeks and review on next open without notification are not yet confirmed by the owner. Both are cheap to change before U3.
