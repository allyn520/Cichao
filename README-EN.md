# WordNest · CET-4

**A single-file, offline-first vocabulary notebook for the Chinese CET-4 exam.** **It's not about memorizing more words — it's about finding them again inside real sentences.** One HTML file, no install, no account, no server — your learning records stay in your own browser.

![WordNest demo: today's context → pick a word from a passage → add it to review → fill in the blank → flip → remember → result](docs/demo.gif)

## Why WordNest is different

- **Single file, offline, no install**: no signup, no installation, no network required for core features. Send a friend `词巢.html` and they can start immediately; progress, notes, screenshots and recordings stay on your own device.
- **Read → pick → fill back (context cloze)**: attach the original sentence where you met a word to its card. Reviews turn that sentence into a cloze and only reveal the word after you flip — you can even attach a screenshot or an audio snippet from the source article or listening exercise.
- **Installed 4,112 words + spaced repetition + full customization**: 741 curated built-in CET-4 cards plus an installable 3,371-word CET-4 outline pack (total 4,112), simplified SM-2 spaced repetition with three-level self-grading, same-day retry for missed words, and themes/fonts/layout you can adjust freely.

## Features

- **Today page**: a date line, one sentence telling you what to do today, and a **homecoming track** — every word you plan to learn today is a little bird perched on a line; learn one and it lights up, the current one gently bobs. A "Today's Context" card gives you a cloze sentence from a real exam-style example; one button takes you into context review, and another opens **Reader**.
- **Bookshelf**: each deck is a book spine. The bright part shows what you have learned. Learned words turn into small birds perched on the branch above the shelf, with a nest-shaped bookend holding eggs at the far end. Tap a book to open its deck.
- **Goal plan**: choose a deadline and how many words to learn; WordNest computes your daily load, and the number of plan days follows your deadline (set 30 days, get a 30-day plan everywhere). With no goal set, it shows the reference "Word list 15-day route" that can be switched to your own plan in one tap. A three-step onboarding (days → daily count → first group) appears on first launch.
- **Flash cards**: the front shows only the word, phonetic and part of speech so you can recall first; the back shows the word, part of speech, the relevant definition, your memory note and (in context mode) the original sentence. Then rate yourself **Again / Fuzzy / Good** — "Fuzzy" shortens the next interval and queues the word for same-day retry.
  - Undo the last judgement with `Z` / `Backspace`.
  - The word is spoken automatically when a new card appears (can be turned off; prefers online human-like audio, falls back to browser TTS).
  - **Memory notes are always editable**: the button on the back adds a note (with a word-root/word-break draft when empty); once written it changes to "Edit" and a second edit overwrites directly.
- **Spaced repetition**: simplified SM-2 (ease factor included) — correct answers schedule 1 → 3 → 8 … days, "Again" resets to 1 day; reaching 21 days counts as mastered (this rule is shown everywhere in the UI). Daily new-word and review counts are capped.
- **Context cards with three hint levels**: the default L2 shows the first letter, part of speech, first Chinese character of the meaning and letter count; L1 is a blank cloze; L3 is a four-option meaning quiz. The front never shows the answer or speaks the word.
- **Review modes**: flash-card self-grading by default; switch in Settings to multiple choice (word → meaning, meaning → word), listening, or spelling to test due words.
- **Quizzes**: four question types (word → meaning, meaning → word, listening, spelling); wrong answers go into the mistake book automatically.
- **Library**: index-card grid with an A–Z index, `/` to search words, meanings or notes, filters by status/deck, sorting, and "study the filtered results" (up to 60 at a time).
- **Drop-in document import**: PDF / DOCX / TXT / MD / CSV. For PDFs, "word-list mode" takes the first column of each table row by default; switch to "full text" for ordinary articles. Words already in the library are skipped; new words go to "My Imports" with optional online lookup for phonetics, meanings and examples.
- **Same-day retry**: words rated "Again" or answered wrong are queued. The home page shows "N words missed today · practice again", and the result page offers "Retry these N" with a rotating "why this works" memory-strategy card (12 strategies). Answering correctly removes the word from today's missed list.
- **Homecoming feedback**: the result page tells you "**N words came home today**" with a small illustration of birds flying back to a nest, plus clear next actions.
- **Study plan**: with a custom goal, a day-by-day schedule (load, started/missed, learn/catch-up); without one, the 15-day reference route from the word list.
- **Interleaving** (optional, in Settings): mixes about 20% of today's due old words into a new-word group so new and old words alternate; only affects daily new words, not plan batches.
- **Stats**: 14-day bars, 13-week study footprint, mastery distribution, "Good / Fuzzy / Again" counted separately (Fuzzy is not counted as correct), total answers/time, and most-missed words.
- **Context card**: save a real sentence where you met a word, with its source (which past paper or article). Review first shows the sentence with that word blanked out; flipping reveals the word, meaning and full sentence.
- **Reader**: paste any English passage (stays on your device). The text is split into tappable words; tap a word to see the sentence it came from and add it to review in one tap. Words already in the library attach the sentence directly; new words get an online lookup (phonetics, part of speech, Chinese meaning, examples) and are added to "My Imports". Looked-up words are cached locally for 30 days. You can turn "online lookup in Reader" off for fully offline use, then start a context review containing just those words.
- **Screenshot / audio snippets**: attach an image or recording (up to 8 MB) to a context card; it replays when you flip the card. Snippets live in the browser's IndexedDB (not localStorage) and are not included in JSON backups.
- **Data safety**: stored under `wordnest.v1` (old `ciyue.*` progress migrates automatically) with a mirrored backup; corrupted data is preserved and restored from backup; when storage is full, lookup caches are cleared first. Export / restore JSON backup in Settings.
- **CET-4 outline pack**: one tap in Settings or the banner on Library installs a 3,371-word deck ("四级大纲词") with phonetics, part of speech, Chinese meaning and word forms. The pack is embedded in the HTML, so installation works offline; removing it keeps your progress and it can be re-installed anytime. Built-in 741 cards + 3,371 outline words = 4,112 entries in total.

### Built-in content (v2.1)

- **741 built-in cards**: 516 CET-4 core words + 127 writing-theme expressions + 98 high-frequency phrases.
- **Each entry**: phonetic, part of speech, Chinese definition, an English gloss when ECDICT provides one, word forms when available, **one original bilingual example sentence written for this project**, and optional collocations/usage notes (also written for this project).
- **Installable CET-4 outline pack**: 3,371 words from the open-source ECDICT dictionary (MIT), deduplicated against the 741 built-in cards. Phonetics, part of speech, Chinese meanings and word forms; no example sentences.
- The word list is organized from a personal study handout ("CET-4 high-frequency 600 · 15-day sprint list"). Phonetics, part of speech, definitions, word forms and English glosses come from ECDICT (MIT); examples and collocations are original to this project. See [DATA-NOTICE.md](DATA-NOTICE.md) for details.

## Screenshots

| Home · homecoming track & bookshelf | Flash card back |
| --- | --- |
| ![Home](docs/home.png) | ![Flash card back](docs/flash-back.png) |

| Context card front (cloze hint) | Context card back (full sentence) |
| --- | --- |
| ![Context front](docs/context-front.png) | ![Context back](docs/context-back.png) |

| Reader | Word detail |
| --- | --- |
| ![Reader](docs/reader.png) | ![Word detail](docs/lookup.png) |

## How to open

- Double-click `词巢.html` in Chrome / Edge / Firefox.
- On a phone, open it in Safari / Chrome, or add it to the home screen as an app.
- No installation, server or database required.
- Progress is saved in browser localStorage; switching browsers or clearing site data loses it, so export a JSON backup from Settings before switching.

### Keyboard shortcuts (study & quiz)

| Key | Flash card | Quiz |
| --- | --- | --- |
| `Space` / `Enter` | Flip | — |
| `←` or `1` | Again | Option A |
| `↓` or `3` | Fuzzy | Option C |
| `→` or `2` | Good | Option B |
| `3` `4` | — | Option C / D |
| `Enter` (after answering) | Next card | Next question |
| `S` | Speak | Speak |
| `Esc` | Close modal / end group | Same |

### Tips that make memorization faster (built into the app)

1. **Retrieve before you reveal** (testing effect): pause 3–5 seconds on the front of a flash card and try to recall; then flip.
2. **Spaced repetition**: the app schedules with simplified SM-2; review when due instead of grinding the same word repeatedly on the same day.
3. **Be honest in self-grading**: press "Fuzzy" when you are not sure — it shortens the interval and brings the word back today; pressing "Good" too early pushes the next review too far away.
4. **Interleave**: turn on interleaving in Settings to blend due old words into new-word groups.
5. **Elaborate**: write a memory note (word roots, sound-alike, a mental image, your own sentence) — and edit it whenever a better hook appears.
6. **Dual coding**: look, listen, say it aloud. Tap the speaker for human audio and repeat after it.
7. **Use output formats**: switch review mode to spelling or multiple choice to expose gaps that recognition hides.
8. **Three touches a day**: first learn → same-day retry (home page entry) → next-day due review.
9. **Keep groups small**: 20 words per group, 2–3 groups a day beats 60 words in one sitting.
10. **Weekly self-test**: take 20–30 quiz questions; missed ones go to the mistake book.
11. **Context memory**: attach the original sentence from a past passage; review it as a cloze first.
12. **Snippet review**: attach a screenshot of the paragraph or a recording of the listening sentence; replay it on the card back.

### Themes & display

Change skin and accent color from the palette button at the top right, or the first card in Settings (applies instantly and is saved with backups):

| Option | Values |
| --- | --- |
| Skin | Auto (follow system) / Paper / Night / Sepia |
| Accent | Vermilion · Indigo · Pine · Amber · Plum · Ink |
| Word font | Serif / Sans / Mono |
| Word size | S / M / L / XL |
| Flip motion | 3D flip / Fade / None |
| Corners | Rounded / Square |
| Home layout | Track (date + track + shelf) / Classic (hero + progress ring) |

Everything uses system fonts — no web fonts, no external images.

### Mobile notes

- Touch copy and hit areas: hints switch to "20 per group · tap card to flip · tap button below to grade"; primary buttons, grade keys, speak and undo buttons are at least 40–44px tall.
- The layout adapts to iPhone SE / 14, common Android sizes and iPad, respects safe areas, keeps input font size ≥16px and keeps bottom navigation from covering content.
- **Audio source** (Settings): `Auto` = system voice for automatic reading (offline, immediate) and online human-like audio when tapping the speaker; `Local` = system voice only; `Online` = online audio first, falling back to system voice.
- **Snippets**: images/audio are stored in IndexedDB (`ciyue-media`), 8 MB per file, no video yet. They stay on this device and are not part of JSON backups.

### Privacy

- Progress, memory notes and original sentences: localStorage (`wordnest.v1`, old `ciyue.cet4.v2` auto-migrates).
- Screenshots / recordings: IndexedDB (`ciyue-media`), never uploaded.
- Network requests only for: online pronunciation audio, Reader word lookup, import lookup, and the CDN for PDF/Word parsers (jsDelivr, pinned versions with SRI).
- No account, no analytics, no server.

### Repository layout & rebuild

```
词巢.html            the final single-file app
_build/
  tpl_head.html      CSS + page shell template
  tpl_views.html     page markup template
  tpl_tail.html      application logic template
  data.json          741 built-in cards (ECDICT + original examples)
  cet4_pack.json     3,371-word CET-4 outline pack (ECDICT · MIT)
  build_builtin_ecdict.py   rebuild data.json from ECDICT + own_ex_*.json
  build_cet4_pack.py        rebuild cet4_pack.json from ECDICT
  build_html.py             assemble 词巢.html from templates + data
  own_ex_01..08.json        741 original bilingual example sentences
  entries.json              parsed word-list source
docs/                6 screenshots + demo.gif
```

```bash
python _build/build_builtin_ecdict.py   # needs ecdict.csv (66 MB, not in repo)
python _build/build_cet4_pack.py       # needs ecdict.csv
python _build/build_html.py            # outputs 词巢.html
```

`ecdict.csv` is not committed; download it from the [ECDICT repository](https://github.com/skywind3000/ECDICT) and place it at `_build/ecdict.csv` (or pass its path as an argument). The build scripts use only the Python standard library. Existing `data.json` / `cet4_pack.json` are committed build outputs, so normal template tweaks only require `build_html.py`.

## Data source

| Part | Source | License |
| --- | --- | --- |
| Code, UI, review algorithm | This repository's author | MIT (see `LICENSE`) |
| Word list selection & deck grouping | Personal study handout, organized by the author | Original arrangement |
| Phonetics, part of speech, definitions, word forms, English glosses | [ECDICT](https://github.com/skywind3000/ECDICT) (`skywind3000/ECDICT`) | MIT |
| Bilingual example sentences (741, one English + one Chinese each) | Written for this project (`_build/own_ex_01.json` … `own_ex_08.json`) | MIT |
| Collocations / usage notes | Written for this project | MIT |
| CET-4 outline pack (3,371 words) | Filtered and cleaned from ECDICT | MIT |

No third-party scraped dictionary cache or restricted dictionary content is included. See [DATA-NOTICE.md](DATA-NOTICE.md) for the full field and build description. ECDICT's MIT copyright and license notice is retained.

## License

- **Code**: MIT, see [LICENSE](LICENSE).
- **Built-in 741 entries & CET-4 outline pack**: word list is original arrangement; ECDICT-derived fields are distributed under ECDICT's MIT License; example sentences and collocations are original to this project and distributed under MIT.
- When redistributing, keep the "ECDICT · MIT" attribution and this repository's `LICENSE`.

## Related open-source projects (inspiration, no code copied)

- [qwerty-learner](https://github.com/RealKai42/qwerty-learner) — deck status visualization, study feedback, keyboard flow.
- [DictionaryByGPT4](https://github.com/Ceelog/DictionaryByGPT4) — memory aids beyond plain definitions.
- [MuJing](https://github.com/tangshimin/MuJing) — learning with real context sentences.
- [context-vocabulary-notebook](https://github.com/yaqxuan/context-vocabulary-notebook) — sentence, meaning and local screenshot/audio on one card. Our "context card + snippets" was inspired by it (no FSRS or ZIP backup ported).
- [rmbw2](https://github.com/xushengfeng/rmbw2) — mark words while reading and send them with their sentences into the review queue. Our Reader flow was inspired by it.

> Version 2.1 · 741 built-in cards (516 words + 127 expressions + 98 phrases · ECDICT · MIT + original examples) + installable 3,371-word CET-4 outline pack (ECDICT · MIT)