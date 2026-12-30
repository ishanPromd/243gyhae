# The Snack

492 frames, 24 fps, 20.5 s, 1080x1920. No dialogue.

**Joke:** a boy's snack gets stuck in a vending machine. He taps, shakes and finally gives it an epic kick, and nothing moves. A little girl pokes it with one finger and everything falls out and buries him. He is happy for one second. Then he sees that his own snack is still stuck.

| Frames | Shot |
|---|---|
| 0-47 | Seen from inside the machine: face on the glass, green packet hanging over his head |
| 48-107 | Wide: tap, tap, tap, forehead on the machine |
| 108-137 | He shakes the whole machine |
| 138-155 | Inside again: only the packet swings, then stops |
| 156-197 | The gray queue laughs (purple stripes, HAHAHA); the girl only drinks |
| 198-227 | Sad walk, stop, angry eyes |
| 228-239 | Run |
| 240-275 | The kick as a serious slow-motion painting, with a tiny innocent machine in the corner |
| 276-335 | Impact, smoke clears: machine fine, boy upside down on it, slides down, silence |
| 336-387 | The girl walks over, drinks, pokes with one finger at 372, silence |
| 388-431 | Ding, rumble, snack avalanche |
| 432-467 | Silence, POP at 439, one happy second, eyes turn to the glass |
| 468-491 | First picture again: machine empty, only his packet left |

**Look:** reference-type picture: cream paper, mostly empty, thin clean lines with tapered ends, gray background people, one oversized red object, colour only on clothes and snacks. Lines are steady, not sketchy.

**Sound:** `cue_sheet.csv` lists every placed sound, `sound_assets.csv` the sources. Meme-style sounds only; no recordings of existing meme clips.

**Rebuild:** `N=492 node src/render.js OUT 1 all 0 1`, then `python src/mix.py RAW_DIR AUDIOKIT_DIR mix.wav cues.csv`, then join with ffmpeg. Raw sounds and the video are not in this repository.

**Checked:** format, length, loudness (-14.1 LUFS), true peak (-2.1 dBTP), three silences, hits at f84, f156 and f439. The start tests at f276 and f399 report early because a rising wind and a scream play just before. Nobody has listened to the mix yet.
