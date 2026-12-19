---
name: kotlin-footguns
description: "Catalog of 228 Kotlin / Compose / Compose Multiplatform / Android pitfalls (maxrave-dev/kotlin-footguns, GPL-3.0). When writing or modifying Kotlin/Compose code, reviewing a Kotlin diff, or hitting a Kotlin problem that compiles but behaves strangely or only crashes on low-end devices, read this entry first, open the matching area's original entries by route, and run footgun-scan on the diff before merging. Not needed for pure docs, pure data, or non-Kotlin/Compose changes."
license: GPL-3.0
---

# Kotlin Footguns

Upstream `maxrave-dev/kotlin-footguns`: an area-index skill plus one markdown per pitfall, opened on demand, never loaded wholesale.

## Hard rules
1. Read the original on a match: `Read skills/<area>/SKILL.md` for the index first, then `Read skills/<area>/references/<trap>.md`; never guess the content from the entry name.
2. The scan reports shapes, not conclusions: any `likely` hit from `scan.py` must be checked against the original trap entry and its exception conditions before it can be called a real hit.
3. Project hard rules come first: no local compilation, cloud CI only, progress reported only as HEAD sha + CI green/red.

## Pre-commit scan
```bash
python3 references/kotlin-footguns/skills/footgun-scan/scripts/scan.py --base <BASE_SHA>
```
- By default it looks only at added lines in the working tree/index relative to HEAD; use `--base` for a branch; use `--all <path>` for a full audit (noisy — run only on a specific path).
- A hit prints `-> trap file`; open that path and judge for yourself. With `--fail`, any `likely` hit exits 1 and the scan can serve as a merge gate.
- Note: `--base` only works well in a clean worktree where the working tree HEAD is the branch tip. If the working tree HEAD is an unrelated snapshot, the diff scans the whole repository and becomes extremely slow; point `--base` at a sha adjacent to HEAD instead, or run it inside the subagent's own worktree.

## Routing table (what you are doing → area)
- Compose screens: navigation, adaptive layout, insets, pager, top bar, sheets, list drag/multi-select, sliders, text fields, settings pages, one-shot side effects → `compose-screens-footguns` (32)
- Visuals: themes and color tokens, illustration palettes, gradients/scrims, glow, glass and particles, animation, image loading, charts and percentages → `compose-visuals-footguns` (36)
- Data layer: migrations, NOT IN and NULL, LIKE escaping, delete order, local-time bucketing, import, cache, paging → `data-layer-footguns` (26)
- Build and desktop: JNA, packaging, memory, signing, R8, deep links, Gradle and CI release → `desktop-and-build-footguns` (24)
- Engineering method: run the decisive experiment first, read build logs bottom-up, "empty actual value = not written", check shared handles before removing a feature, read commit history critically → `engineering-method-footguns` (9)
- Multi-module architecture: module boundaries, expect/actual, Koin/ViewModel scopes, layering, version catalog, overload erasure → `kmp-architecture-footguns` (25)
- Audio: crossfade, audio focus, fade in/out, loudness, DSP, queue and shuffle, progress restore, Service lifecycle → `media-playback-footguns` (33)
- Network: Ktor client, defensive parsing, fake OK, auth callbacks, backoff retry, downloads, WebSocket, clock sync → `remote-api-footguns` (17)
- State and background: StateFlow combining, flatMapLatest, Job lifecycle, ViewModel base classes, WorkManager, backup, crash reporting, Glance → `state-and-background-footguns` (23)
- WebView: startup hang on low-memory devices, renderer process kill taking down the host, AndroidView lifecycle and cookies → `webview-footguns` (3)
- Scan a diff → `footgun-scan`

## Division of labor with the existing gates
- `scratch/precheck2.py`: non-code / empty-diff first pass.
- `docs/tools/kotlin_sanity.py`: three classes of compile-level errors (package name, non-Composable context, Compose scope).
- This skill's `footgun-scan`: semantic-level shapes (trailing lambda bound to the wrong parameter, nullable assigned to non-null, StateFlow combining, insets stacking, etc.).
- All three run together in `docs/tools/presubmit.sh` (since 2026-12-14: presubmit must be green before any Kotlin diff enters main).