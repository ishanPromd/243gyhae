# 3 a.m.

A 30-second vertical horror short, one unbroken shot, made in Blender Python: a robot vacuum leaves the flat, stops at "nothing", asks it to move its feet, and comes back.

- `motion.py` - the script: every line, caption, step, light, door and robot move, with its time. Start here.
- `scene.py` - the corridor, vacuum and figure. `post.py` - mist, phone-camera look, captions.
- `voices.py` - turns raw voice takes into a hushed man, a phone-speaker voice and a small plastic speaker. `voices/` holds the result.
- `audio3d.py` - the soundtrack: every sound is placed around the listener's head (headphones), mixed to -14 LUFS.
- `render.sh` - runs everything. `CREDITS.md` - credits that must go with the video.

**Swap the voices:** put `m1 m2 m3 m4 g1 g2 g3 g4 v1 v2 v3` (.mp3 or .wav) in a folder, run `voices.py FOLDER voices`, copy the printed lengths into `LINES` in `motion.py`, then rerun `audio3d.py` and `post.py`. The picture does not need a new render as long as the start times stay the same.
