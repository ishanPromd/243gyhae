# "Just Me" – horror short, one unbroken shot, 2:14, 1080 x 1920

You sit in a parked car at night in the rain, on the phone with a roadside help line. Told almost entirely by sound, with 3D audio for headphones. Everything seen is computer generated; no real person is shown.

- `SCRIPT.md`: the script of the new version (two ghosts, 2:54); its code is in `two/`. Everything outside `two/` belongs to the 2:14 version
- `look_test.jpg`: four moments from the finished film

## How the picture is made

You see through Daniel's eyes, and he never sits still. `film/act.py` is his whole performance: where he looks, how he leans, what each hand does, second by second, tied to the voices in `film/tl.py`. Picture and sound both read it, so every touch is seen and heard at the same moment.

The car is rendered once in all directions, one layer per lamp (display, gauges, hazard lights, interior light, truck, flashlight ...). For every frame the lamps are mixed again in their brightness of that moment. The road, the truck and the man are put behind the glass, rain and wipers are simulated on the windows, and his arms, legs, the steering wheel, the jacket and the phone are rendered separately and laid in front.

`car/` (needs Blender as a Python module: `pip install bpy`)

| file | what it does |
| --- | --- |
| `car6.py`, `lo.py` | loads and cleans the car, new materials, lamps, inside mirror |
| `pano.py`, `merge.py`, `dm.py` | the empty car in all directions, from the driver's seat and turned to the back |
| `body6.py`, `hand6.py`, `jacket.py` | his body in a sweater and jeans, his hands, the jacket as moving cloth |
| `fg6.py` | his arms, hands and legs for every pose (`plan`, `run WORKER WORKERS`) |
| `fgp6.py`, `fillgap.py`, `specks.py` | pictures for looks added later (not needed after a fresh plan); closes dark gaps in the jacket; removes loose specks |
| `winfix.py` | once after `merge.py`: the lower corner of the driver's window mirrored like black polish, now it is clear glass |
| `earchk.py` | lists the pictures in which the phone at his ear can be seen |
| `film/ghost.py` | looks for hands or things that turn see-through between two pictures |
| `near.py` | puts his own shoulder out of focus when he turns to the back seat |
| `poses.py`, `reach.py` | quick look at arms and legs without the car; checks that no hand is further away than its arm is long |
| `fgm6.py` | the empty seat, the dark figure that climbs in, and his gloved hands |
| `sitter6.py`, `mirror6.py` | the one on the back seat, seen in the inside mirror, with the wet road, the trees and the drops on the back window behind him |
| `ext6.py` | the truck beside you, the man at your window |
| `squeeze.py` | stores the finished pictures smaller |
| `man.py`, `run.py`, `truck.py`, `back.py`, `climb.py`, `fig.py`, `rig.py`, `ext.py` | people and truck on the road |

`film/`

| file | what it does |
| --- | --- |
| `tl.py` | the clock of the film, driven by the voices |
| `act.py` | everything Daniel does |
| `ui6.py`, `ui.py`, `scr6.py` | the two car displays: running call, map, seat map, warnings, survey; where the glass of the touchscreen is |
| `alk6.py` | how much extra head movement the rendered arms allow |
| `road6.py`, `out6.py`, `glass6.py` | the road at night, people and truck on it, drops, runs and wipers |
| `film6.py` | puts every frame together (`snap`, `still OUT.jpg T..`, `part FIRST LAST OUT.mp4`) |
| `sched.py`, `join6.sh` | renders the film in pieces, each as soon as its pictures are there (`sched.py 1504 1604 4326 4433`); joins them with the sound |
| `re.sh`, `poster6.py` | renders single pieces again, four at a time; makes the cover |
| `snd6.py` | 3D sound for headphones that turns with his head: `python snd6.py SOUNDS VOICES kemar.npz story.wav` |
| `voice6.py` | how loud each voice is in every frame (moves the bars on the display) |
| `voices.py`, `stt.py`, `subs.py` | voices through the ElevenLabs API, speech check against the script, captions |

`run/`: the second half from 0:51 on (he gets out and the camera runs with him). A real 3D scene with road, forest, truck, car and people, one picture after the other

| file | what it does |
| --- | --- |
| `act7.py`, `act8.py` | the clock: where his eyes are, where he looks, hands, steps, truck, his car, voices, every blow |
| `world.py`, `stage.py`, `car7.py`, `shoe.py`, `hand7.py` | road, trees, the car with open door and broken windshield, shoes, hands |
| `people8.py` | Daniel's body, the truck driver with the nailed post, the dark one |
| `rend8.py`, `plan8.py` | renders the pictures, one layer per kind of light; which pictures are needed (coarse ones first): `FL=$(python plan8.py) python rend8.py 0 1 1 0 fr8 576 1024 4` |
| `comp8.py` | from light to picture: wet air, rain, drops on the glass that work as lenses, wipers, live displays, motion blur, subtitles (`still OUT.jpg PICTURE..`, `part FIRST LAST OUT.mp4`) |
| `gravel.py`, `crx.py`, `crackmap.py` | single stones for the roadside; the web of cracks on the windshield |
| `ghost.py`, `pick.py` | finds the moments in which a filled-in picture would show a hand or a wiper double, so that they are rendered instead |
| `pieces.py` | puts the film together in pieces while the pictures are still being rendered |
| `first8.py` | the join with the first half, while the light of the truck leaves the car |
| `film8.sh` | puts both halves and the sound together (stereo and 5.1) |
| `qa8.py`, `cover8.py` | checks the finished film for missing or repeated pictures; makes the cover |
| `old8.py`, `snd8.py`, `mix8.py`, `join8.py`, `lev8.py` | 3D sound for headphones and for six speakers: every sound hangs on a real point of the scene and is heard from where his eyes are |

`two/`: the new story with the two ghosts (2:54, see `SCRIPT.md`). It uses the scene and the tools of `run/`; everything runs on one clock `F`, the second of the finished film

| file | what it does |
| --- | --- |
| `act9.py` | the clock: truck, steps, the flashes, the car on its springs (the truck shakes it as in the first film: a fine rattle and one soft push; a man's weight comes onto it step by step), three blows, the steel thrown away, the belt, both grabs; his eyes, hands and voices |
| `one9.py`, `bones9.py`, `dress.py` | how the two ghosts move: one slow walk up to the car with the steel dragging behind him, climbing up (hands, boot, push, knees), three blows, the hold, the grab (walk and blows from motion capture) |
| `man.py`, `pose10.py` | a whole human body with real joints and finger bones; finds for every moment the elbow, shoulder and wrist that are comfortable for a real arm, without a jump |
| `coat10.py`, `cloth10.py`, `sim10.py`, `bake10.py` | the raincoats, calculated as cloth over the moving bodies |
| `folds10.py` | the small folds of the wet coat at elbow, wrist, armpit and hood; they grow as the joint bends |
| `people9.py` | bodies, coats, gloves, boots and the steel pipe in the scene; Daniel's hands and sleeves |
| `smooth10.py`, `plim.py`, `touch10.py`, `pen10.py`, `jit.py`, `slip.py`, `clip.py`, `strip.py`, `man6.py` | measure before rendering: does a joint jump, is one bent too far, do the gloves really hold what they hold, does a finger go through a sleeve, does the cloth tremble |
| `see.py`, `view.py`, `look10.py` | quick pictures of the bodies alone, from any side |
| `mov9.py`, `jolt.py` | find movements that jump, jolt or stand still before anything is rendered |
| `crack9.py`, `fx9.py` | the glass: whole after the first blow, then a web over the whole pane, then a torn hole; the pieces in the picture; the spray of the truck |
| `glass10.py`, `glfix.py` | the flight of every piece of glass, calculated: it falls, hits the real surfaces of the car and of the body, bounces, slides and comes to rest |
| `mkwalk.py` | builds his walk from the recording of a real man who stands, sets off and walks slowly with a hanging head; at its own speed, a carrying foot never slides |
| `rend9.py`, `frames9.py`, `sheet9.sh` | renders the pictures, coarse ones first; small trial pictures |
| `end9.py`, `gend.py`, `full3.py`, `dan9.py` | the ending: his way out of the door, the fall, the run, the slip, crawling backwards; what the two ghosts do in that time; his own legs, arms and hands |
| `mrig.py`, `people_legs.py`, `jacket10.py` | bones of the recorded man; his legs in jeans; the jacket |
| `box9.py` | renders the walking man alone, small and quick, for every single picture: his legs are never calculated from neighbouring pictures |
| `comp9.py`, `fin10.py`, `look9.sh`, `z9.py` | from light to picture; the film in pieces, with the join to the opening while he turns his head; trial sheets; close looks |
| `hands10.py` | his fists while he runs: closed, lit softly, and drawn along their swing |
| `go.sh`, `fq.sh`, `film10.sh`, `hard9.py` | render all pictures of a list; finish each piece as soon as its pictures are there; join them with the sound (stereo and 5.1); how hard each blow sounds |
| `auto.sh` | does everything after the preparation alone: pictures, the walking man, the pieces, joining, measuring; can be started again at any time |
| `voices8.py` | records the scenes of the new story as conversations (the voice key is never in the code) |
| `drape.py`, `cover9.py` | hanging folds for the coat of the second man while he stands still; the cover picture |
| `folw.py` | strips that follow the walking man, picture by picture, in the finished film |
| `qa9.py`, `st9.py` | checks the finished video for repeated, missing or jumping pictures; strips of a movement |
| `head9.py`, `tst2.py` | measure before rendering: does he fit through the hole, does the steel stay outside |
| `opt9.py`, `chk9.py`, `lev9.py`, `drop9.py` | film sounds to choose from as listening videos; how each moment sounds, band by band; what covers the falling steel |
| `snd10.py`, `snd10.sh`, `mix10.py`, `mix10.sh`, `g1ev.py`, `mksnd9.py` | the sound: every source on its real place in the scene, in two halves; the mix with the opening, stereo for headphones and 5.1; the ghost's steps and the steel on the road, read from his movement |
| `prof9.py`, `ev9.py`, `lv.py`, `look_s.py` | loudness second by second and sound by sound; where the hits are in a recording; the sound as a picture |

The voice takes, the library sounds, the 3D models and the rendered layers are not in the repository. No key is stored in the code.

## Credits

Walk and blows of the ghosts: the data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. The body under the coats comes from MakeHuman (CC0).

These models are free to use, also commercially, as long as the authors are named (CC BY 4.0). Changed: posed, simplified, new materials. **Put these lines in the video description:**

- "Volvo S90 Recharge (Free)" by lazercar, sketchfab.com/3d-models/9462b07c10244fd4a28d86846dc9e3a9
- "Hoodie and Jeans" by lizhiqiang, sketchfab.com/3d-models/4fc7bc06a5b94568b1923268f4a6e825
- "hands animation" by hugo colauto, sketchfab.com/3d-models/9f63e924253b4179adb79b117a26d385
- "Hoodie" by Virtual Pandora, sketchfab.com/3d-models/97611a53e3b846f69e0655b210f72b2f
- "Male Body" by Alexander Antipov, sketchfab.com/3d-models/15a422001834483c9750ce6117d59cc1
- "Semi-Truck Lowpoly Model" by Syed.Irfan, sketchfab.com/3d-models/8d333a52ca6b4afbaba8002d236c5ef0
- "Grass patches" by DJMaesen, sketchfab.com/3d-models/6952780b80594a31aab2dedf7249a47a
- "sneakers" by abazibiz, sketchfab.com/3d-models/689c29ec3a8a4f44b32f616bcb97cfaa
- "Bat W Rusty Nails" by cjsavage56, sketchfab.com/3d-models/289a9b11168549b6a69f367ff3c5d380

Road photo: [Small Rural Road 02](https://polyhaven.com/a/small_rural_road_02), Poly Haven, CC0 (no credit needed).
