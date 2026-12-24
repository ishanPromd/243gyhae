# Night bridge - phone videos made from one real photo, without Blender

The newest direction is [`../home-camera/`](../home-camera/README.md). `lights-out/` was the one before: "He only moves when the lights go out." Everything in the picture is one real 360-degree photo, falling snow and an outline; the other man is never lit and never seen moving.

`walk/` was the test before it.

The rest of this folder is the first full version ("Good Boy", 34 seconds). It was not finished: in the light of the phone the man looked like a game character and the synthetic voices had no life. Its timing, lead, collar and paw prints are still useful.

The first 15 seconds are one real 360-degree night photo with a switch on every lamp. When the phone light comes on, everything near the phone is a small 3D scene, path-traced with Mitsuba 3 and laid over the same photo.

## Lights out (`lights-out/`)

| file | what it does |
| --- | --- |
| `dmotion.py` | when each lamp dies, where he stands after it, the cameraman's steps, hands, zoom, torch and turn |
| `shape.py` | the outline of the other man |
| `place2.py` | the photo as a place: soft lamp glow, light that falls off with distance, dark sky |
| `dark.py` | picture: photo, outline with real shadows on the snow, phone torch, turning round in the full panorama, phone look |
| `dsound.py` | 3D sound: lamps, his steps, the other one's steps in the dark, a breath behind the right ear |

    cd lights-out && mkdir p2                                   # plate.npz goes into p2/
    DATA=p2 PANO=night_bridge_8k.png python dark.py picture.mp4 0 600
    python dsound.py SFX KEMAR.npz sound.wav

## The walk (`walk/`)

| file | what it does |
| --- | --- |
| `walk_test.mp4` | the 12 second test: picture and real recorded sounds, no voices yet (1080x1920, 30 fps, sound mixed for headphones) |
| `wmotion.py` | steps of the cameraman, phone shake, zoom, lamps, where the other man is |
| `world.py` | cuts the photo into ground, bridge deck, fences, lamps, bollards, trees and sky, gives each its real distance, fills what was hidden behind them, and shows it from any place within about 6 m |
| `walker.py`, `world_geo.py` | the other man walking (joint angles of normal human gait, feet that do not slide), lit only by the lamps (Mitsuba) |
| `walk.py` | picture: photo world, man, snow standing in the world, phone look |
| `wsound.py` | 3D sound: each footstep on the frame where the heel lands |

    cd models_folder && PLYDIR=tmp MAN=.. python ../walk/walker.py ../walk/man 78 330 1
    cd walk && DATA=. PANO=night_bridge_8k.png python walk.py picture.mp4 0 360     # plate.npz and view.py beside it
    SND=../sound.py python wsound.py SFX KEMAR.npz sound.wav

## Files of the first version

| file | what it does |
| --- | --- |
| `bmotion.py` | the timing of everything: lines, lamps, steps, camera, paw prints. Picture and sound both read it |
| `view.py`, `plate.py` | look into the panorama like a camera; split the photo into one layer per lamp (`plate.npz`) |
| `glb.py`, `man.py` | load the clothing models, dress and pose the man, put snow on him |
| `near.py` | the close-ups after the phone light comes on: man, lead, collar, snow that takes prints |
| `far.py` | the same man standing under the bridge lamps, with his shadows, as layers for the photo |
| `film.py` | joins it all: lamps, falling snow, breath, hand shake, exposure, phone look, captions |
| `voices.py`, `sound.py` | voice treatment and the 3D (binaural) mix |
| `test_clip.py`, `test_sound.py`, `night_bridge_test.mp4` | the first 10 second look test |

## Make it again

Needs `numpy scipy opencv-python pillow mitsuba` (and `pyworld soundfile` for the voices), plus the photo and models in `CREDITS.md`.

    python plate.py                                         # photo -> plate.npz
    PLYDIR=tmp python far.py plate.npz far.npz              # about 1 minute
    PLYDIR=tmp python near.py near 454 909 1 --w 648 --spp 12   # about 15 minutes on 4 cores
    DATA=. python film.py picture.mp4 0 1026                # or in parts: 0 270, 270 520, 520 720, 720 1026
    python voices.py RAWVOICES vox
    python sound.py SFX vox KEMAR.npz mix.wav

`film.py`, `sound.py` and `voices.py` reuse the phone look, the measured-ears code and the voice tools in `blender/vacuum-3am/` (plain Python, no Blender).

The video is computer generated with synthetic voices: label it that way when you post it.
