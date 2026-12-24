# Good Boy - a 34 second night video without Blender

A man films the lamps on a bridge going out one by one. Somebody is walking his dog there. `good_boy.mp4` is the finished video (1080x1920, 30 fps, sound mixed for headphones).

The first 15 seconds are one real 360-degree night photo with a switch on every lamp. When the phone light comes on, everything near the phone is a small 3D scene, path-traced with Mitsuba 3 and laid over the same photo.

## Files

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
