# "Just Me" – horror short, one unbroken shot, 2:59, 1080 x 1920

You sit in a parked car at night in the rain, on the phone with a roadside help line. Told almost entirely by sound, with 3D audio for headphones. Everything seen is computer generated; no real person is shown.

- `SCRIPT.md`: the whole script and every voice line
- `look_test.jpg`: three moments of the film (work in progress, the last frames are still rendering)

## How the picture is made

The car is rendered once per lamp (display, gauges, hazard lights, interior light, truck, flashlight ...). For every frame the lamps are mixed again in their brightness of that moment, the road is put behind the glass, and rain, drops and wipers are simulated on the windshield. So the light always fits, and a frame takes about a second on a normal computer.

`car/` (needs Blender as a Python module: `pip install bpy`)

| file | what it does |
| --- | --- |
| `nite.py`, `car.py`, `cab.py`, `dn.py` | the car inside: dashboard, steering wheel, displays, mirror, seats, wipers, one layer per lamp |
| `road.py` | a real road photo by day becomes the same road at night, with distances |
| `ext.py`, `fig.py` | prepares the clothes, body, hands and truck models and poses them |
| `back.py` | the one on the back seat, seen in the mirror, and the light of the truck in the car |
| `man.py` | the man with the flashlight at the hood |
| `climb.py` | the dark figure that climbs into the front |
| `truck.py`, `run.py`, `hand.py` | the truck, the two people running away, the gloved hands |

`film/`

| file | what it does |
| --- | --- |
| `tl.py` | the clock of the film, driven by the voices; sound, captions and picture all read it |
| `ui.py` | the two car displays: running call, seat map, warnings, survey |
| `glass.py` | rain drops, runs, truck splash and wipers |
| `mkey.py` | which mirror pictures are needed |
| `film.py` | puts every frame together (`still T.. OUT.jpg`, `part FIRST LAST OUT.mp4`) |
| `snd.py` | 3D sound for headphones: `python snd.py SOUNDS VOICES kemar.npz story.wav` |
| `voices.py`, `stt.py`, `subs.py` | voices through the ElevenLabs API, speech check against the script, captions |

The voice takes, the library sounds, the 3D models and the rendered layers are not in the repository. No key is stored in the code.

## Credits

These models are free to use, also commercially, as long as the authors are named (CC BY 4.0). Changed: posed, simplified, new materials. **Put these three lines in the video description:**

- "Hoodie" by Virtual Pandora, sketchfab.com/3d-models/97611a53e3b846f69e0655b210f72b2f
- "Male Body" by Alexander Antipov, sketchfab.com/3d-models/15a422001834483c9750ce6117d59cc1
- "Semi-Truck Lowpoly Model" by Syed.Irfan, sketchfab.com/3d-models/8d333a52ca6b4afbaba8002d236c5ef0

Road photo: [Small Rural Road 02](https://polyhaven.com/a/small_rural_road_02), Poly Haven, CC0 (no credit needed).
