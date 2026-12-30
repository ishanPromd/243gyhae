# Quality checklist

**Story**
- [ ] One-sentence joke is clear; premise approved with GENERATE
- [ ] Muted test: a viewer can retell it
- [ ] The proof is visible before the twist
- [ ] Differs from recent rows in `history.csv`

**Picture**
- [ ] First and last frame of every shot, contact frames, and both sides of every cut inspected at full size
- [ ] Planted feet drift 1 px or less; held props stay in the palm
- [ ] No reversed joints, clipped limbs, one-frame pops or blank frames
- [ ] Moving parts followed frame by frame until they rest
- [ ] Key details at least 40 px and inside the safe area; checked at 360x640
- [ ] At most one full-frame brightness change per second

**Sound**
- [ ] Every transient within one frame of its cause
- [ ] Quiet gaps preserved; joke survives in mono on a small speaker
- [ ] -16 to -14 LUFS, true peak at or below -1 dBTP after AAC
- [ ] Every asset has a source, licence and status; no raw stock committed

**File** (ffprobe)
- [ ] 1080x1920, H.264, yuv420p, 24 fps, exact frame count
- [ ] AAC 48 kHz stereo, same duration, faststart

**Delivery**
- [ ] MP4, contact sheet, source, storyboard, cue sheet, asset log, credits, README
- [ ] New version folder; `history.csv` updated
- [ ] Checks that could not be done are named
