---
name: comedy-reel-studio
description: Create original hand-drawn-look 2D comedy reels (vertical, 15-23 seconds, almost no words) entirely with code - story idea, storyboard images, animation, synchronized sound mix, quality checks and final MP4. Use whenever someone wants a funny cartoon reel, a new comedy idea, a storyboard, or a video "like this one" in a minimalist cream-paper cartoon style with a proud master, a tiny mistake and a big visual payoff. Also use when the user types PLAN, NEXT, GENERATE, REVISE or REVIEW for a reel, asks to match a reference cartoon, or wants a reel made without paid AI video tools.
---

# Comedy reel studio

Make one short cartoon joke that works with the sound off, looks hand-drawn, and sounds good. Everything is drawn in Python, so no paid video tool is needed.

If the project has its own rules (`CLAUDE.md`, a series bible, a history file), read them first. They win over this skill.

## Two stages, one gate
| Stage | You deliver | Rendering? |
|---|---|---|
| **Plan** (idea, "new video", PLAN, NEXT) | Story in simple words, 9 storyboard pictures, timing and sound plan | Still pictures only |
| **Generate** (the user types GENERATE or clearly approves this storyboard) | Finished MP4 with sound, checks, credits | Yes |

Stop between the stages. Changing a picture takes seconds; changing a finished film does not, and the user should pick the joke. If a request could mean either, make the storyboard and say what to type next.

## Stage 1: plan
1. **Study a reference only for its engine.** Sample frames, find the cuts, note what is still and what moves. Take timing, structure and drawing rules. Never trace, reuse frames or audio, or copy its whole gag; copied jokes are both unfair and easy to spot. List the reference's signature shots (its special background, lettering, burst) and design a different world for your own big moment.
2. **Find the story.** Read `references/story.md`. Draft several premises and keep one. Setting, prop and twist must differ from earlier reels.
3. **Draw 9 panels** with `scripts/reelkit.py`. Start from `scripts/example_boards.py`. Read `references/style.md` first.
4. **Look at the panels** at full size and at phone size. Fix what you see, then look again.
5. **Build the page:** `python scripts/page.py PANEL_DIR captions.txt page.png`.
6. **Show it** with a short plain-language story. Name what is untested (motion, sound). End with the exact word to type to continue.

## Stage 2: generate
1. **Animate** (`references/animation.md`): `draw(frame)` depends only on the frame number, so any frame can be redrawn alone and in parallel.
2. **Preview small** (`K=2`), view a contact sheet of the whole film, fix, then render at `K=6`.
3. **Mix** with `scripts/audiokit.py` (`references/sound.md`): every sound has a visible cause and a frame number.
4. **Encode:**
   `ffmpeg -framerate 24 -i f/%04d.png -i mix.wav -vf "scale=out_color_matrix=bt709:out_range=tv" -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart reel.mp4`
5. **Check:** `python scripts/check.py reel.mp4 FRAMES --silent 150-168 --hit 24 80`. Fix every FAIL.
6. **Deliver** the MP4 plus a short note: length, what changed, what was measured, what you could not judge.

## Rules that protect the user
- **Never overwrite an older version.** Use a new version folder, because the user may prefer the old one.
- **Sounds:** use only files whose own page states a licence that allows commercial use, or sounds made in code. Keep a list with title, author, page, licence and date.
- **Public repositories:** keep reference videos, their frames and raw downloaded sounds out of git.
- **No paid tools or publishing** unless the user asks.
- **Be honest.** You cannot hear the mix, so say levels and timing were measured and ask for a listen on headphones and a phone. Never invent view counts.
- **No cruelty.** Avoid injury, mocking disability, poverty or looks, and designs that echo racist caricature (for example a dark face with huge white eyes, waistcoat and bow tie).

## Files
| File | Use |
|---|---|
| `references/story.md` | Joke engine, beats, premise test, used ideas |
| `references/style.md` | Look, palette, camera, drawing toolkit guide, common drawing mistakes |
| `references/animation.md` | Timing, holds, frame script pattern, speed |
| `references/sound.md` | Mix recipe, silence, voices, licences |
| `scripts/reelkit.py` | Pen, camera, boy, girl, goose, grey people, ink brush, blade line, cut-in-two, smoke, stripes, blast |
| `scripts/example_boards.py` | Complete 9-panel example, "The Last Card: One Cut" |
| `scripts/audiokit.py` | Frame-accurate mixing, limiter, loudness |
| `scripts/page.py`, `scripts/check.py` | Storyboard page; finished-file checks |

Needs Python with `pycairo numpy pillow`, and `ffmpeg` for sound and video.
