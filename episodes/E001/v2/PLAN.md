# E001 "Perfectly Still" - revision v2

**Status: REJECTED by the owner on 2026-12-30 (visual direction). Archive only; do not build on it.** Nothing was animated or rendered.
**Format:** 20.0 s, 480 frames, 24 fps, 1080x1920, no dialogue, no text, no music.
**Files:** [keyframes](keyframes/) | [storyboard.csv](storyboard.csv) | [cue_sheet.csv](cue_sheet.csv) | [assets.csv](assets.csv) | [drawing code](src/) | [v1, unchanged](../v1/PLAN.md)

## 1. Improved story
A courier's coffee cup is leaping around his table. He holds on for dear life. He stands up and it stops.

He fixes it like a surgeon, with one folded napkin. The shaking returns, faster. He steals the neighbor's book and stamps it under the foot; the neighbor keeps reading the air. Faster still. He tears open the parcel he should be delivering, roars, and bolts the table to the floor.

Silence. A proud smile. Then the entire cafe shakes, **except the table**. The neighbor looks down, and so do we: it is his own knee.

The neighbor calmly presses the knee down. Silence. But the shake is only trapped. It climbs through his hip, belly, shoulder and jaw and pops his cap off. The neighbor presses the cap back on. Silence again. Then the neighbor's sleeve begins to ripple.

Now the neighbor shakes from head to toe and their cup dances. The courier, still for the first time, takes one perfect sip. He notices their shaking table. Kindly, he raises the driver.

**Why it works better:** the calm person who saw everything pays for touching it. The hero gets exactly what he wanted, learns nothing, and offers the same wrong fix. The last frame of the story is the first problem again, so the loop is part of the joke.

## 2. Five endings, scored
These are creative judgments, not audience data. Weights: surprise 25, clear without words 20, pays off the setup 20, physical comedy 15, sound 10, replay 10.

| Ending | What happens | Surprise | Clear | Payoff | Physical | Sound | Replay | **Total** |
|---|---|---|---|---|---|---|---|---|
| **1. Pass It On** (role reversal + second punchline) | The shake is trapped, climbs his body, crosses into the neighbor; he offers to bolt *their* table | 23 | 17 | 19 | 15 | 9 | 10 | **93** |
| 2. Whack-a-Knee (transfer only) | Neighbor clamps the knee; the other knee starts, then an elbow, then the cap. They run out of hands | 18 | 19 | 16 | 15 | 9 | 7 | **84** |
| 3. Same Coffee (visual irony) | Pull back: every knee in the cafe is bouncing, in rhythm, under every table | 20 | 18 | 14 | 10 | 10 | 9 | **81** |
| 4. The Last Cup (reverse comedy) | Neighbor confiscates his coffee, politely finishes it, and their own knee starts | 17 | 17 | 18 | 10 | 8 | 9 | **79** |
| 5. Bolted Shoe (unexpected consequence) | Neighbor bolts his shoe down. Peace. He stands to thank them and the whole floor section comes with him | 19 | 15 | 17 | 12 | 8 | 6 | **77** |

**Rejected:** the v1 teaspoon. It solved the problem with an object that had no earlier meaning.
**Recommended: ending 1.** It contains the best moment of ending 2, but stops before the pattern becomes predictable, then turns it around.
**Its one risk** is that viewers miss the transfer. The answer is order: one moving bulge at a time, silence on both sides, and a visible ripple running up the sleeve.

## 3. Keyframes
| Key | Frames | Picture | What to approve |
|---|---|---|---|
| A | 0-12 | [Opening](keyframes/E001_v2_key_A.png) | Cup already airborne; whole cast and cafe |
| B | 24-48 | [Confused face](keyframes/E001_v2_key_B.png) | Lead design and range of deformation |
| C | 102-123 | [First failed repair](keyframes/E001_v2_key_C.png) | Smile alive, eyes dying |
| D | 234-252 | [Maximum escalation](keyframes/E001_v2_key_D.png) | How far the drama may go |
| E | 342-363 | [Knee reveal](keyframes/E001_v2_key_E.png) | Cause visible at a glance |
| F | 456-471 | [Punchline](keyframes/E001_v2_key_F.png) | Reversal; same room and framing as A |

All six use one set of character, prop and room drawings, so the approved look is the look that will move. They are original and drawn in code, with no generated images and no traced frames.

**Known limits of the stills:** steam, dust and cloth folds are simplified. Neighbor and guests need more hand poses. These are the first items in the animation build, not final polish.

## 4. Structure
| Shot | Seconds | Beat | Hype (planned, 0-10) |
|---|---|---|---|
| A, B, A | 0.0-2.5 | Airborne cup, vibrating face, stands: stops | 8, 9, 2 |
| C1, C | 2.5-5.1 | Napkin surgery, perfect sign, dying smile | 3, 5 |
| D | 5.1-7.0 | Book theft; neighbor reads air; slow sit | 6 |
| E | 7.0-8.5 | Cup walks off the edge; catch; look to lens | 7 |
| F, G | 8.5-11.25 | Driver, roar, three bolts, slam | 9, 10 |
| H | 11.25-13.75 | Immovable; **26 frames of silence**; whole room shakes | 1, 10 |
| I | 13.75-15.75 | Sink below the table; THE KNEE; hand; silence | 9, 0 |
| J | 15.75-17.9 | Shake climbs; cap pops; pressed back; sleeve ripples | 6, 8, 0 |
| K | 17.9-20.0 | Neighbor shakes; perfect sip; "let me fix that" | 9 |

**Three rules the viewer can learn:** standing stops it, sitting restarts it, and every repair makes it faster (hits every 6, 5, 4, then 3 frames).
**Replay details:** driver symbol on the parcel from frame 0; the neighbor never stops reading air; guests lift their cups before the quake; only the bolted table is still at the end; the empties end up on the floor.

## 5. Animation plan
- **Performance first:** key poses drawn for each beat, then breakdowns and in-betweens. No position tweening between two stills.
- **Four parts for every major action:** listed per beat in the storyboard. Example, slam: palm winds back (264-266), 1 smear frame, contact (267), 2-frame silhouette, then the shock returns up *his* arm because the table does not move.
- **Head:** eyes move first, head 2 frames later, cap 2 after that. Eyes, lids and brows are separate; blinks take 5 frames and never land on the same frame for both characters.
- **Body:** curved spine, shoulders lead the arm, elbow and wrist arrive one frame apart, fingers close last. Planted shoes drift 1 px or less; heel lifts while toes stay down.
- **Traveling shake:** one swelling of about 18% moves through the outline: hip 384, belly 387, shoulder 391, jaw 395, cap 399. It reverses into the neighbor: hand 417, elbow 421, shoulder 425, full body 429.
- **Liquid:** coffee surface tilts against the cup on a damped spring; droplets follow true gravity.
- **Timing:** acting on twos, contacts and shakes on ones. Redrawn-line life every 3 frames; planned holds stay almost still.

## 6. Cafe life
| Element | Constant | Reaction to the shake |
|---|---|---|
| Steam | Curls slowly | Bends during rattles, rises straight in silence |
| Lamp | Still | Sways from 216, swings from 300 |
| Guests | Stir, sip | Freeze, duck, then lift their cups clear |
| Shelf cups | Still | Hop on the slam; one teeters at 318 |
| Window | Trees, a cyclist passes once | None: the outside world does not care |
| Shadows | Under every contact | Shrink when objects leave the surface |

Scenery stays pale with thin lines. Full color is only on the leads, the coffee and the driver.

## 7. Camera and effects
- A, H and K share one framing so the change reads instantly. Eleven setups; each cut gives new evidence, a face or a result.
- **B** close-up pushes in 4% over 24 frames. **G** cuts closer on each bolt. **I** sinks 12 frames because the neighbor's eyes moved first. No other camera move.
- **Shake:** only after the slam, 12 px, gone in 8 frames. During the quake the room moves, not the camera.
- **Speed lines:** only G (234-264). **Silhouette:** 268-270. **Freeze:** 2 frames on the slam. One full-frame brightness change per second at most.

## 8. Sound
Cue count goes from **120 to 50**. The old sheet listed every rattle hit twice; these are now edited phrases. The bed is 4 dB lower; gulps, pats, cardboard layers, lamp buzz and spoon are gone.

| Moment | Sound |
|---|---|
| 0.0 | Rattle on the first frame |
| 2.1 | Last clink; first silence |
| 5.9 | A page of air, very quiet |
| 11.13 | Slam: loudest moment, then dust and nothing for 1.08 s |
| 12.5 | Whole cafe |
| 13.75 | Goes underwater; bare knee knocks lead |
| 15.2 | Hand clamp, then **15 frames of silence** |
| 16.0-16.7 | Tremor rises in pitch as it climbs; cap pop is the top note |
| 16.9 | Soft pat, then **13 frames of silence** |
| 17.9 | Rattle returns on the *other* side of the stereo picture |
| 19.6 | Motor spins up, cut dead at the loop |

**Cafe recording:** replaced. A speech detector found no speech above its threshold in "Hotel restaurant ambience and footsteps" (mean probability 0.01), the cleanest of eight tested. If any word is ever heard, "Small stove extractor fan" is the mechanical, voice-free replacement, already listed.
**Unverified:** nobody has listened to any file; I can measure sound but not hear it. Every source is marked in `assets.csv`, and all but two have a named fallback or are synthesized. Synth is used only for low-end weight and the invented body wobble. No action is needed from you.
**Licence:** Mixkit Sound Effects Free License, read 2026-12-30: commercial and social use allowed inside a larger work. Raw files stay out of this public repository.
**Mix target:** -16 to -14 LUFS, true peak at or below -1 dBTP.

## 9. Production order after GENERATE
1. Turnarounds, remaining mouths and hands, second pass on cloth and steam.
2. Motion test of three hard moments: 0-48 (hook), 342-378 (knee and clamp), 384-444 (traveling shake). Fix here first.
3. Timed sketch of all 480 frames with sound.
4. Final drawing, secondary motion, effects.
5. Mix, render, check every cut and contact at full size and at 360x640, fix, render again.

## 10. Remaining risks
| Risk | Response |
|---|---|
| Transfer unclear | Motion test 3; if unclear, take 12 frames from the napkin |
| Eleven setups feel rushed | Extend to 22 s in H and J, not in the repairs |
| 3-frame shake strobes | Echo drawings; fall back to a 4-frame cycle |
| Bright burst in G is tiring | One entry and one exit only; no flicker inside |
| Drill near a person reads as a threat | It always points at the table, his face stays kind, and we cut before contact |
