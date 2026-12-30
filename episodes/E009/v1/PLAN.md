# The Quiet Snack - script and shot plan

Status: rendered, waiting for owner review. 21.0 s, 504 frames, 24 fps, 1080x1920. No dialogue except "shhh".

**One sentence:** They expected the boy to be punished for the noisiest snack in the quietest place, but the librarian secretly eats it herself and is shushed by everybody, because she has been a snack thief from the start (crumbs on her collar in shot 2).

| Role | Wants | Problem |
|---|---|---|
| Boy, teal sweater | one chip | the bag is loud |
| Librarian, violet dress | silence for others, chips for herself | she cannot chew quietly either |
| Grey readers | peace | they judge everybody, in unison |

## Script
| # | Seconds | Frames | What happens | Camera | Sound |
|---|---|---|---|---|---|
| 1 | 0-2.5 | 0-59 | Huge silent hall. One dot of colour. His finger touches the bag: CRINKLE. Every head snaps round | high, tilted | room tone, page turn, one huge crinkle, 14 neck whips |
| 2 | 2.5-5 | 60-119 | Her SHHH is a storm: hair, papers and boy bend. Crumbs on her collar (the clue) | profile, she fills half the picture | "shhh" growing into wind, papers |
| 3 | 5-9 | 120-215 | He opens the bag like a bomb. One millimetre. Sweat runs down. A drop falls | front insert, one lamp, dark | heartbeat, tiny foil ticks, drop, then real silence |
| 4 | 9-12 | 216-287 | He places one chip in his mouth. Waits. Bites. CRUNCH. He freezes, readers rise behind him | very close, wide lens | 1 s silence, bass boom crunch, echo, record scratch |
| 5 | 12-15 | 288-359 | She rises like a tower. A long arm comes down and takes the bag. He gives up | from the floor, looking up | slow heels, dramatic three-note sting, foil |
| 5b | 15-17 | 360-407 | Same view as shot 1. She sits behind her desk with the bag. All read again. Peace | same as shot 1, locked | room tone, clock, 1.2 s real silence |
| 5c | 17-18 | 408-431 | CRUNCH from behind the desk. Nobody moves. Then every head turns, slowly | same, no cut | one small crunch, necks creak together |
| 6 | 18-21 | 432-503 | She is caught, chip in teeth. Boy and all readers: finger up. One combined SHHH bends her bun. She swallows: gulp | looking down over the ring of people | huge group shush, wind, silence, small gulp, last crumb |

## Direction
- Every shot has its own height and lens; shot 5b repeats shot 1 on purpose, so the audience compares.
- Acting before action: eyes move first, then head, then body. Hold each strong face 1-2 s.
- One thing moves at a time. The hall stays almost still, so one crinkle feels huge.
- The boy's fear: shoulders up, tiny pupils, inner brows up. The librarian never hurries.
- Shush gesture: index finger with thumb and side of the fist visible. Never a centred finger above knuckles.

**Palette:** cool paper grey, violet, teal, one red bag; dark green only in shot 3.

**Sounds:** free CC0 recordings only, licence listed per file at mix time.

## As built
Cuts at frames 0, 44 (her eyes, added), 60, 112, 208, 300, 360, 432. In shot 3 his eyes also show in the dark above the bag.

**Rebuild:** `N=504 node src/render.js OUT 1 all 0 1`, `python src/mix.py RAW_DIR AUDIOKIT_DIR mix.wav cues.csv`, then join with ffmpeg. Raw sounds and the video are not in this repository.

**Checked:** format, 504 frames, about -14 LUFS, true peak -1.3 dBTP, five silences, hits at 8, 44, 185, 200, 264, 320, 408, 448 and 491. Nobody has listened to the mix yet.
