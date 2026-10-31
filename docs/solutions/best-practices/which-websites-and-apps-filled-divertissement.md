---
title: "Which websites and apps filled Divertissement: read RescueTime's API, not iPhone Screen Time"
date: 2026-10-31
category: best-practices
module: rescuetime site usage
problem_type: best_practice
component: tooling
severity: medium
applies_when:
  - "Someone wants to know what a Divertissement (or other screen-time) stretch was spent on: YouTube, X, Instagram, Twitch, a film"
  - "Someone proposes reading iPhone Screen Time from DayTrace through FamilyControls or DeviceActivity"
  - "data/rescuetime/ has a gap, or a day older than three months is needed"
  - "The site numbers on the dashboard disagree with what the owner remembers"
tags: [rescuetime, screen-time, divertissement, daytrace-dashboard, device-activity, data-import]
---

# Which websites and apps filled Divertissement: read RescueTime's API, not iPhone Screen Time

## Context

Most stretches are labelled plain "Divertissement" on the phone, with no detail. On 2026-10-31 the owner asked for a separate source that says whether a stretch was YouTube, X, Twitch or something else. This session looked at three sources before choosing one.

## Guidance

**Use RescueTime's Analytic Data API from the Mac.** It is the only source that gives what was used, with times, and that a script can read. `rescuetime.py pull` (TimeAnalysis) saves one file per day in `data/rescuetime/` from the interval report (`perspective=interval`, `resolution_time=minute`, `restrict_kind=activity`). The key goes in `data/rescuetime.local.json`. Each row covers one 5-minute slot and gives the seconds spent on one site or app (`SLOT_SECONDS = 300` in `rescuetime.py:34`, `SiteUsage.slot` in DayTrace's `SiteUsage.swift:9`). DayTrace's `Tools/Dashboard/daytrace-dashboard` runs the pull before every build (`daytrace-dashboard:103`).

What the data is, and what it is not:

- **Mac only.** RescueTime has no access to the iPhone. Whatever a stretch's sites leave of its length is "off the Macs": the phone, the TV, or a Mac left untouched. On the week of 26 Oct this was 41% of Divertissement. Every early-morning stretch had nothing on the Macs, which points to the phone in bed.
- **Both Macs are merged.** Both Macs report to the same account, and the API has no device field. In practice the two are almost never used at the same moment: only one 5-minute slot in two weeks held more than 300 seconds. Apps installed on only one Mac (Airflow, mpv, Zoom) show both machines are uploading.
- **Idle and background time are not counted.** RescueTime stops counting after 5 minutes without keyboard or mouse input (`idle_time_start: 300` in `~/Library/RescueTime.com/rescuetimed.json`). It also counts only the app in front. A long full-screen video can therefore come out partly as "off the Macs".
- **Three months of history only.** The free plan keeps three months: on 2026-10-31 the oldest day the API returned was 2026-07-31. Whatever has not been saved is lost after that. `days_to_pull` (`rescuetime.py:44`) restarts from the last saved day, which may have been saved before the day ended, so a missed week loses nothing as long as a pull runs within three months. A first pull goes back `FIRST_PULL_DAYS = 92` (`rescuetime.py:35`).
- **Nothing to read locally.** The app's queue in `~/Library/RescueTime.com/activities/` is uploaded and emptied every 30 minutes, so the API is the only source.
- **Local times.** Slot times have no time zone. They are read as Europe/Paris, which is only right while the RescueTime account is set to Paris.

## Why This Matters

Two other sources look like the obvious answer, and both are dead ends for a database:

- **iPhone Screen Time through DayTrace (FamilyControls / DeviceActivity), as concluded in this session.** A `DeviceActivityReport` extension can draw per-app minutes inside DayTrace. However, it runs in a separate sandboxed process with no network and no way to pass the numbers back, so DayTrace can never save them. Apps like Jomo work the same way: they show the data, they never hold it. `DeviceActivityMonitor` threshold events ("YouTube passed 10 min") are the only signal an app can store, and they are far too coarse.
- **Screen Time synced to the Mac (Biome `App.InFocus` streams, formerly `knowledgeC.db`).** This could add the iPhone side, if "Share Across Devices" is on. It was not checked: listing those folders gave "Operation not permitted" without Full Disk Access. The format is an undocumented Apple binary format (SEGB with protobuf inside). It is the next thing to try for the time off the Macs, not a working source.

Without this note, the next attempt would likely start by building the DeviceActivity route in DayTrace, and only find the sandbox wall after the work is done.

## When to Apply

- Before adding any "what was on screen" feature to DayTrace or TimeAnalysis.
- When `data/rescuetime/` stops getting new days. Run `python3 rescuetime.py pull`; a network or key failure prints one line naming the day.
- When interpreting "off the Macs": it is not phone time, only "not seen on either Mac".

## Examples

```bash
python3 rescuetime.py pull     # save the days not saved yet into data/rescuetime/
python3 rescuetime.py sites    # sites per Divertissement stretch of the dashboard's latest week
```

The desktop dashboard shows the same numbers: Divertissement in "Every activity" opens a dropdown of sites, and "See every stretch, site by site" lists each stretch (DayTrace README, Desktop dashboard).

## Related

- `docs/solutions/best-practices/getting-place-coordinates-out-of-life-cycle.md`: the same kind of question (which copy of the data actually holds what is needed) for Life Cycle.
