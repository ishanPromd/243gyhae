# Sound

## Recipe
- One quiet place sound (bed) about 20-30 dB under the biggest hit. It stops when the world stops.
- A sound on every contact, starting within one frame of the picture.
- **True silence** for 8-20 frames before the tiny event and before the explosion. The small sound then plays alone.
- Laughter starts at full level on the cut and stops dead.
- One loudest moment only. Give low booms an audible middle layer, or phones will not play them.
- Short voice reactions ("huh?", gasp, grunt, scream) add a lot; no dialogue needed.
- Vary repeated sounds slightly. Pan by screen position, at most 35 percent.
- Target -14 LUFS, true peak at or under -1 dBTP after AAC.

## Tool
```python
from audiokit import *
init(420,'raw')                                        # frames, folder with <id>.mp3
bed_('111',[(0,-36),(104,-36),(106,-90)])              # frame, level; -90 is off
put(24,clip('222',.05,.3,pitch=1.1,lo=200),-6,10,'222','first cut lands')
put(168,tick(900),-12,0,'synth','it lands')
master('mix.wav','cue_sheet.csv',silent=[(140,168)])
```
`clip(id, from, to, pitch, lo, hi, drive)` slices and shapes a file. A list for `pitch` bends it over time (also pass `dur` in seconds). `tick`, `foot`, `thud`, `chirp` and `noise` are made in code. `end=` in `put` stops a sound on a frame.

## Finding sounds
Freesound filtered to CC0 works well. Open each sound's own page and confirm the licence there; search filters can be wrong. Plot level per 50 ms to find where the real sound starts, because many files begin with silence. Record id, title, author, page, licence and date in `sound_assets.csv`. Do not commit raw files to a public repository.

You cannot hear the result. Report measurements as measurements and ask the user to listen.
