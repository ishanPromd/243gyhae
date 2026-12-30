# Animation rules and production setup

## Measured in the references
Encoded at 24 fps, but the picture changed noticeably on only about 51-80% of frames (reels 01: 52%, 04: 51%, 05: 80%). Compression noise and a drifting watermark make these upper bounds; tiny movements fall below the threshold.

| Technique | Evidence |
|---|---|
| Long hold, one small mover | Reel 01 f120-220: nearly frozen while one tiny object rolls |
| Fast wind-up | Reel 01 f1 to f2: arm jumps from low to fully raised |
| Contact, then rebound | Reel 01 f24 smear, f25 contact, f27 blade back up; scene drops a few pixels at contact |
| 3-4 frame dash smear | Reel 05 f95-98, settled pose on f99 |
| 2-frame smear for a switch | Reel 05 f257-258, new pose on f259 |

## Our timing
- Ordinary acting on twos; fast action on ones. Anticipation 4-8 frames, smear 1-2, recoil 3-6, witness reaction 8-16.
- Eyes move 2-4 frames before the head, head 2 before the torso.
- A hold keeps something alive: a blink, a drip, cloth. Freeze completely only to point at a clue.

## Rig
- Vector paths on a joint tree: pelvis > spine (2) > neck > head; clavicle > shoulder > elbow > wrist > hand; hip > knee > ankle > toe.
- Two-bone IK for arms and legs. Limits: elbow and knee 0 to 150 degrees with no reverse bend, wrist +/-70, neck +/-45, spine +/-25 per joint. Bones may stretch 12% on smear frames only.
- **Planted feet:** lock the foot's world position from contact to toe-off. Allowed drift: 1 px at 1080.
- **Held props:** parented to the palm with an explicit grab and release frame, never by eye.
- **Secondary motion:** cap, satchel, cloth on damped springs, stepped at fixed 1/24 s.
- **Falling:** real gravity arcs at the chosen scale, bounce 0.2-0.4. Weight shows in the landing, not in shake.

## Recommended setup
| Part | Choice | Why |
|---|---|---|
| Renderer | HTML Canvas in the installed Chromium, driven by Playwright | Best path, text and compositing support; preview in any browser |
| Fallback | Python + pycairo | Installs cleanly and works here |
| Encode | FFmpeg, libx264 + AAC | Installed and tested for H.264 |
| Audio | Python + NumPy/SciPy at 48 kHz | Sample-accurate placement |

Benchmark on a neutral 1080x1920 line test (72 frames, 4 cores): Canvas 48 ms/frame, pycairo 41 ms/frame, encoding included. That implies well under a minute for 384 simple frames; real scenes will be heavier.

```
episodes/E001/v1/
  timeline.json      single source of truth: shots, poses, cues, in integer frames
  src/               rigs, backgrounds, vfx, camera, drawFrame(frameIndex)
  audio/             cue_sheet.csv, mix script
  storyboard.csv  assets.csv  README.md
  out/               draft, master, contact sheet
```
- `drawFrame(i)` depends only on the frame number and fixed seeds. No network while rendering.
- Audio cues read the same `timeline.json`; one frame is exactly 2,000 samples.
- One command per episode renders, mixes, encodes and validates.
