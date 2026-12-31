# Anki Pocket Knife

Anki Pocket Knife is a multi-tool add-on that bundles together a few focused workflow helpers in one place.

## Card authoring

Opening **Add Cards** defaults to the collection's existing **saCloze++** note type,
including reopening an empty Add Cards window. You can still select another type
or use the picture-frame converter. Reopening an unfinished note keeps it intact.
If saCloze++ is missing, Pocket Knife keeps the current type and shows a notice.

The **Struct** button next to **Dx** inserts
`What structure is this?<br><br>{{c1::}}<br><br>`.
Both buttons preserve the first cloze answer and all images, select the answer
for editing, and keep the live image counter and automatic deck behavior.
**Dx** uses `Most likely diagnosis?`. The existing **Dx Diagnosis Button In Add
Cards** setting controls both buttons; both are available only on cloze notes.

In **Draw on Image**, select **Text**, then click the image and type into the
transparent box. Text uses the selected color. Drag the box header to move it,
drag its bottom-right corner to resize and wrap it, and use **Text size** to
change the font size. Click an existing label in Text mode to edit it; changing
the selected color also recolors the active label. Click elsewhere or choose
another tool to finish. Undo, Redo, Clear Drawing, and Copy & Close include text.
The box border and handles are editing controls and do not appear in the image.
Text size is remembered separately from arrow and drawing widths.

## Included tools

- **Anki Quest controller haptics** automatically uses the installed Speed Streak controller profile and saved vibration patterns for review start, reveal, ratings, and Quest's overtime timer. Keep Speed Streak installed and disabled in Anki while using this feature. Pocket Knife leaves haptics to Speed Streak when it is loaded.
- `Early Review Deck`: reuses the existing early-review behavior and builds a filtered deck from tomorrow's review cards, prioritizing the longest intervals first.
- `Create New-Card Decks` builds audio, visual, separate, or combined filtered decks of unstarted cards, newest first. Set **Card created** to **Date range** to choose inclusive calendar creation dates, or **Anytime** to include older unstarted cards. Use **Maximum** for a smaller batch or **Unlimited** to include every match.
- `Create Due-Day Decks` matches review and learning cards by scheduled due date. **Also include new (unstarted) cards created within the due-date range** adds unstarted cards whose creation dates fall inside those same dates. **Card created → Date range** narrows both groups by creation date. This mode uses Anki’s day rollover and previews the unstarted count separately. Choose **New cards only** in the dialog to switch to the creation-date workflow.
- Both builders remember the **Card created** filter and its exact **From** date. **To** defaults to today each time the builder opens. You can change it for that build.
- `Study Repair`: adds a button above the main deck list and a launcher/menu action that ranks cards reviewed in the last configurable hours by recent instability, shows why each card ranked highly, opens that exact set in the Browser, and copies clean note-field content for a separate tutor workflow without changing scheduling.
- `Publish Review Later Website`: reads currently blue Review Later cards, keeps a rolling recent window, and generates `review-later/index.html`, `chat.md`, and `data.json` in this GitHub Pages repository. The mobile page defaults to cards seen today, supports relative date ranges and seen/flagged sorting, and copies only the visible cards. Publishing runs in the background after Anki sync and can also be invoked manually. It uses ordinary local Git authentication and no AI or API service.
- `Clipboard -> New saCloze++ Cards`: adds `Make New Cards From Clipboard` to the deck-browser right-click menu and the Pocket Knife Tools menu, reads either a clipboard JSON array of objects with `html` or `content` plus optional `tags` or one cloze card per non-empty line, and imports each entry into the exact `Saved Cards` deck as a new `saCloze++` note with the card text placed directly into `Text`.
- `Browser -> Export Selected Cards`: adds a submenu at the bottom of the Browser card-row right-click menu. Export the exact selected cards as an `.apkg` package with referenced media (without scheduling history), or as a readable `.txt` file containing each card's rendered front, rendered back, metadata, tags, and every named note field.
- `Missed Today -> Copy Text`: copies the front/back text of every card you missed in the current Anki day.
- `Missed Today -> Save Text File`: writes that same export to a local text file inside `user_files`.
- `Missed Today -> Open HTML Viewer`: creates a local HTML page of cards missed today and rewrites image/media paths to local collection-media file URLs so images render outside Anki.
- `Missed Today -> Make Filtered Deck`: creates a filtered deck from today's missed cards with `resched = false`, so extra review does not affect future scheduling.
- `No-Image Today Deck`: lets you choose one or more exact deck levels, looks at the cards Anki is surfacing there today, filters to cards with no question-side image, and builds a `resched = true` filtered deck named `No image cards YYYY-MM-DD HH-MM-SS`. The same action is also available from the deck gear menu for a single deck. If the cards came from another filtered deck, Pocket Knife can move them out first and then rebuild the prior filtered deck automatically after the no-image deck is deleted.
- `Recent New Cards Deck`: builds a `resched = true` filtered deck from still-new cards created today or in the past few days, with a day-range prompt and both launcher/menu access plus a deck gear-menu entry for normal decks.
- `Saved Cards -> Send To .NEW::Audio`: on the exact `Saved Cards` deck gear menu, moves every card in that deck to `.NEW::Audio`, builds a `resched = true` filtered deck from the cards that were still new, names it `New cards from Saved Cards Deck (YYYY-MM-DD HH-MM-SS)`, and then deletes the emptied `Saved Cards` deck.
- `Deck Gear -> Send Non-New Media Cards`: on any normal deck gear menu, sends non-new cards from that deck tree to the main media deck. Cards with an image in their `Text` field are visual cards and go to `.NEW::Visual`; cards without a `Text` image are audio cards and go to `.NEW::Audio`.
- `Recent Leeches Banner`: default-on deck-browser banner that appears above the main deck list whenever leeches from the last 48 hours are available, shows the count, and opens those cards in the Browser when clicked.
- `Open Suspended Cards In Browser`: opens all currently suspended cards in the Browser and orders them from most recently suspended to least recently suspended.
- `Filtered Deck -> Send Non-New Cards Home`: shows only filtered decks in a searchable picker, sends the selected deck's current non-new cards back to their original deck while keeping their current schedule, leaves still-new cards in place, and also appears in the deck gear menu for filtered decks.
- `Disable Default F3 Shortcut`: default-on toggle that removes Anki's built-in plain `F3` shortcut, so `F3` is left unused for your own workflow.
- `Block Ctrl+Shift+P Preferences Shortcut`: default-on toggle that swallows `Ctrl+Shift+P` before Anki can open preferences, while leaving other `Ctrl+Shift` shortcuts alone.
- `Underline Trailing Spaces Fix`: default-on rich-text editor setting that keeps spaces out of underline while they are currently trailing, including after double-click selections and while you keep typing inside an underlined phrase, but lets those spaces join the underline automatically once later text makes them internal.
- `Add Cards -> Pink Picture-Frame Converter`: default-on button on the normal Add Cards screen that converts the current cloze note into `Visual_Card_Multitude`, sending cloze text to `English`, non-cloze text to `Question`, inline images to `Images`, and `Extra` to `More Info`. If you are already on `Visual_Card_Multitude`, the same button converts back to `saCloze++`, sending `Question` plus a clozed `English` block and `Images` into `Text`, and `More Info` back into `Extra`.
- `Add Cards -> Sticky Fields Default On`: default-on setting that initializes Add Cards note types with every field thumbtack turned on when they do not already have saved sticky-pin choices, then leaves later thumbtack changes as that note type's saved default.
- `Add Cards -> Dx / Struct Templates`: cloze-only buttons that use `Most likely diagnosis?` or `What structure is this?`, preserving the first cloze answer and all images and selecting the answer for editing.
- `Add Cards -> Auto Deck Toggle`: toolbar toggle that can automatically switch cloze notes between `.NEW::Audio` and `.NEW::Visual` based on whether the `Text` field contains an image, and can also auto-switch `Visual_Card_Multitude` notes to `.NEW::Visual`.
- `Add Cards -> Live Multi-Image Counter`: optional setting that adds a `1/N` label above the first image in a cloze note's `Text` field when more than one image is present, keeps it updated as images are added, strips it during cloze-to-visual conversion, and recreates it when converting back to cloze.
- `Add Cards -> Tab Cycles Clozes`: default-on setting that changes `Tab` in the cloze note `Text` field so it cycles through cloze deletions instead of jumping to the next field. `Shift+Tab` cycles backward.
- `Auto-Scroll On Answer Reveal`: optional toggle that jumps the reviewer back to the top of the card whenever you reveal the answer.
- `Floating Card Tracker`: default-on always-on-top tracker that counts review answers since a configurable start time, grouped as Again/Hard/Good/Easy with speed stats. Right-click it to reset from now, edit the start time, toggle resize handles, toggle the night-mode background, refresh, or hide it.
- `Reviewer Image Overlay Shortcuts`: default-on setting that lets `Ctrl+Shift+5` open a fullscreen contained-image overlay and move forward through the current card's images, lets `Ctrl+Shift+4` move backward while the overlay is open, lets `Ctrl+2` close the overlay without firing Anki's normal `Ctrl+2` flag action, and also shows a top-left `X Close` button for mouse or touch exit. On the question side it cycles front images only; after reveal it cycles front plus back images.
- `Reviewer Image Overlay Remember Position`: default-off setting that controls whether closing the overlay reopens on the same image or restarts from the first image next time.
- `TTS Card Audio Playback`: default-off toggle that lets you allow or suppress audio playback from TTS-enabled cards without muting normal non-TTS audio.

## Menu and shortcuts

- `Tools -> Anki Pocket Knife -> Open Pocket Knife Launcher`
- `Tools -> Anki Pocket Knife -> Build No-Image Today Deck`
- `Tools -> Anki Pocket Knife -> Build Recent New Cards Deck`
- `Tools -> Anki Pocket Knife -> Make New Cards From Clipboard`
- `Tools -> Anki Pocket Knife -> Open Study Repair`
- `Tools -> Anki Pocket Knife -> Publish Review Later Website`
- `Tools -> Anki Pocket Knife -> Open Recent Leeches In Browser`
- `Tools -> Anki Pocket Knife -> Open Suspended Cards In Browser`
- `Tools -> Anki Pocket Knife -> Send Filtered Deck Non-New Cards Home`
- `Tools -> Anki Pocket Knife -> Disable Anki's Default F3 Shortcut`
- `Tools -> Anki Pocket Knife -> Block Ctrl+Shift+P Preferences Shortcut`
- `Tools -> Anki Pocket Knife -> Keep Trailing Spaces Out Of Underline`
- `Tools -> Anki Pocket Knife -> Recent-Leech Banner On Deck List`
- `Tools -> Anki Pocket Knife -> Default Sticky Fields On In Add Cards`
- `Tools -> Anki Pocket Knife -> Auto Deck For Cloze Add Cards`
- `Tools -> Anki Pocket Knife -> Dx Diagnosis Button In Add Cards`
- `Tools -> Anki Pocket Knife -> Live Multi-Image Counter In Add Cards`
- `Tools -> Anki Pocket Knife -> Tab Cycles Clozes In Add Cards`
- `Tools -> Anki Pocket Knife -> Pink Picture-Frame Button In Add Cards`
- `Tools -> Anki Pocket Knife -> Auto-Switch Visual_Card_Multitude To .NEW::Visual`
- `Tools -> Anki Pocket Knife -> Auto-Scroll To Top On Answer Reveal`
- `Tools -> Anki Pocket Knife -> Floating Card Tracker`
- `Tools -> Anki Pocket Knife -> Show Floating Card Tracker Now`
- `Tools -> Anki Pocket Knife -> Reset Floating Card Tracker From Now`
- `Tools -> Anki Pocket Knife -> Edit Floating Card Tracker Start Time`
- `Tools -> Anki Pocket Knife -> Reviewer Image Overlay Shortcuts (Ctrl+Shift+5 / Ctrl+Shift+4 / Ctrl+2)`
- `Tools -> Anki Pocket Knife -> Remember Reviewer Image Position On Close`
- `Tools -> Anki Pocket Knife -> Play Audio From TTS-Enabled Cards`
- Deck-browser right click: `Make New Cards From Clipboard`
- Browser selected-card right click: `Pocket Knife: Export Selected Cards`
- Default launcher shortcut: `Ctrl+Shift+Q` if Anki has not already claimed it
- Default early-review shortcut inside this add-on: `Ctrl+Alt+F`

If the standalone `early_review_deck` add-on is already installed, Pocket Knife deliberately leaves `Ctrl+Alt+F` alone to avoid double-binding the same shortcut.

## Filtered deck restores and profiles

Pocket Knife pauses its restore timer when a profile closes. Each profile keeps
its pending assignments in `anki_pocket_knife_restore_batches.json` alongside
`collection.anki2`. These assignments stay local to this computer.

On profile open, Pocket Knife moves an older entry from
`user_files/no_image_restore_batches.json` only if the profile has a filtered
deck with the exact target ID. Entries without a match stay in the old file.
A deck name alone cannot identify the original profile.

## Install on Windows

From this folder, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\install_to_anki.ps1
```

That copies the add-on into Anki's default `addons21` directory as `anki_pocket_knife`.

The installer preserves `user_files`, so saved exports and generated viewer files survive reinstalls.

## Review Later publishing

The default destination is `%USERPROFILE%\Documents\GitHub\The-Library\review-later`. Pocket Knife uses the Review Later export function already loaded by Speed Streak, a small read-only first-flagged timestamp API, and Anki's review log for the last-seen time. It also includes a recently reviewed blue card when an older Speed Streak session missed its cohort write.

To edit the standing ChatGPT prompt, change `review_later_chat_prompt.txt` in the add-on source and reinstall. Runtime publishing settings are in `user_files\review_later_publish_config.json`; the add-on creates that file with these defaults:

```json
{
  "repository_path": "%USERPROFILE%\\Documents\\GitHub\\The-Library",
  "output_directory": "review-later",
  "commit_message": "Update Anki Review Later",
  "git_publish": true,
  "auto_publish_after_sync": true,
  "publish_branch": "main",
  "history_days": 45
}
```

The generated page stores your range as a relative preference: selecting “Today” still means the new current day tomorrow, “7 days” advances with the calendar, and an exact date is remembered as its offset from today. `ChatGPT` copies the standing instructions plus the visible cards; `Cards` omits the standing instructions.

After a collection sync finishes, Pocket Knife waits for media sync to become idle, snapshots Review Later on Anki's main thread, and performs file and Git work in a background task. It also checks on profile startup. Publishing fetches the latest `origin/main` (or `publish_branch`) and uses a private Git index to commit only the generated output directory on top of that remote version. Your checkout, local branch, staged edits, and unrelated local commits are preserved. Competing GitHub updates are retried without force-pushing. No-content-change runs verify the remote without creating a commit.

Git/network failures show an Anki notification and are written to `user_files\review_later_publish.log`. Automatic publishing retries after 30, 60, and 120 seconds; a later manual publish, sync, or profile startup can retry again. Uploads are marked pending before network calls so a timeout cannot silently clear that state. `review_later_publish_status.json` records the last successful check, export timestamp, and published commit. Anki sync itself is unaffected. The public GitHub Pages URL is `https://starfox1230.github.io/The-Library/review-later/`.

## Manual install

1. Open Anki.
2. Go to `Tools -> Add-ons -> View Files`.
3. Close Anki.
4. Create a folder named `anki_pocket_knife`.
5. Copy this folder's add-on files into it.
6. Start Anki again.

## Build a shareable package

Run:

```powershell
powershell -ExecutionPolicy Bypass -File .\build_ankiaddon.ps1
```

That creates `anki_pocket_knife.ankiaddon` in this folder.
