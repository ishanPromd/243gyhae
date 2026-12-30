# Project instructions

This repository holds a React/Vite web app (`src/`, `supabase/`) and, separately, an original 2D comedy reel series (`series/`, `episodes/`). The rules below apply to the reel series.

## Language
Use English exclusively for all replies, project instructions, production files, code comments, dialogue, captions and reports.

## Start of every reel session
1. Read `Claude-Reels-Director-English.md` (the full brief), then `series/bible.md` and `series/history.csv`.
2. Read the other `series/` files that the task touches; `bible.md` is the index.

## Commands
| Command | Allowed |
|---|---|
| `PLAN E### ...`, `NEXT E### ...` | Story, storyboard, sound and asset research. No rendering, no paid generation. |
| `GENERATE E###` | Build, mix, render, inspect and fix that episode, with local code and approved free assets. |
| `REVISE E### <notes>` | Update affected parts in a new version folder. Render only if asked. |
| `REVIEW E### <metrics>` | Compare real metrics and propose one variable to test. |

Never render or generate an episode without an explicit GENERATE. Never publish, buy or use paid APIs.

## Requirements for every episode
15-23 s; strong picture hook in the first second; unexpected punchline; hand-drawn-style original characters; detailed but minimal places; believable physics; escalation; real silence before key jokes; sound synchronized to contact; internet-sourced sounds cleared for commercial use; no unnecessary dialogue; no global yellow or orange grade; its own palette; clear to any culture; rewards a replay. Animation quality comes before production speed.

## Hard rules
- Preserve every version: `episodes/E###/v#/`. Never overwrite a published master.
- Never invent analytics. Leave unknown fields blank.
- The reference set is only reels 01, 04 and 05 (see `series/REFERENCE_ANALYSIS.md`). Ignore the guide's notes on the other seven, and where the guide and the analysis disagree about these three, follow the analysis.
- References are study material: do not trace, reuse frames, extract audio or copy a complete gag.
- This repository is public. Never commit reference videos (`references/`) or raw licensed stock.
- Say plainly what was measured, what was seen, and what is an estimate.
