# 3 a.m.

A 40-second vertical horror short, one unbroken shot, made in Blender Python. A man on the phone with his girlfriend films his robot vacuum leaving the flat at 3 a.m. It stops at "nothing" and asks it to move its feet.

- `motion.py` - the script: every line, caption, step, light, door and robot move, with its time. Start here. It also holds the fright: the flinch and stumble (`STUMBLE`, `RAIL`), the shaking hands (`SHAKE`), his heartbeats (`HEART`), his breaths (`BREATHS`) and one curve for how afraid he is (`fear`).
- `scene.py` - the corridor, vacuum and figure. `post.py` - mist, phone-camera look, captions.
- `voices.py` - turns raw voice takes into a hushed man, a phone-speaker voice and a small plastic speaker. `voices/` holds the result.
- `audio3d.py` - the soundtrack: every sound is placed around the listener's head (headphones), mixed to -14 LUFS. Music and haunting layers enter and swell with `fear(t)`; the heart is heard on exactly the beats that shake the picture.
- `render.sh` - runs everything. `CREDITS.md` - credits that must go with the video.

**Swap the voices:** put `m1 m2 m3 m8 m7 m4` (him), `g1 g2 g3 g4 g5 g6 g7 g8` (her) and `v1 v2 v3` (vacuum) as .mp3 or .wav in a folder, run `voices.py FOLDER voices`, copy the printed lengths into `LINES` in `motion.py`, then rerun `audio3d.py` and `post.py`. The picture does not need a new render as long as the start times stay the same.
