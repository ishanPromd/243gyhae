# "The Stare" - production plan

This is one single reel, not part of an episode series; the folder name is only a file number.

**Status:** story approved by the owner on 2026-12-30. Colors changed at the owner's request; storyboard waiting for review. No animation, no audio and no video made. Rendering starts only on the explicit command `GENERATE`.

23.0 s, 552 frames, 24 fps, 1080x1920. No dialogue, no music. The only on-screen text is HONK.

**Joke in one sentence:** he sacrifices his sandwich to a goose that only wanted the bus, and blames it while the real thief chews behind him.

## Files
| Need | File |
|---|---|
| Storyboard pages | `storyboard_page_1.png` to `storyboard_page_6.png`; 28 full-size panels in `storyboard/` |
| Shot list | `storyboard.csv` |
| Character movement | `movement_timeline.csv` |
| Facial expressions | `expression_timeline.csv` |
| Camera | `camera_plan.csv` |
| Bus, paper color, scenery, props | `environment_timeline.csv` |
| Visual effects | `vfx_timeline.csv` |
| Sound list and cues | `sound_assets.csv`, `cue_sheet.csv` (83 cues) |
| Tension and comedy | `intensity.csv`, `overview.png` |
| Generator and checks | `src/` (`panels.py`, `plan.py`, `pages.py`) |

End frames are inclusive. Positions are in 360x640 units; multiply by 3.

## Look
| Part | Color |
|---|---|
| Background | cream `#EFEFD8`, chosen by the owner |
| Lead | skin the same cream as the background; orange hoodie, navy shorts |
| Hat man | cream skin, dark moustache; slate blue coat `#7089A8`, dark blue hat `#3F5270`, red umbrella `#C24B45`, dark trousers `#3A3F4B`. Six options in `../v6/clothes_options.png` |
| Other people | three waiting people and the bus passengers, flat `#646464`: big egg head, narrow neck, bell body, no face, arms or feet |

Paper and the grey match reference video 01. The figures are new drawings; none was traced.

The owner rejected the grey hat man of v3 and v4. Measured reason: in the reference about half of the grey man is grey (bare arms, legs, neck; 51-52% grey against white clothes, in two frames) with dark shadows under cap and chin; ours was only 20% grey because the coat covers him.

**Rule:** the two people in the story have cream skin and colored clothes; strangers in the distance are flat grey. The hat man's blue is calmer than the lead's orange, so the eye goes to the lead first.

## Ending (owner's request: keep the energy of reference 01, but not its pattern, and fit the story)
v7 followed the reference order: pink bands, crowd laughing with HAHAHA, a wait, an attack. The owner asked not to use that exact pattern, so all of it is gone. What stays is the technique: hard cuts, no in-between drawings, a flat color burst, own drawn letters, an oversize frame before an impact, and silence before the hit.

1. **f480 HONK.** He wants to shout at the hat man and a goose honk comes out. Rays in his own navy and the bus teal.
2. **f496 silence.** High view, everybody small and frozen. One feather falls.
3. **f510 neck.** His neck shoots out exactly as the goose's did in S03-S05.
4. **f518 the opening picture again.** His face is at the sandwich and he stares. He has become the goose.
5. **f537 the goose looks.** Its pupil moves for the only time in the reel.

The ending answers the first frame (a face at a sandwich), so the loop makes sense.

## Camera angles
28 panels. The old version kept one locked frame for S02-S06; now each trick has the angle that explains it.

| Shot | Angle | Why |
|---|---|---|
| 02 | wide | the only full view of the place |
| 03 | medium, low | a duel |
| 03b | straight down | the circles and the neck become one spiral |
| 04 | from the ground, looking up | the neck looks endless |
| 05 | tilted 9 degrees | something is wrong |
| 06 | past the hat man's coat and shoes | the crumb lands at his feet: a clue in plain sight |
| 07d | macro | closest point of the stare |
| 08 | high | he looks small and alone |
| 11b | his own view | we find the empty hand with him, and see shoes behind it |
| 12 | from inside the bus | the goose's side of the story |
| 13a, 13b | low, then tilted | the hat man towers over him |
| 14-17 | low wide-angle, high, tilted, then flat | loud, silent, loud, still |

Screen direction: the hat man is always left of the lead. Only S12 looks from the other side, through the window, so left and right swap there on purpose. S11b faces the hat man, from the lead's eyes.

**Meme sounds:** the famous clips (the original "vine boom", "bruh" and similar) have unclear owners, so they are not used. The plan uses free sounds with the same feeling. The laugh track is removed again.

## The hidden story
- The goose never looks at the sandwich. Until f537 its pupil always points past him, at the road. Every time he moves the sandwich his body blocks a new part of the view, so its head moves too.
- The hat man is in plain sight on the far left from f48. He changes place only under a cut, 3 to 16 px at a time on screen-space ground (x 44, 47, 52, 60, 70, 84, 100), then takes one 26 px step at f386-395 while we watch the bus door.
- The crumb lands at his feet (f198). His hat tips toward it for 7 frames.
- The theft is shown, but only as a pale reflection in the bus window (f396-408). His reach at f402 is 168 px against a sandwich edge at 167 px, so the grab is physically possible.
- Chewing is heard at f444, before he is revealed at f450.

## Timing rules taken from the references
| Rule | Used here |
|---|---|
| Fast action has no in-between drawings; holds are long | S03-S06 |
| Drawings on twos, position on ones | goose walk, 12-frame cycle |
| Silence just before or after new information | f286-305 total silence, then only the pull-in |
| Paper changes color for tension, then snaps back | f228-299 |
| Return to the same picture | f518 repeats the idea of frame 0 |

## Physics
- Planted feet stay on one spot: the lead for the whole film (he only pivots), the goose until f346.
- The neck keeps its volume: the outline gets about 15% thinner at full stretch.
- The bus eases out over 22 frames, dips 2 px and settles before the door opens.
- The sweat drop and the crumb accelerate as they fall.
- When the sandwich is taken his arm rises 1 px, because the weight is gone.

## Sound
17 sounds come from Freesound. Each one's own page was read and says Creative Commons 0: free for commercial use, no credit needed. Titles, authors and links are in `sound_assets.csv`. The foot slaps, ticks, thuds and far bird are made in code. The planned Mixkit and Pixabay sounds were not used, because those sites refused automated visits.

The mix is made by `src/mix.py`; the final cues are in `cue_sheet.csv`. The earlier plan is kept in `cue_sheet_planned.csv` and `sound_assets_planned.csv`. Raw sound files are not committed.

Target -16 to -14 LUFS, true peak at or below -1 dBTP. Last heartbeat f282; its tail is cut at f286. Second silence f499-509. All sound ends with the picture at f551.

## Continuity checks
Checked by `src/plan.py` (all passed):
- [x] Shots, camera, intensity, all three characters, the grey people, paper and sandwich cover f0-551 with no gap or overlap
- [x] The hat man never moves backward and never jumps more than 26 px
- [x] He can reach the sandwich at the theft
- [x] No sound cue inside either silence, f286-305 or f499-509
- [x] Every cue uses a listed sound; every listed sound is used; every panel exists

Checked by eye on the panels:
- [x] Hoodie, shorts, shoes, hair tuft and goose brow are the same in every panel
- [x] Sandwich whole until f402; one bite missing from f450
- [x] Bus stays on the right and does not leave
- [x] The hat man is framed out in 11a and S12; only his shoes and umbrella show in 11b

## Render result
**Changed while animating:** the goose's pupil slides at f537-541 instead of f542-545, so the last look is held for 10 frames. The planning tables and storyboard still show the older timing.

**Measured on the finished MP4**
- 1080x1920, H.264, yuv420p, 24 fps, exactly 552 frames, 23.0 s; AAC 48 kHz stereo
- Loudness -15.3 LUFS, peak -1.9 dBFS
- f286-305 and f502-509 silent (below -70 dB). The record scratch ends at f501, not f499 as planned
- No blank frames

**Seen by eye:** contact sheets of the whole reel, plus selected full-size frames. Not every shot's first and last frame was opened at full size.

**Not checked:** nobody has listened to the mix. Levels, timing and tone were judged from measurements only. Foot drift and line width were not measured.

The video file is not in this public repository.

## Open points
1. A small white paper wrapper was added to the sandwich so the wrapper sounds have a visible cause.
2. The bus is new: flat teal `#3E9C93`, no text, no logo.
