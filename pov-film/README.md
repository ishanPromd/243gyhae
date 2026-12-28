# Still on Duty

A 38-second first-person supernatural short film, built entirely in Blender by Python. One unbroken camera, 1128 frames,
vertical 1080 × 1920, 30 fps, no dialogue. Story, scene list and frame timeline: [docs/PRODUCTION.md](docs/PRODUCTION.md). Sound: [docs/SOUND.md](docs/SOUND.md).

No AI video generation, no image-to-video, no downloaded footage. Every frame is ray-traced from 3-D geometry by Cycles. All surfaces
are procedural except the rider's skin, which uses one public-domain (CC0) skin map. The sound is mixed in code, in three
dimensions, from licensed effects recordings.

## Run it

Blender 5.x (written and tested with 5.3.1), FFmpeg, and about 8 GB of RAM.

```bash
cd pov-film
blender -b -P scripts/bake_cloth.py -- rider       # about 16 min, once
blender -b -P scripts/bake_cloth.py -- keeper      # about 2 min, once
blender -b -P scripts/build_scene.py               # about 20 s, the first time 2 min (folds) -> output/still_on_duty.blend
blender -b -P scripts/make_audio.py                # about 30 s  -> still_on_duty.wav (binaural) and still_on_duty_51.wav
blender -b -P scripts/validate.py                  # 40 continuity checks
blender -b -P scripts/render_preview.py            # one still per beat + contact sheet
blender -b -P scripts/render_final.py              # 1080x1920, 256 samples, PNG sequence
scripts/export_video.sh output/frames_final        # -> output/still_on_duty.mp4 and still_on_duty_51.mp4
PY=python3 scripts/make_social.sh                     # or: the whole film at 1080x1920 without a graphics card (about 9 h on 4 cores)
python3 scripts/make_cover.py                         # cover picture with the title -> output/still_on_duty_cover.jpg
```

Without a Blender install, `pip install bpy numpy scipy` into Python 3.13 and replace `blender -b -P x.py --` with `python x.py`.
SciPy is needed once, to solve the folds of the coat (the result is kept in `cache/`); Blender's own Python can get it with `<blender>/python/bin/python -m pip install scipy`.

To edit by hand, open `output/still_on_duty.blend` (keep the `cache/` folder next to `output/`). Everything is keyed on
normal F-curves, every material is a node tree, and the story beats are timeline markers.

## Layout

```
pov-film/
  film/
    config.py         beats, geography, vehicle dimensions, render profiles
    timeline.py       time controller: one clock per system
    camera_rig.py     POV camera, gaze, inertia, vibration, spirit flight
    human.py          body from CC0 base mesh, 53-bone rig, IK, finger curl
    face.py           shape and fear targets, skin, eyes, teeth, tongue, brows, lashes, wet hair
    characters.py     clothing, coat trim, hood, gloves, boots, grip, cap, lantern, rider assembly
    supernatural.py   spirit shader, the keeper, beard strands, embers, spirit arms
    simulation.py     cloth bake and cached replay
    wrinkles.py       fold solver: turns the simulated coat into real creased cloth
    sleeves.py        the two forearms she sees, riding and standing: folded sleeves with hem, stitches, cuff strap
    arrival.py        what the train does to the place: jumping grit, brake sparks, thrown rain
    bicycle.py        bicycle: steering, wheels, brakes, chain, cranks, mirror, speed read-out
    train.py          locomotive, coaches, bogies, passengers
    environment.py    terrain, wet asphalt, railway, crossing boards (whole and broken), hut
    vegetation.py     trees, grass, reeds, litter
    weather.py        sky, fog, rain, splashes
    wildlife.py       crows, blown leaves
    materials.py      shared PBR materials        nodes.py  shader-node helper
    lighting.py       all lamps                   post.py   render settings, compositor
    director.py       turns clocks into keyframes assemble.py  builds everything
    audio.py          sound score and mastering   geo.py    mesh and F-curve helpers
    surround.py       3-D sound: binaural head model and 5.1 panning
  scripts/            bake_cloth, build_scene, make_audio, validate, render_preview, render_final, render_frames, steady, export_video, make_face_masks
  assets/mpfb_cc0/    human base mesh, morph targets, rig, weights, skin map (CC0)
  docs/               PRODUCTION.md: story, scenes, timeline, physics, lighting   SOUND.md: sound
  cache/ output/      generated, not in git
```

## Assets

| Asset | Source | Licence |
|---|---|---|
| Human base mesh, morph targets, 53-bone rig, weights | MakeHuman / MPFB data, via the `anny` 0.6.2 package on PyPI | CC0, licence file in `assets/mpfb_cc0/` |
| Expression targets, skin region map | MakeHuman / MPFB2 repository | CC0 |
| Skin colour map `textures/skin_female.jpg` | MakeHuman community skin, via the `ara3d-data` 1.4.0 package on npm | CC0 |
| 39 effects recordings in the soundtrack | Epidemic Sound library, listed in `docs/SOUND.md` | producer's subscription; the finished mix may be published, single recordings may not be passed on |
| Everything else: vehicles, clothing, hut, signals, trees, sky, textures | generated by this code | original |

**What you have to supply:** nothing to watch, open or re-render the film; both mixed soundtracks are in the package. Only if you want to
**re-mix** the sound, put the recordings into `output/sfx/`; without them `make_audio.py` uses weaker synthesised stand-ins and names them. Names, numbers and liveries are invented; there are no real brands.

Worth replacing if you want to go beyond this version: photo-scanned trees and ground, and a sculpted face with
wrinkle maps for the keeper. Import them into the collections `VEGETATION` and `SUPERNATURAL`.

## Render profiles

| Profile | Size | Samples | Use |
|---|---|---|---|
| `draft` | 360 × 640 | 12 | staging |
| `preview` | 540 × 960 | 32 | stills per beat |
| `container` | 540 × 960 | 10 – 24, more on story close-ups | whole film on a small CPU machine, enlarged at export |
| `social` | 1080 × 1920 | 4 – 10, more on story close-ups | whole film at full size on a small CPU machine; run `scripts/steady.py` over the frames before export |
| `final` | 1080 × 1920 | 256 | delivery |
| `master` | 1080 × 1920 | 512 | `render_final.py -- --master` |

All of them use Cycles, OpenImageDenoise (or OptiX), a 180° shutter (360° while the train passes) and AgX.

## Speed

- `render_final.py` picks OptiX, CUDA, HIP, Metal or oneAPI if it finds one. Use a GPU for `final`.
- Several machines: `-- --shard 0/3`, `-- --shard 1/3`, `-- --shard 2/3`. Finished frames are skipped, so any render can be stopped and resumed.
- Cloth is baked once and replayed. Grass, ballast, leaves and rain are instances: 78 000 objects cost almost no memory.
- Light-gathering rays see an analytic sky instead of the cloud noise.
- The most expensive items, in order: wet asphalt shader, fog, clouds. For a quick test hide `FX_fog`.

## Change it

- Timing: the `T` dictionary in `film/config.py`. Picture, physics and sound all follow it.
- Time effects: the rate curves in `film/timeline.py`. Give any system its own clock.
- Camera flight: `spirit_keys()` in `film/camera_rig.py`.
- Colours: constants at the top of `film/materials.py`.

Run `validate.py` after a change. It checks that the train still misses her, that it only ever gets closer, that the wheel is really in the hole, that the wheels do not slip,
that the frozen world moves only on a heartbeat, that heartbeats in the sound land on heartbeats in the picture, that the camera touches nothing, and
that every animated property still exists.

## Where each requested deliverable is

| | | | |
|---|---|---|---|
| 1 Story concept | PRODUCTION §1 | 11 Physics | `simulation.py`, `director.py`, §5 |
| 2 Scene breakdown | §2 | 12 Time controller | `timeline.py`, §4 |
| 3 Event timeline | §3 | 13 Lighting | `lighting.py`, §6 |
| 4 Directory hierarchy | above | 14 Compositing | `post.py`, §7 |
| 5 Assets | above | 15 Sound timeline | `audio.py`, `docs/SOUND.md` |
| 6 Blender scripts | `film/`, `scripts/` | 16 Preview script | `render_preview.py` |
| 7 Materials | `materials.py`, `nodes.py` | 17 Final script | `render_final.py` |
| 8 Camera rig | `camera_rig.py` | 18 FFmpeg export | `export_video.sh` |
| 9 Character animation | `human.py`, `characters.py` | 19 Optimisation | Speed, above |
| 10 Environment | `environment.py`, `vegetation.py`, `weather.py` | 20 Instructions | Run it, above |
