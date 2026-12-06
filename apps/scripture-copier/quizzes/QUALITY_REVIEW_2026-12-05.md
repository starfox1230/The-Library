# Come Follow Me quality review — December 5, 2026

Reviewed all 270 questions in 27 level banks for December 5–13. Added December
7–13: 210 questions, ten per level per day. Corrected three existing items and
preserved the other 57 December 5–6 questions. No earlier questions changed;
there were no prepared dates after December 6 on fetched main (08f7c45).
Coverage reaches Sunday after the next configured Friday run, December 11.

## Sources and exact assignments

Read both complete local manuals, weeks 49 and 50, and every assigned KJV
verse before authoring. Used the app's chapter concatenation and quotient /
remainder allocation; no chapter-per-day assumption.

| Date | Exact assigned slice | Questions reviewed |
| --- | --- | --- |
| December 5 | Habakkuk 2:19–3:19; Zephaniah 1:1–16 | 30 existing |
| December 6 | Zephaniah 1:17–3:20 | 30 existing |
| December 7 | Haggai 1:1–2:17 | 30 new |
| December 8 | Haggai 2:18–23; Zechariah 1:1–2:5 | 30 new |
| December 9 | Zechariah 2:6–4:14 | 30 new |
| December 10 | Zechariah 7:1–8:18 | 30 new |
| December 11 | Zechariah 8:19–10:10 | 30 new |
| December 12 | Zechariah 10:11–12:13 | 30 new |
| December 13 | Zechariah 12:14–14:21 | 30 new |

## Semantic and adversarial review

Each item was checked against its source for the key, explanation, relevance,
and why each distractor fails. Each stem was read with all four choices for
grammar, category, plausibility, and one best answer. A second pass attempted
to answer without passage knowledge using length, tone, repeated words,
absurdity, sophistication, or positions. All ten items in each level were
compared for repetition and cross-item disclosure. Content-bound hashes and
the six required checks were attached after review and renewed after final
refinements; mechanical tests alone were not treated as semantic approval.

### Existing-bank corrections

- December 5 high-school 9: replaced unrelated predictions about dynasties,
  tribal gathering, and messengers with competing beliefs about God's action.
  All four options now answer the question about complacency, with comparable
  lengths. Only divine inaction matches Zephaniah 1:12.
- December 5 expert 4: replaced mismatched chariot labels and unrelated
  commercial/priestly outcomes with parallel interpretations of the chariots
  of salvation. The text explicitly identifies rescue of God's people.
- December 6 kid 10: replaced wealth, military, and merchant alternatives
  with other plausible groups receiving divine care. The source specifically
  promises rescue for the lame and gathering for those driven out.

### New-bank review findings

- Removed shortest-key clusters by writing naturally shorter distractors or
  more precise keys, rather than adding filler. Every reviewed bank has at
  most three uniquely shortest keys and two uniquely longest keys. Stored
  positions are irregular with exact 3/3/2/2 counts in every bank.
- Removed repeated name choices within the December 9 kid bank; no normalized
  option text repeats within any level's ten items. Distractors were written
  separately for each stem; there is no shared answer pool.
- Replaced morality-only and category clues in the inward-intention,
  restored-community ethics, divine mercy, Judah-first rescue, and closing
  holiness items. Competing options now name comparable intentions, actions,
  reasons, recipients, or textual details.
- Replaced an everyday-knowledge question about a vine's product with the
  ground/heavens pairing explicitly named in Zechariah 8:12.
- Full-set review tightened alternatives for examining priorities, the
  populous unwalled city, the measuring scene, and the instruction following
  fasts becoming feasts. Renewed signatures and exports afterward.
- Haggai's December 7 slice stops before the foundation-day blessing. The
  priests distinguish indirect contact with holy flesh from contact with a
  corpse-unclean person; the explanation preserves that asymmetry.
- God's Spirit enables Zerubbabel's work without erasing his promised role
  in finishing it. The two anointed ones are not given speculative names.
- Kept the ethical challenge to fasting's purpose, the ancestors' refusal
  and unanswered cries, and the difference between divine resolve to punish
  and the present promise of good.
- Preserved the lowly King's donkey, removal of weapons, worldwide peace,
  covenant blood, prisoners of hope, Judah/Ephraim bow image, and remembering
  God in far countries. The manual supplies context without expanding daily
  question sources into unassigned New Testament passages.
- Kept the exploitative sellers' religious language, distinct meanings of
  Beauty and Bands, thirty silver pieces cast to the potter in God's house,
  and Judah-first rescue limiting internal boasting.
- December 13 retains severe losses before Jerusalem's rescue, the surviving
  third's refining and reciprocal belonging, the Mount of Olives' division,
  year-round waters, surviving attackers worshipping, Egypt's plague sanction,
  and holiness on everyday bells and pots. It does not flatten judgment into
  uninterrupted prosperity or make every statement in the vision a command
  for readers to carry out.

## Checks and publication contract

Canonical exporter: all 234 exports across 78 dates checked. Added 21 new
level exports and refreshed three existing exports in nine changed daily
JSON files. Other dates and exports remain unchanged.

Passed from the quizzes folder after final content review:

```text
python export_quizduel.py --write
python test_quality.py       # nine regression tests
python export_quizduel.py    # zero stale exports
python validate.py           # 78 dates, 2,340 questions, 234 exports
```

Publication also requires the browser suite at 390px and 1280px, a scoped
commit and push to main, successful Pages deployment, comparison of all nine
live JSON banks (bare and app-cache URLs) against the commit, and exact
per-level clipboard contents plus real QuizDuel navigation. The run memory
and final report record observed completion of those gates.

Actual scheduled-task configuration read from automation.toml:
`gpt-6.1-sol`, `high` reasoning effort, Friday at 21:00.
