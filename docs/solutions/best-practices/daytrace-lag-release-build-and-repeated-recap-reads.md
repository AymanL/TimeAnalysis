---
title: "DayTrace felt slow everywhere: the phone ran Debug builds, and one SwiftUI render rebuilt the recap dozens of times"
date: 2026-10-06
module: DayTrace iPhone app
component: frontend
problem_type: performance_issue
category: best-practices
symptoms:
  - "Every screen felt laggy: launch, tab switches, scrolling and taps"
  - "Switching between days on the Recap tab was the slowest interaction"
root_cause: logic_error
resolution_type: config_change
severity: medium
tags: [swiftui, performance, ios, release-build, computed-property, daytrace]
---

# DayTrace felt slow everywhere: the phone ran Debug builds, and one SwiftUI render rebuilt the recap dozens of times

## Problem
DayTrace (the sibling repo named DayTrace) felt laggy on the owner's iPhone 12 on every screen. Two independent causes stacked up, and neither shows in the final code alone.

## Symptoms
- Launch, tab switches, scrolling and taps were all sluggish, not one screen.
- Day-to-day switching on Recap was the worst case.

## What Didn't Work
- Suspecting `AppModel.reload()` first. It does re-derive the whole history (about 700 days) after every action, and that looked like the global cause. It was never fixed or measured, because the two fixes below were enough: the owner reported "way better". Treat it as the next suspect if lag returns; `reload()` now logs its timings to the in-app event log (`reload: spans … ms, derive … ms, rest … ms`, Health tab).

## Solution
1. **Install Release, not Debug.** The deploy recipe had used `-configuration Debug`, which compiles Swift with `-Onone`. Rebuilding with `-configuration Release` and installing over the app removed most of the general sluggishness with no code change. The Release build has no debugger attached.
2. **Build derived expensive values once per render.** `RecapView.recap` was a computed property that walked every segment of the history. One render read it dozens of times: `weight(_:)` called it once per slice, and the title, the arrow buttons, the tap handler and the sector labels each called it again. `RecapView` and `SliceDetailView` now keep the result in a small reference-type cache keyed by period, date and `AppModel.segmentsVersion` (bumped each time the history reloads). Committed in the DayTrace repo on branch `perf/release-build-and-incremental-reload` (not merged when this was written).

## Why This Works
Debug code is several times slower for GRDB, Charts and SwiftUI diffing, so a small amount of waste becomes visible lag. A computed property in a SwiftUI view looks free, but it re-runs on every read, so a property that scans the full dataset multiplied by every reader per render dominates the frame time, and the animation on a day switch triggers more renders.

## Prevention
- Install and judge performance on a **Release** build. Do not diagnose lag on Debug.
- Build the cheap thing first: switching to Release costs nothing and ruled out the biggest cause before any refactor.
- In a SwiftUI view, do not put a scan over the dataset in a computed property that several helpers read. Compute it once per render, or cache it against a version counter of its input.
- Build into a folder on the project's disk (a git-ignored folder named DerivedData inside the DayTrace repo), not the system temp folder. A full system disk made every shell command fail until space was freed.

## Related Issues
- Not verified on the device with measurements: the owner's report ("way better") is the only evidence, and no timings were collected.
