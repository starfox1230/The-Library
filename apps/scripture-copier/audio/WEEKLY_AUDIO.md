# Come Follow Me weekly audio

Run this alongside the Friday quiz workflow from current origin/main. Week numbers use chronological positions in cfm-schedule-2027.json. The first week starts December 28, 2026. Process every week intersecting the quiz horizon, including a missing current week even when its quizzes already exist. Build seven days at a time. Skip published weeks that validate unless the user requested a change or a specific defect is confirmed. Retain one calendar month of audio plus all upcoming dates. Keep every written lesson, quiz, transcript and pronunciation entry.

## Every Friday, including cleanup-only runs

After rendering any new weeks, run these commands from apps/scripture-copier. Run them even when no new scripts or quizzes are due. Use the computer's local date for retention, never the last date prepared in advance.

    python audio/prune.py
    python audio/prune.py --apply
    python audio/check.py

The preview and cleanup use the same date in the previous calendar month, clamped to the month's last day. Keep that date and all later ones. The script removes older daily MP3s, refreshes partial weeks and the catalog, and deletes empty track manifests. It also removes identical generated local MP3 copies in the matching Read to Me course/week folder and old temporary Kokoro clips in the dedicated CFM cache. Leave personal edits, text, and unrelated files alone. Do not regenerate expired dates. Never rewrite Git history.

Include tracked deletions and catalog changes in the scoped commit even when cleanup is the only change. Verify the published catalog and the expired date label, then check playback on a retained date. Report removed dates. If no recordings remain, verify the expired state and skip playback.

## Prepare one week

Use PowerShell in apps/scripture-copier. Set $week to the chronological week number. The context command prints the local manual and the complete week in seven dated sections. It shares the quiz validator's daily assignments, including holiday exceptions. Each section is the day's reading and together they form the week's context. The original copy action supplies the same material.

    $env:PYTHONIOENCODING = "utf-8"
    $env:PYTHONDONTWRITEBYTECODE = "1"
    $py = "$HOME/Documents/Read to Me/.venv/Scripts/python.exe"
    & $py audio/render.py $week --mode context --phonemes

Use one fresh gpt-6.3-astra sub-agent at low reasoning effort per missing week for the seven drafts and pronunciation suggestions. If unavailable, use gpt-6.2-sol at low effort. If neither is available, finish the drafts in the parent. Report the actual model and effort used for audio, including any fallback, separately from the main task model.

Give the agent the absolute worktree path, the writing instructions below and the command above. Ask it to read the weekly context once. The output includes local Kokoro defaults for new candidates from both translations. Ignore ordinary words and preserve saved entries. Request exact spellings and Kokoro-compatible English IPA only for clear errors. Flag uncertain names for review. Have the agent write only audio/2027/week-NN.json and return just the pronunciation suggestions, uncertainties and any source issues. No quiz editing, scheduling, rendering, Git operations or further delegation.

## Writing instructions

Use the week-01.json schema. Write a single UTF-8 JSON object with seven dates in order. Each date needs reference (the exact printed reference including en dashes), intro and family. Both scripts are original spoken prose. Use natural pauses, no Markdown headings, numbered lists, stage directions, citations or verse labels. The renderer handles the reference announcement and the full scripture. Never generate or paraphrase the passage to feed the reading track.

## Daily recap

The renderer starts each reading with the assigned date and the week's references from the schedule. For example, “Today is Monday, December 28th, 2026. This week covers Matthew chapter 1 and Luke chapter 1.” It adds the day's exact references just before the scripture. Write only the intervening recap in intro.

* On the first day of every week, set intro to the empty string "". Go straight from the date and weekly assignment to the day's references.
* For the other six days, use only passages already read this week, through yesterday's final verse. Briefly identify the people, their relationships, and the events needed to remember where we are. If yesterday ended mid-story, mid-speech, or mid-sentence, name the speaker or people involved and end at that exact point. Keep it conversational and concise, usually 35–75 words. Use fewer when little has happened.
* Leave out previews, questions for the listener, “look for” or “listen for” prompts, applications, commentary, greetings and extra transitions. Do not repeat the date or references in intro. Check each sentence against the earlier days. Remove anything first revealed in today's or a later reading.

## Family lesson

Create a standalone, roughly one-minute lesson of 130–210 words for children who know nothing about the passage. Introduce the characters, retell enough of the day's own event for a child to picture it, and teach one idea anchored in the manual, especially Ideas for Teaching Children. When the manual is sparse, draw one fair, concrete lesson from the day's verses. Vary the openings, questions, activities and endings across all seven days. Try a tiny mystery, a role to act, a sound to imagine, a choice between two realistic responses, a memory or a question with time to think. Choose just what fits. Avoid a repeated activity template or forced object lessons. Give the parent a useful example and the child a real choice. Handle illness, infertility, grief and other sensitive material gently. Never promise a specific outcome for praying. Do not reread the chapter or append a separate adult recap.

## Review and publication

The parent agent must independently check all seven dates against the exact daily sections and relevant manual guidance. Confirm that Monday has no recap and every later recap stops before the day’s first verse. Correct mistakes before rendering. Review names in both translations and the scripts against audio/pronunciations.json. Compare the engine's default tokenizer output with the intended pronunciation. Before accepting corrections, test them with render.speech_input on an actual sentence containing each name. Confirm that the local tokenizer accepts the symbols and the intended replacement appears in the output. Listen to the corrected names in context. Omit or fix unsupported suggestions before rendering the week. Keep useful old entries. Leave unsure names natural and flag them for listening. Do not change the user's global Read to Me dictionary or the canonical scripture text.

    & $py audio/render.py $week
    & $py audio/check.py --decode

The renderer uses the local Read to Me voice and base rate (normally Heart at 1×), reuses cached clips and needs ffmpeg on PATH. It builds KJV and NRSVue from the app's exact verse text without verse numbers. The optional intro ends with the day's reference. Family is a separate lesson. The playback offset skips the entire intro. Check the opening, the transition and difficult names by listening. Confirm all seven dates, 21 decoded files, no verse numbers, and the two translations. Generated MP3s and the catalog are public app content. Keep caches and personal files out of git.

Serve the app with an HTTP range server for browser testing. Set CFM_BASE to the app directory URL with a trailing slash and NODE_PATH to Playwright, then run node audio/test_player.cjs. Run the quiz checks too. Include the new week's source, tracks manifest, catalog, MP3s and any reviewed dictionary additions in the same scoped main push as the quizzes. Wait for Pages. Check the live catalog, all new audio links, and play samples of all three modes for a newly published date. The Pages builder automatically moves retained tracks over the Pages budget to revision-pinned GitHub URLs to stay within the site budget. Report missing audio or a failed publication explicitly.
