# E001 "Perfectly Still" - production plan v1

**Status:** planned, waiting for `GENERATE E001`. Nothing drawn or rendered.
**Format:** 20.0 s, 480 frames, 24 fps, 1080x1920, no dialogue, no on-screen text, no music.
**Files:** [storyboard.csv](storyboard.csv) (every frame covered once), [cue_sheet.csv](cue_sheet.csv) (120 cues), [assets.csv](assets.csv) (sources and licences), [concepts](../concepts.md) (all ten ideas).

**The joke in one sentence:** we expect the table to be broken, but the shaking was always his own knee, because every noise stopped the moment he stood up.

## 1. Story
A courier waits in a quiet cafe with too much coffee. His cup will not stop rattling. He stands to glare at it and it stops. He folds a napkin under the table, sits, drinks, smiles. The rattle returns, faster. He steals the neighbor's book, which leaves them holding air, and jams it under too. He sits, drinks, hopes. It gets worse; the cup walks off the table and he catches it.

So he opens the parcel he was meant to deliver: a power driver. He bolts the table to the floor and slams it with his palm. It is immovable. He sits down one inch at a time. Silence. A smile.

Then everything shakes: his cup, the neighbor's cup, the lamp, the shelf. He hugs the table in terror. The neighbor simply looks down. The camera follows: the table is rock solid, and his knee is hammering it from below. The neighbor lays a teaspoon on the knee. Everything stops. Ashamed and grateful, he politely finishes his coffee. The neighbor's eyes widen for the first time. His eyelid twitches. *Ting.*

**Cause and effect:** more coffee > faster knee > more rattle > bigger repair. The bolts make it worse because a fixed table passes the shaking into the floorboards.

## 2. Characters
| | Courier | Neighbor |
|---|---|---|
| Silhouette | Pear body, long neck, 3.2 heads tall | Round, low, 2.4 heads tall |
| Look | Teal cap, short jacket, dark ink-blue trousers, big nose, thick brows that can leave the face outline | Plum high-collar coat, small bun, heavy lids, tiny mouth |
| Hands | Large, four fingers, very expressive | Small and neat, left-handed |
| Energy | Always leaning, always leaking movement | Almost motionless |
| Arc | Annoyed > proud > desperate > heroic > terrified > ashamed > doomed | Reading > robbed > patient > solves it > alarmed |

**Hand-drawn feel:** 9 px outlines with uneven width, slightly open corners, visible overlaps, lines redrawn every 3 frames within 1.5 px. Hold drawings keep that gentle life; no mechanical wobble.
**Extra:** one grey faceless customer whose only action is saving their own cup during the "earthquake".

## 3. Environment and color
Cafe corner on a cool morning: two pedestal tables, window with a faint street outline, hanging lamp, shelf with four cups, long floorboards. The floorboards explain how the shaking spreads.

| Use | Color |
|---|---|
| Wall / paper | `#E3EDF0` cool mist |
| Scenery lines and fills | `#A9B8C0` |
| Floorboards | `#C9D5DA` |
| Ink | `#22262E` |
| Courier cap and jacket | `#008E91` |
| Trousers | `#34435A` |
| Neighbor | `#93426C` |
| **Coffee cups (only warm accent)** | `#E4473F` coral |
| Impact frame | ink on white |

No yellow or orange grade; wood is grey-blue. The guide's yellow clue is replaced by coral for this episode.
**Table layout:** three empty cups stacked left, one on the saucer, two full right. Empties go 3 > 4 > 5 > 6, a visible count of how much he has had.

## 4. Storyboard
| Shot | Frames | Seconds | Picture |
|---|---|---|---|
| A | 0-72 | 0.0-3.0 | Wide. Cup already hopping. He grips the table, stands: it stops. Napkin |
| B | 72-108 | 3.0-4.5 | Floor insert. Napkin under the foot, two proud pats |
| C | 108-168 | 4.5-7.0 | Same wide. Sits, gulps, smiles. Faster rattle. Stands: it stops |
| D | 168-216 | 7.0-9.0 | Two-shot. Steals the book; empty hands stay in place. Second gulp |
| E | 216-252 | 9.0-10.5 | Cup close-up walks to the edge, falls, is caught. His eyes: decision |
| F | 252-276 | 10.5-11.5 | Low angle. Parcel torn open, driver raised |
| G | 276-312 | 11.5-13.0 | Three bolts, each closer. Palm slam. Full impact frame |
| H | 312-384 | 13.0-16.0 | Same wide. Slow sit. Silence. Then the whole cafe shakes |
| I | 384-438 | 16.0-18.25 | Neighbor looks down; camera sinks to THE KNEE; teaspoon; silence |
| D2 | 438-466 | 18.25-19.4 | Two-shot again. Shame, then the last sip |
| J | 466-480 | 19.4-20.0 | Extreme close-up. Eyelid twitch. Ting. Hard cut to frame 0 |

Full detail, with 47 beats, eye targets and continuity, is in `storyboard.csv`. Frame ranges exclude the last number.

## 5. Camera
- A, C and H use **identical framing**, so the audience compares them.
- A-E, F and J are locked off. G cuts closer three times on the bolt hits. H pushes in 6% over frames 350-384.
- I is the one showpiece: an 18-frame sink through the tabletop edge (396-414) with slow start and stop. It moves because the neighbor's eyes moved first.
- Shake only after the slam: 10 px, gone in 6 frames.
- Faces, cup and knee stay clear of the right 15% and bottom 20%.

## 6. Animation and physics
- **Knee:** heel lifts, ball of the foot stays planted. Thigh meets the tabletop underside and compresses 4 px. Cycle: 6, 5, 4, then 3 frames per bounce (4, 4.8, 6 and 8 per second). Contact frames equal the rattle frames exactly.
- **Cup:** hops 3-10 px, tilts up to 6 degrees, rotates slightly each hit, stays on or near the saucer. Coffee surface sloshes opposite to the tilt with a damped spring.
- **Table before the bolts:** top tilts up to 1.2 degrees about the pedestal. **After:** zero tilt; vibration moves to objects standing on the floor and to the lamp.
- **Grip (18-42):** energy travels up his arms: hands, forearms, cheeks, cap, each one frame later.
- **Cup fall (236-241):** leaves the edge with its last hop speed, true gravity arc; hand arrives on frame 241.
- **Driver:** heavy. He lifts from the legs, elbow drops, shoulders counterweight. Recoil jolts wrists first.
- **Slam (303-312):** 1 smear frame, 2 impact frames; the hand flattens while the table does not move; the shock returns up *his* arm to the cap.
- **Timing:** acting on twos; hits, falls and knee on ones. Planted feet drift 1 px or less.

## 7. Faces and reactions
| Frames | Courier | Neighbor |
|---|---|---|
| 0-42 | Pupils tiny, jaw set, cheeks vibrating | Reads |
| 42-58 | Narrow eyes, accusing finger | Reads |
| 108-144 | Smug: one brow high, lips pressed | Turns nothing, sees nothing |
| 144-162 | Smile stays while the eyes die | Page turn |
| 178-200 | Guilty grin | Looks at empty hands; one blink |
| 242-252 | Lids half down, brows meet, one twitch | - |
| 276-304 | Clenched teeth, heroic | - |
| 332-350 | Smile grows from one corner | Still in reading pose |
| 350-396 | Frozen smile > open terror | Eyes slide down; head never moves |
| 438-456 | Spoon, knee, drill, neighbor; ears redden | Calm |
| 456-466 | Polite, relieved | Eyes widen: the first big expression |
| 466-480 | Bliss, twitch, dread | - |

## 8. Sound timeline
| Seconds | Sound | Purpose |
|---|---|---|
| 0.00-1.75 | Rattle every 0.25 s over a soft cafe bed; faint knee knock hidden below | Hook and hidden clue |
| 1.75 | Chair squeak; rattle **stops** | Proof 1 |
| 3.2-4.3 | Paper fold, slide, two pats | Satisfying small fix |
| 5.0 / 5.7 | Gulp / cup down | Rule |
| 6.00-6.75 | Rattle, 4.8 per second; chair; **stops** | Proof 2 |
| 7.5-9.0 | Swish, book thud, chair, faster gulp | Speed rises |
| 9.17-10.0 | Rattle, 6 per second; air; catch | Near disaster |
| 10.1-10.5 | Cafe bed ducks away | Decision |
| 10.6-12.6 | Cardboard tear, trigger, three drives | Hype |
| 12.67 | Palm slam: loudest moment | Peak |
| 13.4-13.8 | Tiny sip, gentle cup | Contrast |
| **13.83-14.58** | **18 frames near silence** | Suspense |
| 14.58-17.75 | Rattle, 8 per second; neighbor cup, lamp and shelf join | Chaos |
| 16.5-17.75 | Camera goes below: rattle muffles, bare knee knocks take over | Reveal by ear and eye |
| 17.75 | One spoon tick, then **28 frames of silence** | The laugh |
| 19.04 / 19.42 | Sip / cup down | Dread |
| 19.75 | One ting, exactly 6 frames before frame 0 | Loop |

Each file is placed by its measured transient, not its start, with long lead-ins trimmed so nothing leaks into the silences, on a 2,000-samples-per-frame grid. Gains in the cue sheet are starting points. Target -16 to -14 LUFS, true peak at or below -1 dBTP.

## 9. Internet sounds and licences
All downloaded sounds come from Mixkit under the [Sound Effects Free License](https://mixkit.co/license/modal/sfxFree/): commercial and social media use allowed inside a larger work, attribution not required by the text read, no redistribution of the raw file. Checked 2026-12-30.

| Use | Sound | Listing | Preview |
|---|---|---|---|
| **Hero rattle** | Plate over a plate | [kitchen](https://mixkit.co/free-sound-effects/kitchen/) | [2935](https://assets.mixkit.co/active_storage/sfx/2935/2935-preview.mp3) |
| Hero runner-up | Glasses clinking | [kitchen](https://mixkit.co/free-sound-effects/kitchen/) | [2836](https://assets.mixkit.co/active_storage/sfx/2836/2836-preview.mp3) |
| Cafe bed | Hotel lobby with dining area ambience | [restaurant](https://mixkit.co/free-sound-effects/restaurant/) | [453](https://assets.mixkit.co/active_storage/sfx/453/453-preview.mp3) |
| Cup down | Dish placed in a wood table | [kitchen](https://mixkit.co/free-sound-effects/kitchen/) | [2933](https://assets.mixkit.co/active_storage/sfx/2933/2933-preview.mp3) |
| Chair | Chair seat wood squeak | [chair](https://mixkit.co/free-sound-effects/chair/) | [1016](https://assets.mixkit.co/active_storage/sfx/1016/1016-preview.mp3) |
| Napkin fold / slide | Quick paper crumple sound / Paper slide | [paper](https://mixkit.co/free-sound-effects/paper/) | [2996](https://assets.mixkit.co/active_storage/sfx/2996/2996-preview.mp3) / [1530](https://assets.mixkit.co/active_storage/sfx/1530/1530-preview.mp3) |
| Gulp / sip | Soft slurp / Mouth sipping a hot small drink | [drink](https://mixkit.co/free-sound-effects/drink/) / [glass](https://mixkit.co/free-sound-effects/glass/) | [3207](https://assets.mixkit.co/active_storage/sfx/3207/3207-preview.mp3) / [153](https://assets.mixkit.co/active_storage/sfx/153/153-preview.mp3) |
| Page / book snatch | Single book paging / Paper quick movement | [book](https://mixkit.co/free-sound-effects/book/) / [paper](https://mixkit.co/free-sound-effects/paper/) | [1101](https://assets.mixkit.co/active_storage/sfx/1101/1101-preview.mp3) / [2380](https://assets.mixkit.co/active_storage/sfx/2380/2380-preview.mp3) |
| Parcel | Paper crumble | [paper](https://mixkit.co/free-sound-effects/paper/) | [2382](https://assets.mixkit.co/active_storage/sfx/2382/2382-preview.mp3) |
| Driver | Quick drilling machine hum | [tools](https://mixkit.co/free-sound-effects/tools/) | [815](https://assets.mixkit.co/active_storage/sfx/815/815-preview.mp3) |
| Slam, book thud | Wood hard hit | [wood](https://mixkit.co/free-sound-effects/wood/) | [2182](https://assets.mixkit.co/active_storage/sfx/2182/2182-preview.mp3) |
| Knee | Hammer hit on wood | [tools](https://mixkit.co/free-sound-effects/tools/) | [830](https://assets.mixkit.co/active_storage/sfx/830/830-preview.mp3) |
| Spoon tick | Placing cutlery on a plate | [kitchen](https://mixkit.co/free-sound-effects/kitchen/) | [132](https://assets.mixkit.co/active_storage/sfx/132/132-preview.mp3) |
| Grip strain | Wooden floorboard creak | [wood](https://mixkit.co/free-sound-effects/wood/) | [337](https://assets.mixkit.co/active_storage/sfx/337/337-preview.mp3) |

**Status:** previews were decoded and measured (length, transient, loudness, tone). They were **not listened to**, since that is not possible here. "Plate over a plate" leads for the hero rattle because its attack arrives within 5 ms, against 235 ms for the peak of "Glasses clinking"; tight repeats need that. Low weight, lamp buzz and cloth are synthesized locally and marked as such.

## 10. Visual effects
| Frames | Effect |
|---|---|
| 0-42, 144-162, 220-240 | Two or three short vibration ticks beside the cup; more each time |
| 179 | One-frame smear on the book snatch |
| 236-241 | Coffee slosh and two droplets that land back in the cup |
| 264-268 | Two tapered ink streaks behind the raised driver |
| 276-278, 285-287, 294-296 | Local impact drawings: heavy hatching, 8-12 wood chips on gravity arcs |
| 303 | Arm smear |
| **304-306** | **Full impact frame:** ink on white, hand-hatched wedge shapes from the palm |
| 306-324 | Dust ring, chips settle and stay on the floor for the rest of the episode |
| 350-426 | Double-line vibration on cups, lamp and cap; none on the table itself |
| 426 | All vibration lines vanish on one frame |
| 470-474 | Eyelid twitch: two drawings |

Only one full-frame flash in 20 seconds.

## 11. Hype by second (0-10, planned estimates)
| Second | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Hype | 6 | 5 | 3 | 3 | 3 | 4 | 5 | 6 | 6 | 7 |
| Beat | rattle | stops | napkin | fold | pats, sit | gulp | faster | book | gulp | cup falls |

| Second | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|---|---|
| Hype | 7 | 9 | 10 | 3 | 1 then 8 | 10 | 8 | 9 then 0 | 2 | 4 |
| Beat | parcel | bolts | slam | slow sit | silence, storm | whole cafe | eyes, sink | KNEE, spoon | shame, sip | twitch, ting |

## 12. Punchline and replay
Three laughs of different kinds: **the knee** (truth), **the teaspoon** (tiny answer to a huge effort), **the last sip** (nothing learned).

- **Loop:** the final ting lands one bounce before frame 0, so the rhythm continues into the opening.
- **Second viewing:** the knee was visible in the first frame; the rattle always died when he stood; the empties count up; the parcel carried a driver symbol; the neighbor keeps "reading" an absent book.

## 13. Technical plan
1. **Design:** model sheets, props, background layers, palette check at 360x640.
2. **Stills test:** problem, decision and consequence frames. Redraw any unclear silhouette.
3. **Motion test:** frames 0-72 and 384-438 only. These carry the hook and the punchline; fix the walk of the cup, grip and knee here before anything else.
4. **Timed sketch version** of all 480 frames with sound.
5. **Final drawings:** key poses, breakdowns, secondary motion, line life, effects.
6. **Mix**, encode, re-measure, inspect every cut and contact, fix, render again.

Canvas renderer in the installed Chromium with FFmpeg. `timeline.json` feeds both picture and sound. Reusable parts: character rigs, IK, springs, line renderer, effects, audio placer. The final render is quick; most of the effort goes into steps 1-5, with as many correction passes as the checklist needs.

## 14. Weaknesses and improvements
| Risk | Response |
|---|---|
| Viewers spot the knee too early | Trousers sit close in tone to the table shadow; hands, cup and face are brighter and move more. Adjust contrast after the motion test |
| Viewers never see it, so the ending feels unfair | It must still be readable at 360x640 on a second look; checked as a pass/fail test |
| Eight different setups is a lot for 20 s | Four return as familiar framings (A = C = H, D = D2). If it feels rushed, extend to 22 s in shots H and I, not in the repairs |
| Repeating the fix three times could drag | Each round is shorter to set up and different in kind: polite, rude, absurd |
| 8 bounces per second on a 24 fps grid may strobe | Three distinct drawings per bounce plus vibration lines; fall back to a 4-frame cycle |
| Rattle could irritate | Five pitch variants, short tails, and it stops four times |
| Cafe recording may contain clear speech | Not checkable by ear here; low-pass filter, or replace with synthesized room tone |
| Someone may use the drill joke as "damage" | Tone stays silly: no one is hurt, no staff in distress |
| Similar gags may exist | One search found none; not proof |

**First test to run after posting:** change only the exit. Version A cuts on the ting (frame 480). Version B holds the frozen face for 24 more frames. Compare average watch time at the same post age.
