# The Perfect Parking

532 frames, 24 fps, 22.2 s, 1080x1920. No dialogue, no letters except the P on the sign.

**Joke:** a proud driver squeezes a big car into a tiny place between two parked cars. Perfect, but no door opens. He squeezes out and celebrates. Both neighbours drive away. The whole car park is empty. Then one more car comes, passes all the free places and parks right against his.

| Frames | Shot |
|---|---|
| 0-107 | Locked wide: backing up, stop, backing up; guide whistles, children lick ice cream |
| 108-147 | Straight down, tilted |
| 148-191 | Painted close-up: two mirrors, one leaf slips through |
| 192-235 | Same wide: silence, ice cream falls at 220, the guide claps |
| 236-299 | Windscreen: the doors open two centimetres, tk at 244, 251, 265, 272; stare in silence |
| 300-343 | He squeezes between the cars; a button shoots off |
| 344-375 | The children hold in a laugh, then burst |
| 376-451 | Pop, fall at 387, victory at 402; both neighbours leave |
| 452-509 | Very high view: empty car park; a car parks against his at 490, its door hits his at 500 |
| 510-531 | His face, one eye twitches |

**Palette:** cream paper, green car, coral shirt, blue and pink children, orange vest; deep red only in the painted close-up.

**Sound:** `cue_sheet.csv` and `sound_assets.csv`. Meme-style sounds only; no recordings of existing meme clips.

**Rebuild:** `N=532 node src/render.js OUT 1 all 0 1`, `python src/mix.py RAW_DIR AUDIOKIT_DIR mix.wav cues.csv`, then join with ffmpeg. Raw sounds and the video are not in this repository.

**Checked:** format, length, -14.1 LUFS, true peak -2.3 dBTP, five silences, hits at 220, 244, 251, 387, 402 and 510. Nobody has listened to the mix yet.
