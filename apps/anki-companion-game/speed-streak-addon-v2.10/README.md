# Speed Streak 2.10.4 · Private testing build

## Update regular Anki on Windows

Close Anki, run this from the build folder and open your regular Anki shortcut.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install_to_anki.ps1 -DeveloperLab
```

This test build also enables resizing, single-color pieces and review buttons by default. Explicit choices stay saved. Only use `-Preview` if you specifically want a separate Anki data folder.

## Compare at 1,500 cards

Open **Speed Streak → Compare at 1,500 cards**. Use the slider or type a count from 0 to 1,600. Choose Fusion, Classic or Crystal Reactor, then switch between **AnkiWeb 2.05** and **Full history**. Both use the same sample ratings. Switching views stops playback at the same count. Try **+1 card** at 1,499 or 1,500. Playback allows 800 ms per card so a normal Fusion addition can finish. The sample has no collection bridge and does not alter history, scores or settings.

The baseline uses the original dark visuals from [the AnkiWeb package](https://ankiweb.net/shared/info/1237336370), build `2.05-user-requests.12` downloaded on 2026-12-20 for Anki 25.09.4. Only its two visual files are bundled as `web/ankiweb_205.css` and `web/ankiweb_205.js`. A separate frame runs them locally with the same crop and synthetic input as the new view. Original clipping or lag may be visible. Light is available on Full history. [See all nine comparison screenshots](tests/history-2104/).

For real reviews, enable **Suggestion Lab → Full history → Try in reviewer**. This is off by default. The first ten groups use the existing renderer. After that, a cached canvas holds the older groups and a second canvas draws the latest group. Fusion retains rating proportions per 50-card ring. Classic fits every dot into the pane. Crystal reuses the existing facet geometry in a flat layer. Older pieces rotate together. The layers have fixed pixel dimensions, so details will blend at large counts. Rebuilding an entire layer still takes longer as the streak grows. Single-color settings still apply in review.

## What to try

Under **Speed Streak → Suggestion Lab**, select a request for its instructions and test. **Enable in Settings** changes the same option you see in Settings. **Try in reviewer** activates a private trial. **Turn off trials and linked options** resets the switches and keeps your votes. **Keep**, **Skip** and **Undecided** are independent of activation. Use **Copy build choices** when ready.

| Settings | Quick check |
| --- | --- |
| [Gameplay](tests/light-210/scoring.png) → [Review controls](tests/light-210/review-controls.png) | Choose Classic Points or Time Boost first. Enable the buttons, pause and tap a flag. Selected buttons fill with color. |
| [Timers → General Timers](tests/light-210/run-options.png) | Leave early, finish a deck and restart Anki separately. Each has its own switch. Both new run-ending switches start on. |
| [Visuals → Pane and colors](tests/light-210/pane-colors.png) | Set one color, rate Hard and Easy, then turn it off to restore your saved palette. Enable resizing and drag the visible edge facing the review card or the gap beside it. Double-click to reset. |
| [Visuals → Timer Appearance](tests/light-210/timer-options.png) | Try the hourglass and the two alternate top bars. Session Pace and Hourglass start on. |
| [Suggestion Lab](tests/light-210/lab.png) | Compare options and try the last five seconds of the bank on a timed card. |
| Compatibility Window | Minimize it, review a few cards and restore from the Windows taskbar. If an inline panel interferes with AMBOSS or AnkiHub, try this window. |

**Hourglass** uses the glass outline to transfer approximately the same visible area of sand per second. The stream ends at the rising pile. [See the 12-second sequence](tests/light-210/hourglass-progress.png).

**Session Pace** displays just the label, balance, change and bar over the card. It resets on leaving review. It adds unused seconds and subtracts overtime on timed sides. The marker shows the starting balance for this side. For example, taking 6s and 16s with two 10s limits gives −2s overall. The display adds no scoring rule.

**Shared Time Bank** starts at 2 minutes per visit. Each completed timed card adds 12s. At zero the streak ends and the display holds at zero. Rate the current card untimed without a reward. The next timed card gets a fresh bank.

**Review Later deck moves** are a private trial. Select a regular deck or create Review Later. Flag a practice card in the reviewer, check the confirmation, then unflag it. Automatic return starts on within the trial and depends on a local record of the original deck. Leave the trial on during both steps. Test Undo, Redo, manual moves and deleting the destination in a disposable collection. Deck changes may affect scheduling options and can sync. Turning off the trial does not undo moves. Do not use it on a real collection until tested.

## Light screenshots

Open Visuals → Theme & Colors → Light. Orbital Rings is now Pulse Rings. The existing visual selection and palettes carry over. Singularity keeps a dark center for contrast and a readable counter if WebGL is unavailable.

[Six layouts at 31 cards](tests/light-210/all-six.png) · [Hourglass, pause and visual menu](tests/light-210/controls.png) · [Timer and button states](tests/light-210/timers.png) · [Independent colors](tests/light-210/colors.png) · [Individual images](tests/light-210/)

These are captures of the add-on in an Edge test harness and native Anki Qt dialogs with sample state. Use Node with Playwright and Edge to run `node tests/preview_210.cjs`. Run `tests/smoke_native_210.py --screenshots` with the Anki Python environment for the settings images.

## Replacement and rollback

Only if you intend to **replace** your usual version, close Anki and run the first command below. To go back to 2.09.1, close Anki again and use the second command from this same directory. Each installation saves prior add-on folders under Anki2\addons-data\speed-streak-install-backups and carries forward settings and user files. Reinstalling does not roll back collection changes or run history.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install_to_anki.ps1 -DeveloperLab
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ..\speed-streak-addon-v2.09\install_to_anki.ps1 -DeveloperLab -PreviousAddonFolderNames speed_streak_v2_10
```

The developer installer adds `user_files/enable-suggestion-lab`. Remove this marker with Anki closed to hide the Lab. The package excludes private settings and markers. Profile options and votes live under `addons-data/speed_streak` in `review-options.json` and `suggestion-lab-210.json`. On the first upgrade, earlier Lab votes, sound pools and destination choices carry over. Active 2.09 trials stay off. An isolated preview starts clean.

## Earlier releases

<p><strong>High-yield recent changes since v1.16</strong></p>
<ul>
  <li>Added <strong>Time Boost</strong>, which replaces score with earnable Boosts that can add time before the timer expires</li>
  <li>Added optional <strong>No Pause</strong> and <strong>No Undo</strong> settings for users who want to prevent pausing or undoing reviews to maintain a streak</li>
  <li>Added <strong>Singularity</strong> and <strong>Crystal Reactor</strong> as progressive visual alternatives to Sphere and Brick</li>
  <li>Added an optional <strong>Review Later deck-page button</strong> showing how many cards were added to Review Later today</li>
  <li>Added an experimental <strong>WebGL satellite renderer</strong> for the Sphere view</li>
  <li>Added <strong>window position presets</strong> for the External Window mode</li>
  <li>Added a <strong>Review Time Drains Last</strong> option so future Time Drain repeats can move behind the rest of the current session</li>
  <li>Added an optional non-blocking <strong>Auto-Pause Time Drains</strong> mode that displays <strong>--</strong>, freezes every Speed Streak timer, and keeps the card answerable until the next card</li>
  <li>Restored a hidden developer-only control for manually setting the streak/satellite count</li>
</ul>

See [USER_REQUESTS_TEST_CHECKLIST.md](USER_REQUESTS_TEST_CHECKLIST.md) for the new settings and release testing.

## Pulse Rings

Select **Pulse Rings** in **Settings → Visuals**, or open the stellar icon beneath the scene. It starts in **Smooth (60 FPS)**. Existing Prism Gate selections and palettes automatically open as Pulse Rings because the persisted visual key is retained.

- Start with a quiet seed. Each answer adds a permanent rating-colored segment, with a white diamond marking the newest piece. Ten segments complete a ring; the next answer starts a larger ring. From the first earned piece, rings rotate steadily: clockwise, counterclockwise, clockwise, and so on. Segment order follows each layer's direction, keeping the newest piece on the leading edge. Progress stays visible after the answer pulse fades and in Still mode.
- Every ten answers completes a glowing coil. Neighboring rings rotate in opposite directions.
- **Still** updates on each answer. **Smooth** targets 60 FPS at 1× pixel density. **Rich** adds detail at up to 1.5× pixel density. Both cap each canvas edge at 960 pixels.
- Uses browser frame synchronization directly. The first draft's 20–24 FPS timeout-plus-frame scheduling has been removed.
- Stops while paused, hidden, collapsed, disabled, or behind its settings panel; honors OS reduced motion. Switching away releases its canvas, observer, and callbacks.
- Two tiny cached glow sprites, two bounded plasma-disc caches, and two earned-ring caches provide luminous detail without redrawing every curve at 60 FPS, live blur filters, external assets, or additional dependencies. Alternating rings share a cache, so rotation adds only one image composite per frame rather than a separate canvas for every ring. The Canvas 2D renderer remains portable across Anki on Windows, macOS, and Linux.

Open `tests/prism_gate_harness.html` for the updated interactive Pulse Rings preview. Current measurements are in `PERFORMANCE.md` and `tests/hypernova-benchmark.json`. The original `prism-benchmark.json` is a historical baseline for the superseded draft.

`tests/hypernova-progression.png` compares twelve settled states from 0 through 100. The canvas-only progression test verifies 1→2 and 12→13 without relying on the number, retains earlier pieces, and checks individual upgrades beyond 100.

### Install / replace the previous version

Close Anki, then run this PowerShell command from any directory on this Windows machine:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\sterl\Documents\GitHub\The-Library\apps\anki-companion-game\speed-streak-addon-v2.10\install_to_anki.ps1"
```

The installer replaces earlier Speed Streak folders and preserves `meta.json` settings and `user_files` data. Restart Anki, then select Pulse Rings. The Windows installer refuses to run while Anki is open.

On macOS or Linux, close Anki and run `sh install_to_anki.sh` from this folder. The shell installer selects the macOS Application Support directory or Linux `${XDG_DATA_HOME:-$HOME/.local/share}/Anki2/addons21`; `ANKI_ADDONS_ROOT` can override it for a custom installation. The `.ankiaddon` package also installs through Anki's **Tools → Add-ons → Install from file** on all three platforms.

## Changelog

### 2.07 (from v2.06)

- Adds an optional blue previous-sprint time between the live time and comparison record, controlled under Sprint Timer.

- Adds separate 50–200% text-size controls with plus/minus buttons for Sprint Time and streak records. Each scales its labels and numbers proportionally; 100% preserves the original sizes.

- Adds optional Sprint Time with strict interruption resets, configurable Undo handling, comparable records, Time Drain pause/tamper tracking, and a compact side-panel display.
- Places Sprint Timer beside General Timers and Special Timers, and opens that exact settings section from the side-panel time display. Deck-specific timer controls use the same outlined toggle as the other special timer types.
- Keeps the free first question and Settings outside Sprint Time. The final Time Drain review phase stops the sprint clock while retaining Time Drain audit details for the record.
- Adds separate title visibility controls for the existing best-streak display, Sprint Time, and Sprint Time's comparison value.
- Makes the Sprint Time display clickable so it opens its Timer settings, applies the comparison-title visibility toggle, and shows minutes and seconds until the duration reaches one hour.
- Shows the comparison record by default, with a separate Sprint Timer setting to hide the entire record row while keeping the live Sprint Time visible.

### 2.06 (from v2.04)

- Removes repeated saved-record date formatting/DOM reconstruction and visual-selector SVG replacement during answers. Actual record, palette, selection, and date changes still update normally.
- Avoids redundant Hypernova canvas-buffer resets when layout notifications do not change its pixel dimensions. Answer rings retain their full duration and motion.

- Replaces the initial Prism Gate draft with Hypernova, its independent color editor, 60 FPS motion levels, stellar selector icon, and updated introduction.
- Adds bounded rendering, reduced-motion and inactive-state lifecycle checks, and an interactive preview.
- Adds Linux path support and unmatched-glob handling to the shell installer/build scripts.
- Adds upgrade/reinstall tests that verify retained settings and data using an isolated fixture.


### 2.04 (from v2.03)

- Replaces the former support-only menu item with a restrained `Help / Feedback` hub linking to the AnkiWeb review page, a pre-addressed Reddit feedback message for bugs and feature requests, and optional Ko-fi support.
- Adds dedicated streak-record history whose all-time best is the best completed Speed Streak card count, separate from the existing correctness streak statistic.
- Adds four review-window display choices in Settings: Off, Streak Strip, Five Streaks, and Best Only. Best Only is the default.
- Adds Recent 5, Best 5, and Today score sets, plus ranked and chronological row ordering; Today uses only today's completed runs as the benchmark.
- Updates the restrained Best/Live streak strip after every answer, including the first live streak before any record has finished.
- Keeps the five-row list in normal layout flow, centered to the same width as the Boost bar, with compact responsive behavior for short or narrow windows.
- Adds an optional, non-interrupting new-best-streak celebration.
- Expands each run with first-to-last streak duration, total in-game answering time, manual pause count/time, Review-exit count/time, restart continuation, Undo use, and end reason.
- Allows individual completed streaks, the current best streak, or all streak-record history to be deleted; the best is always recalculated from remaining records.
- Preserves the existing Resume Run After Restart setting as the authority for whether a run continues across Anki restarts.
- Rebinds statistics after Anki opens a profile so completed runs are written to that profile's persistent data instead of an initialization-time fallback folder.
- Adds an independent 0–200% volume control beneath every event and countdown sound; 100% is the midpoint and 200% is twice its linear output level.
- Preloads and silently primes countdown cues, waits for decoder readiness before sync previews begin, and applies the selected volume in previews and live reviews.
- Expands waveform support to ordinary and extensible PCM/float WAV uploads without reading an entire large file into memory.
- Shows All-time + recent 5 only when the review-window display is Five Streaks; stale combinations under another display normalize to All-time best.

### 2.03 (from v2.02)

- Retains the direct PyObjC macOS experiment for reference but keeps it disabled after Anki's macOS launcher proved unsafe for automatic dependency installation.
- Uses the existing embedded-browser Gamepad haptics route automatically on macOS; Speed Streak performs no Python dependency installation during startup.
- Keeps every existing visual, setting, haptic assignment, Windows backend, and browser fallback unchanged; the Swift helper remains a secondary fallback candidate.
- Adds a standalone Swift proof of concept for native macOS controller haptics through Apple's GameController and CoreHaptics frameworks.
- Adds automatic controller discovery, connect/disconnect handling, background monitoring, capability reporting, and NDJSON diagnostics in the helper.
- Reuses every existing `HAPTIC_PATTERN_LIBRARY` pattern and maps strong/weak motors to native handle localities with a single-channel default fallback.
- Allows controller-free helper startup so a remote Mac can validate compilation, launch, Apple-framework initialization, IPC, status, clean shutdown, and safe fallback without pretending physical vibration was confirmed.
- Adds a macOS-only, deliberately opened diagnostic report with stage-by-stage failures, bounded helper telemetry, architecture/signature/Gatekeeper probes, and a copyable support snapshot.
- Records physical rumble confirmation separately in `POC_VALIDATED.json`; the marker is diagnostic evidence rather than a launch gate.
- Selects the backend automatically by capability, keeps the browser Gamepad implementation as the fallback, and prevents duplicate output whenever the native backend owns haptics.
- Restarts a crashed helper up to three times per minute, then remains safely on fallback instead of looping indefinitely.
- Adds a universal Developer ID signing/notarization build path and an explicit Bluetooth/USB, Apple Silicon/Intel validation matrix.
- Leaves Windows XInput and optional Steam Input behavior unchanged.

### 2.02 (from v2.01)

- Adds a second toggle beneath `Review Time Drains Last` on the Time Drain card overlay.
- Adds a non-blocking Time Drain timer freeze that keeps the Anki card fully answerable, does not activate the normal pause overlay, and does not count toward pause statistics.
- Keeps the soft pause active through the question and answer sides, then clears it automatically when the card changes or Review is exited.
- Displays `--` in the horizontal timer, main timer, and Time Drain overlay while the soft pause is active.
- Makes both Time Drain toggle tooltips dismiss normally after pointer or keyboard focus leaves the control.

### 2.0 (AnkiWeb update from v1.21)

- Makes the circular timer clickable and shows a small, forgiving `Adjust timers` action that opens the Timers settings page directly.
- Replaces the ambiguous haptics glyph with a compact game-controller icon and vibration marks.
- Rebuilds Visual Colors around a Crystal, Satellite, Brick, or Singularity selector without changing the live visual being used.
- Stores rating and visual colors independently for each visual while migrating existing global colors into each palette on first load.
- Simplifies Crystal colors to Single Crystal Color and Rating Colors; the former retains the original Ice appearance until the user chooses a custom color.
- Uses Crystal, satellite, brick, and singularity-specific swatch drawings and warns before closing the editor with unsaved changes.

- Refreshes the one-time What’s New guide for 2.04 with actual-interface examples of Streak Records and Countdown Cue controls, direct links to both settings sections, a macOS haptics testing request, and an optional Ko-fi action; the previous Time Boost guide remains below it as Prior Update.
- Uses cropped screenshots rendered from the real 2.0 interface in both the in-add-on guide and the paste-ready AnkiWeb description.
- Adds `Singularity` as a fourth visual mode in both the inline visual selector and native Settings.
- Starts with a restrained dark gravity seed and escalates the persistent scene at every 10-card streak boundary.
- Adds major corona and phase-ring transformations every 50 cards, plus larger apex rings and radial energy spokes every 100 cards.
- Gives each completed answer a rating-colored inward comet and shockwave; Again, timeout, and reset collapse the core into a red-white debris burst.
- Adds a distinct gravity-well selector icon made from inward-curving streams around a central void, clearly separated from the Satellite Orbit icon and its orbiting dots.
- Uses one dedicated WebGL canvas with a procedural warped grid and event horizon plus a single batched point-sprite draw for sparks.
- Adds Efficient, Balanced, and Full resource levels with capped canvas resolution, particle counts, and frame rates. Paused and hidden scenes stop their animation loops.
- Preserves all existing visual modes and makes the center-orb color drive the Singularity core, grid, corona, and ambient sparks while answer comets retain rating colors.
- Upgrades the Singularity with moving neon particle clusters that ignite around the field, spiral inward, and settle into the revolving accretion stream instead of leaving a nearly stationary answer path.
- Makes every 10-card milestone emit an expanding dense particle circle that is recaptured by the core; every 50-card milestone uses a larger five-point star outline, including 100-card boundaries without adding a separate competing effect.
- Sends a short-lived yellow electric shock, expanding energy ring, and capped lightning fan across the entire panel whenever Time Boost earns a new Boost.
- Keeps the new spectacle bounded: all ambient, answer, decade, and 50-card particles are generated procedurally into the existing single batched point draw with quality-specific hard caps.

### v1.35 (from v1.34)

- Reorganizes Settings into focused Gameplay, Timers, Visuals, Audio/Haptics, Shortcuts, and Tools pages instead of one long stack of sections.
- Keeps changes live while making the current category and each page's purpose immediately clear.
- Preserves the fast settings path: the dialog is retained between opens, while special timers, audio routing, and haptic editors remain lazily constructed only when requested.
- Keeps the hidden `Ctrl+Shift+W` Developer Preferences toggle window-wide and automatically reveals Developer Testing on the Gameplay page when enabled.
- Reorganizes Visual Colors into Shared Rating Colors and Visual-Specific Colors so satellite ratings, the Sphere center, and a single-color Crystal formation have unambiguous controls.
- Gives crystals their own dedicated color and renames the Crystal sources to Ice, Rating Colors, and Single Crystal Color; legacy single-color crystals keep their prior central-orb color during migration.

### v1.34 (from v1.33)

- Adds configurable Crystal Reactor color styles while preserving the existing Ice Crystal appearance as the default.
- Adds Answer Colors, which gives every earned crystal the configured Hard, Good, or Easy rating color with automatically shaded facets.
- Adds Central Orb Color, which creates a coordinated monochrome crystal formation from the configured central-orb color.

### v1.33 (from v1.32)

- Uses `Time Boost` as the default gameplay mode for new/default configurations, while keeping `Legacy Points` available as an alternate mode.
- Keeps the streak and visual growth in Time Boost mode while replacing score and multiplier with a capped Boost bank.
- Starts new Time Boost runs with three Boosts, earns another every ten completed cards, and caps the bank at five Boosts; all three values are configurable.
- Shows the Boost bank as filled and theme-muted lightning-bolt slots, with an automatic compact fraction fallback when the panel is too narrow for every slot.
- Replaces the former full-width `BOOST` button with a compact keycap showing the configurable shortcut. The keycap appears in the Boost-bank hover row and opens directly to its shortcut setting when clicked; pressing that keyboard key uses a Boost.
- Prevents Boosts on free, untimed, paused, already-expired, or inactive phases so a Boost cannot revive a streak after timeout resolution.
- Persists Boost configuration and, when run restoration is enabled, Boost progress and usage. Normal Anki undo restores the bank and earn meter unless No Undo mode is active.
- Adds an independent `No Pause mode` that blocks manual pauses while retaining safety pauses when Anki leaves Review or opens Settings.
- Adds `No Undo mode`, which clears Anki's undo history during a committed review run, plus compact No Pause/No Undo toggles below the Boost earn meter.
- Collapses the No Pause/No Undo controls and shortcut keycap until the Boost area is hovered or keyboard-focused. The single control row expands below `Next Boost` so the bolts stay still and remain easy to click. A Gameplay option controls whether inactive focus-mode toggles are included; active toggles are always included.
- Opens Boost Bank Capacity when any bolt, empty bolt, or gap in the bank is clicked. Clicking the earn bar or `Next Boost` text instead opens and selects Cards Required to Earn a Boost.
- Gives blocked platform Undo commands such as `Ctrl+Z` the same visible No Undo feedback as the review-screen `U` shortcut.
- Claims the configured Time Boost review shortcut after Anki and other add-ons finish building the shortcut list, preventing later shortcut registrations from silently stealing it.
- Expands Developer Preferences into a ready-to-test Time Boost preset: Time Boost mode, No Pause, No Undo, visible inactive focus toggles, 10 seconds per Boost, a three-Boost bank, one starting Boost, a Boost every 10 completed cards, and the backtick key for Boost.
- Applies single-key shortcut edits immediately during an active review and prevents the No Undo guard from taking a key assigned to Speed Streak pause, unpause, or Boost.
- Leaves the complete score/multiplier system available as the default legacy option.
- Keeps the WebGL card timer on one uninterrupted animation loop during normal countdown updates, while still resynchronizing safely for pause, resume, Time Boost, phase changes, resizing, and hiding.
- Gives the circular sidebar timer the same persistent, deadline-based WebGL animation behavior instead of cancelling and rebuilding its frame loop at every text update.
- Updates the Time Boost bank only when its data or available width changes, and skips repeated inline-pane visibility/layout work when the requested state is already applied.
- Caches sidebar WebGL canvas dimensions and viewport state, using resize notifications to update Orbit, Crystal Reactor, and timer rendering only when their canvas size actually changes.

### v1.31 (from v1.30)

- Makes both sides of the first card untimed by default each time the user enters Review, without resetting the existing streak or score.
- Adds a General Timers toggle for disabling that free first card.
- Adds an `Answer timer can end streak` toggle that remains on by default; when off, answer timeout still alerts the user but preserves the streak.

### v1.30 (from v1.28)

- Consolidates Orbit, Crystal Reactor, and Brick Streak into one bottom-left SVG visual selector.
- Adds a snapped visual-detail slider with Full/Balanced/Ultra Orbit levels, Animated/Still Crystal levels, a fixed Brick mode, and measured-performance guidance.
- Clicking the center visualization opens the same selector, and leaving the selector or sidebar collapses it.
- Keeps the selector icon-only and responsive, wraps all explanatory copy within narrow panes, and adds a generous invisible hover bridge so the selector stays open while the pointer travels to it.
- Wraps long window-preset names instead of truncating them and disables incidental text selection throughout the gameplay pane.
- Starts at streak zero with only the number, so every visible crystal component represents an earned streak card.
- Preserves the preferred **golden-angle rosette** exactly through streak 50, including its original crystal size, placement, and sheen.
- After streak 50, gives each set of 50 cards a spacious concentric growth era, turning late streaks into a layered crystal mandala instead of one packed mass.
- Keeps the newest late-streak component slightly larger and lightly haloed so each addition remains perceptible in the 400-1000 range.
- Gives every 10 cards a lock-in pulse, every 50 cards a stronger double-ring era ignition, and 100/250/500/1000 milestones the full reactor celebration.
- Adds one connected, multi-facet crystal component for every successful card, using a fixed ice/cyan/lavender sheen rather than answer-rating colors.
- Retains the original individual golden-angle placement inside every growth era instead of creating spokes, branches, or local snowflakes.
- Uses era-aware camera framing so new layers expand the formation while remaining on-screen through streak 1000.
- Removes the rotating containment rings and named tier word so the growing crystal remains the visual focus.
- Pulses the reactor on each answer and fractures the full assembly when time expires.
- Keeps the smooth full-frame behavior of v1.28 rather than the v1.29 frame-throttling experiment.
- Reuses the proven satellite renderer's WebGL canvas, context, and compatible dynamic point pipeline so selecting the star does not request a fragile second graphics context.
- Leaves the streak number visible if WebGL is unavailable instead of showing an unearned starter crystal.

### v1.28 (from v1.27)

- Rebuilds the Settings visual system from the ground up without changing its hierarchy, saved options, or actions.
- Uses custom-painted solid surfaces and filled action buttons instead of relying on nested Qt stylesheet inheritance, producing deterministic Windows and macOS rendering.
- Keeps collapsible section headings deliberately unfilled and visually distinct from every clickable action button.
- Retains the Settings dialog in memory after first use so subsequent opens are effectively immediate.

### v1.27 (from v1.26)

- Adds opt-in note type-specific timer rules under Timers > Special Timers.
- Loads note types from the current Anki collection into a searchable multi-select picker.
- Lets one rule apply the same exact question and answer timers to multiple note types.
- Prevents Enter from closing the Settings window.
- Stops saving tag timer rules on every keystroke; tag edits now apply through the adjacent `Save Tag` button or Enter in that tag field.

### v1.26 (from v1.25)

- Renames the pause protection setting to `Lock answering while paused` so its purpose is immediately clear.
- Places the toggle directly after `Pause Shortcut Mode` in the Shortcuts section, before the individual shortcut fields.
- Clarifies that the safety lock prevents both keyboard answering and clicks on Show Answer or the ease buttons.
- Keeps the safety lock disabled by default for normal users while preserving an existing user's saved choice during upgrades.
- Enables the safety lock when the hidden developer preferences preset is activated with `Ctrl+Shift+W` while Settings is focused; later manual changes remain saved across Settings closes, Anki restarts, and add-on updates.
- Uses `Ctrl+Shift+W` to toggle the hidden developer preferences while Settings is focused.
- Adds a developer-only control at the top of Settings for setting the current streak and satellite count from 0 to 5000, including precise 129/130/131 transition testing.
- Removes the automatic switch to Ultra Low Resource at 130 satellites; Speed Streak now keeps using the renderer selected by the user at every streak size.

### v1.25 (from v1.24)

- Moves the Review Later deck-page button toggle to the top-right of the Review Later Manager header.
- Colors the deck-page toggle blue when enabled and red when disabled.
- Adds `Download HTML Review` next to `Open All in Browser`, exporting the visible Review Later cards as a static HTML review file without per-card Browser or Review Later toggle buttons.
- Rewrites relative media references in the downloaded HTML to local Anki collection media `file:///` URLs so images remain available from the exported file on the same machine.

### v1.24 (from v1.23)

- Adds an optional Shortcuts setting, `Block answer keys while paused`, that blocks Anki's normal review `Space`, `Enter`, and `1`-`4` keys while the Speed Streak pause screen is active.
- Guards Anki's actual show-answer and answer-card methods while paused, and disables/captures the bottom-bar Show Answer and ease buttons so mouse clicks cannot answer through the pause screen.
- Keeps the pause key guard off by default for normal users, but turns it on automatically in the hidden developer preset toggled with `Ctrl+Shift+W` from Settings.

### v1.23 (from v1.22)

- Creates a new active development snapshot so v1.22 can remain frozen.
- Marks the historical v2.0 comparison build as an old branch and treats it as a conflicting install.
- Improves inline side-pane collapse behavior so a hidden Speed Streak pane does not leave unnecessary blank review space.
- Adds a Display Style toggle to fully disable the side panel while keeping the top card timer and haptics.
- Adds opt-in absolute Special Timers for AnKing one-by-one cards, native typed-answer cards, and multiple exact-tag rules.
- Adds compatibility-safe card flag access for newer Anki versions.
- Adds an automatic low-resource safeguard for large sphere/satellite streaks.
- Keeps the developer review preset hidden from normal settings. While the Settings dialog is focused, `Ctrl+Shift+W` toggles it and briefly shows its on/off state.
- Clarifies special-card timing with phase-specific labels, `None` for no added time, and disabled time fields unless Extra time is selected.
- Lazily builds audio event controls, haptic event controls, the haptics test lab, and each special-card timing subsection when first expanded.
- Rebuilds active reviewer shortcuts immediately after shortcut or developer-preset changes, without requiring users to leave and reopen the deck.
- Uses explicit settings-dialog palettes and control-state colors so nested headings, text fields, buttons, dropdowns, selections, and disabled controls retain readable contrast on macOS and Windows.
- Replaces additive special-card timing with absolute per-phase timers nested under Timers. Typed-answer, AnKing one-by-one, and multiple exact-tag rules can independently make the question or answer phase untimed; overlapping rules use the longest time per phase, with Untimed taking precedence.
- Uses indented phase controls for each special timer rule and simple six-digit numeric seconds fields with no stepper arrows or in-field unit suffixes.
- Adds an opt-in Time Drain flag timer rule. When enabled, flagged cards use exact special timers instead of the Time Drain warning or review-last queue behavior.
- Keeps special-rule question and answer options hidden until that rule's Enable toggle is turned on.
- Batches collapsible-section and conditional-control layout changes into a single paint pass, avoiding brief overlaps or jumps when settings panels open and close.
- Preserves the settings scrollbar's exact pixel position during content-height changes and prevents section headings from triggering Qt's automatic focus scrolling.
- Keeps `UNTIMED` fully visible above timer graphics in both the top card timer and side-panel timer.
- Uses a dedicated unclipped foreground layer for the side-panel `UNTIMED` label and disables the timer canvas while that state is active.
- Matches AnKing selective one-by-one values per cloze card, so a field such as `1,3` affects only cloze cards 1 and 3 while nonnumeric enabled values such as `y` affect all clozes on that note.
- Labels AnKing timing as “Before one-by-one starts” and “While revealing items,” with a prominent autoflip explanation directly above the controls.
- Preserves Anki's `meta.json` configuration during local Windows and macOS reinstall workflows; AnkiWeb updates retain configuration under the stable add-on ID.
- Avoids declaring the live AnkiWeb ID as a self-conflict, while local installers still remove obsolete or duplicate Speed Streak folders explicitly.

### v1.22 (from v1.21)

- Adds nested Audio and Haptics panels inside the Haptic/Audio Feedback settings section.
- Adds a saved controller type selector for `Standard / Xbox-style controller` and `Steam Controller / Steam Input`.
- Adds a Haptics Lab with one-click test buttons for a larger vibration pattern library, including timeout-focused and Steam Controller-focused experiments.
- Makes the Steam Controller profile default `Again` to `Sync Tap` and `Timeout` to a repeated `Rising Alarm`.
- Keeps existing per-event haptic assignments and defaults unchanged unless you pick a different pattern.

### v1.21 (from v1.20)

- Improves PC controller haptics for Steam Input and the Steam Controller 2026 compatibility path without adding UI.
- Detects connected XInput slots and sends rumble to each connected slot, so Steam's virtual Xbox controller does not have to occupy slot 0.
- Keeps native Windows XInput rumble as the default path for existing Xbox-style controllers.
- Adds a dormant Steamworks flat-API bridge that can use `steam_api64.dll` from the add-on folder, `steamworks/`, `steam_haptics/`, or the `SPEED_STREAK_STEAM_API64` environment variable if a future Steam Input runtime is supplied.
- Converts packaged feedback audio from OGG to MP3 for better cross-platform playback, especially on macOS.

### v1.20 (from v1.17)
- Adds an experimental WebGL satellite renderer for the sphere view.

### v1.17 (from v1.16)

- Added a new Review Later Manager toggle that controls whether Speed Streak shows a deck-page button with today's Review Later count.
- Added the optional deck-page Review Later button itself, which stays hidden at zero and opens the Review Later Manager when clicked.
- Kept the deck-page button implementation namespaced to Speed Streak so it can live beside Pocket Knife without sharing handlers or message IDs.

### v1.16 (from v1.15)

- Comparison build that restores the review-only external-window layout persistence experiment so it can be tested side-by-side against `v1.15`.

### v1.15 (from v1.14)

- Rebuilt Speed Streak as a native Anki add-on, removing the old dependency on the external browser page, AnkiConnect, and AutoHotkey.
- Added two display modes: an inline side pane and a separate external compatibility window. The external window is generally the recommended option because it renders more smoothly and plays better with add-ons like AnkiHub and AMBOSS.
- Added a new `Brick Layout` view as the built-in ultra-low-resource mode alongside the original `Sphere/Satellites` view.
- Added a full `Haptic/Audio Feedback` settings section with per-event audio and haptic customization, audio previews, audio uploads, and persistent uploaded-file ordering.
- Packaged audio now ships in trimmed form so the built-in sounds start faster.
- Added a `Shortcuts` settings section with a configurable pause shortcut, plus a new `Longest Streak` stat in the stats view.
- Reworked the sidebar controls and settings layout, including symbol-based quick toggles for layout, display mode, haptics, and sound.

## What it does

- Lets you choose between an inline side pane and a compatibility floating window at launch
- Tracks streaks and timers natively
- Offers Time Boost mode, where staying on pace earns limited Boosts that add time, with optional No Pause and No Undo focus rules
- Includes `Sphere/Satellites`, the progressive `Singularity`, `Crystal Reactor`, and the battery-friendly `Brick Layout` mode
- Uses Fusion Rings by default for the Satellite view, with the original Speed Streak satellite layout retained as the Classic Orbit choice
- Offers `# Only` as a separate visual directly below Brick Layout for a static streak-number display
- Makes Fusion growth feel continuous: existing satellites glide into their new spacing and each new satellite emits a shockwave from its arrival point
- Adds a Fusion streak-loss demolition in which spherical satellites fracture into crisp shards before completed circular rings shrink rapidly from the outside inward
- Adds optional Review Later deck-page status and Time Drain review-order controls
- Preloads selected feedback sounds and silently warms the audio output so the first review sounds do not incur the former startup delay
- Uses low-latency PCM WAV playback for the built-in countdown cues and includes a `Play Point` alignment preview in settings
- Uses persistent low-latency PCM channels for every default review event, preserves each event on its own channel so a card transition cannot clip the preceding cue, and transparently migrates saved default MP3 selections to their WAV replacements
- Cancels pending countdown scheduling on normal card/phase changes without stopping a cue that has already begun; explicit pause, disable, and timeout actions still stop the countdown channel
- Saves and reapplies external-window position presets
- Sends controller rumble on Windows through connected XInput slots, with an optional Steamworks bridge when supplied
- Adds a gated native macOS GameController/CoreHaptics helper candidate while retaining the browser gamepad fallback whenever native output is unvalidated or unavailable
- Removes the need for the external browser page, AnkiConnect, and AutoHotkey

## Folder layout

- `__init__.py`: add-on entrypoint and Anki hook wiring
- `game_state.py`: native Python game engine
- `haptics.py`: platform haptics routing for Windows, validated macOS helpers, and browser fallback ownership
- `mac_haptics_bridge.py`: safe NDJSON process bridge and native capability diagnostics
- `mac_haptics/`: standalone Swift POC, hardware test, architecture notes, and signed/notarized universal release build
- `reviewer_overlay.py`: reviewer integration and JS bridge
- `web/overlay.css`: injected overlay styles
- `web/overlay.js`: injected overlay UI, animations, and browser-side haptics fallback

## Installation

Anki loads add-ons from the `addons21` folder in your Anki profile, not from arbitrary project folders.

To install this manually:

1. Open Anki.
2. Go to `Tools -> Add-ons -> View Files`.
3. Close Anki.
4. In the folder that opens, create a new folder named `speed_streak_v2_10`.
5. Copy the contents of this project folder into that new folder.
6. Start Anki again.

If the add-on loads successfully, the review screen will show Speed Streak in the display mode you choose at launch.
Version 2.04 includes the completed 2.03 work plus configurable streak-record displays and detailed streak records.

### Faster install on Windows

You can also run:

```powershell
.\install_to_anki.ps1
```

from this folder, and it will copy the add-on into Anki's default `addons21` directory for you.
The Windows installer removes previous Speed Streak version folders and AnkiWeb `1237336370`, so 2.04 replaces them on the next Anki restart. Speed Streak keeps its mutable data in the current Anki profile's `addons-data/speed_streak` folder. The installer still preserves a legacy `user_files` folder so older installs can migrate forward safely.

### Trim packaged audio on Windows

If you later add raw source packs back into an `Audio` folder, you can generate a trimmed `Audio_trimmed` folder with:

```powershell
.\trim_audio_to_trimmed.ps1
```

The script trims only leading silence and writes the processed results into `Audio_trimmed` with the same subfolder structure. It writes MP3 files by default for cross-platform playback; pass `-OutputExtension .ogg` or another supported extension if you need a different format. This repo ships the general feedback library as trimmed MP3, while the three built-in countdown cues use PCM WAV for lower-latency timing.

### Faster install on macOS

You can also run:

```sh
./install_to_anki.sh
```

from this folder, and it will copy the add-on into the default macOS `addons21` directory for you while preserving `user_files`.
That legacy preserve step is only for migration compatibility. Live Speed Streak data is stored in the current profile's `addons-data/speed_streak` folder.

### Native macOS haptics proof of concept

This is a hardware-validation candidate, not yet a claim of release-ready Mac rumble. On a Mac with a paired controller and Xcode Command Line Tools, run these from `mac_haptics`:

```sh
sh ./build_poc.sh
sh ./test_poc.sh
```

The test reports exactly what Apple's framework detects, plays three physical patterns, and asks for confirmation. Native routing is enabled for local integration testing only after confirmation creates `POC_VALIDATED.json`; otherwise Speed Streak continues to use the embedded-browser fallback. See `mac_haptics/ARCHITECTURE.md` for the release and controller test gates.

## First run

- On first launch, pick either `Inline Side Pane` or `External Window`.
- `External Window` is recommended, especially if you use add-ons like AMBOSS or AnkiHub.
- The default Satellite style is `Fusion Rings`, which fuses each completed group of 50 into a permanent rating-color ring. `Classic Orbit` preserves the AnkiWeb layout and sizing while using the newer efficient WebGL update path. Select `# Only` below Brick Layout for a static streak-number display. Singularity still offers Efficient, Balanced, and Full levels.
- Open a deck and start reviewing.
- By default, both sides of the first card are untimed each time you enter Review.
- Show the answer normally.
- Rate the card normally with buttons or keys.
- In Settings, choose among `Sphere/Satellites`, `Singularity`, `Crystal Reactor`, `Brick Layout`, and `# Only`.
- In Settings, enable the Review Later deck-page button if you want a deck-page count for cards added to Review Later today.
- In the Time Drain panel, enable `Review Time Drains Last` if you want future Time Drain repeats to move behind the rest of the current session.
- In the Time Drain panel, enable `Auto-Pause Time Drains` if you want flagged cards to show `--`, stop the Speed Streak countdown, and remain fully answerable until the next card.
- Press your configured pause shortcut to pause or resume the timer. The default is `P`.
- In Time Boost mode, press the configured Boost shortcut (default `C`) to use one Boost and add time.
- Enable `No Pause mode` to reject deliberate pause commands; Anki navigation and Settings still use safety pauses.
- In Shortcuts, use `Lock answering while paused` to choose whether the pause screen blocks answer keys and answer-button clicks.
- If you have a compatible controller connected, rumble should fire on reveal, rating, skip, reset, and timeout. Windows uses native XInput across connected controller slots and can use an optional Steamworks bridge if supplied. A hardware-validated Mac POC uses Apple's native GameController/CoreHaptics path; other non-Windows cases use the embedded browser's gamepad haptics support when available.

## Updating after changes

The simplest reliable workflow is:

1. Close Anki completely.
2. Run `.\install_to_anki.ps1` again from this folder.
3. Start Anki again.

Anki add-ons are loaded at startup, so a full quit and reopen is the easiest way to reload changes.
Live Speed Streak data now lives in the current Anki profile's `addons-data/speed_streak` folder. The legacy `user_files` folder is still preserved during installs so older data can migrate forward safely.

## Publishing On AnkiWeb

AnkiWeb accepts add-ons as `.ankiaddon` zip archives.

This folder now includes:

- `manifest.json` for direct file installs outside AnkiWeb
- `build_ankiaddon.ps1` to create a clean upload package
- `build_ankiaddon.sh` to create a clean upload package on macOS/Linux

To build the package on Windows:

```powershell
.\build_ankiaddon.ps1
```

That creates:

  - `speed_streak_v2_10.ankiaddon`

Do not publish this candidate as release-ready native macOS haptics until the physical test matrix and Developer ID notarization gate in `mac_haptics/ARCHITECTURE.md` are complete.

To build the package on macOS:

```sh
./build_ankiaddon.sh
```

The packaging script excludes:

- `__pycache__`
- legacy `user_files`
- the local install/build helper scripts

After building:

1. Go to `https://ankiweb.net/shared/addons/`
2. Sign in
3. Use the Upload button
4. Upload the generated `.ankiaddon` file
5. Fill in the add-on title, description, and supported Anki versions

AnkiWeb expects the archive contents to have files like `__init__.py` at the root of the archive, not wrapped in an extra top-level folder.

## Notes

- This add-on is designed for Windows haptics first.
- Controller rumble depends on either native XInput support on Windows, the optional Steamworks bridge when supplied, or browser gamepad haptics support when native rumble is unavailable. It should work with Steam Input virtual Xbox slots even when the controller is not assigned to XInput user 0.
- The inline overlay can sit on either side of the review card; use the arrow below Settings to move it left or right.
- The external window can store reusable position presets for common Anki layouts, and any setup can be marked to apply automatically whenever external mode opens.
