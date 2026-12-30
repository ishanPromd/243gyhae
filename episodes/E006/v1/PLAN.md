# Loud Headphones

504 frames, 24 fps, 21.0 s, 1080x1920. No dialogue. 120 beats per minute, so one beat is 12 frames.

**Joke:** a scary biker headbangs on a quiet train. His plug pops out: he is listening to a bunny song. Everybody laughs. But the metal can still be heard. It was the little knitting granny all along.

| Frames | Shot |
|---|---|
| 0-59 | Biker headbangs, neighbours squeeze away, granny knits. Clue: her yarn ball bounces on the beat |
| 60-95 | He opens one eye and stares |
| 96-119 | Neighbour gulps and whistles |
| 120-143 | Train brakes, everybody slides |
| 144-179 | Cable pulls tight, plug pops out at 160, silence |
| 180-203 | Phone turned round: dancing bunny |
| 204-239 | Same bench, wrong song; neighbours hold in a laugh |
| 240-299 | Three HAHAHA scenes with purple stripes |
| 300-335 | Record scratch, silence, he finds the plug |
| 336-383 | He turns the song off; the metal goes on; eyes slide to granny |
| 384-419 | Granny smiles, pulls out her own plug at 413, silence |
| 420-467 | Granny is the real metal head |
| 468-503 | First picture again: now everybody is afraid of granny |

**Look:** solid vector shapes, thick even outline, purple train with teal, coral, orange and pink. Not sketchy.

**Sound:** `cue_sheet.csv` lists every placed sound. The bunny song is original and made in code. The rock loop is a CC0 file whose author says they made it themselves. No recordings of existing meme clips are used.

**Rebuild:** `node src/render.js OUT 1 all 0 1`, then `python src/mix.py RAW_DIR AUDIOKIT_DIR mix.wav cues.csv`, then join with ffmpeg. Raw sounds and the video are not in this repository.

**Checked:** format, length, loudness (-14.2 LUFS), peak (-2.0 dBTP), four silences. Sound start tests at f160 and f300 report early because another sound plays just before. Nobody has listened to the mix yet.
