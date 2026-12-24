# Realism recipe

## Light
- Use only sources that exist in the place: tubes, a door ajar, an exit sign, a phone torch.
- Aim for pools and gaps. Turn some lamps off, make one unreliable, let each differ in colour and level. Identical lamps look copied.
- Backlight a figure or object against a farther lamp. A silhouette hides modelling limits.
- One cool family plus one small warm source and one saturated accent (red alarm, green sign) is enough.
- Wet floor: patches of standing water at roughness about 0.05 with the bump removed, damp areas around them, dry worn floor elsewhere.
- Blackouts need a re-strike: false start, dark, then up. Exposure should lag, not follow instantly.
- A phone torch switched on late reveals a subject naturally. It is flat and falls off fast, which is why it looks real.

## Surfaces
Scan times placed wear:
- **Scan** (colour as a brightness ratio around 1, roughness, height as bump) gives pores, scratches and stipple. Cross-fade two rotated, rescaled copies so tiles don't repeat.
- **Placed wear** needs a cause: polished walking line, dirt where floor meets wall, streaks that start at a joint and taper, rust at edges, hand marks near handles.
- Never one cloudy noise on everything: it is the clearest CG sign.
- Keep ordinary paint a little desaturated and never pure white (about 0.6-0.7 reflectance) or pure black.

## Objects
- Everything touches something: contact shadow, damp ring, skirting, bracket. Floating is noticed quickly.
- Scanned props beat hand-built ones close to camera. A clean prop needs dust and scuffs fixed to the object, not to the world.
- Break repetition in windows, lamps, doors. Backgrounds need parallax (real depth in front of a flat facade).
- Add small evidence of people: shoes, notices, a parcel, a bike in the wrong place.

## Camera
- Phone main lens, about 26-28 mm equivalent on the long side, hand height 1.45-1.5 m.
- Each heel strike starts a damped ring in pitch, yaw and roll. Vary time and force; soften the onset, as stabilisation does.
- Add slow drift and a faint fast tremor. For a new aim, use an underdamped spring: late, overshoot, correct.
- Motion blur (shutter about 0.8 of a frame at night) and some rolling shutter.
- One brief focus hunt after a big change in distance.

## Mist
Do it after the render, from the depth pass: march each pixel's ray, scatter light from the same lamps with 1/r^2, use drifting 3D noise for density, thicker near the floor. No render noise, and tunable in minutes. Use clear gaps between wisps; an even veil only looks grey. See `mist()` in `example/post.py`.

## A figure or ghost
- Distance, backlight, hair over the face, long plain cloth, nothing explained. Movement only while lights are out.
- Hair hangs plumb even when the head is bowed: undo the head's rotation for the lower strands.
- Hide the feet in mist. Test it lit and unlit; pale cloth goes black without front light.

## Phone processing, in this order
highlight spread at sensor size -> resize -> mist -> lagging exposure -> bloom, faint streak and lens ghost mirrored through the centre -> vignette -> noise in linear light, stronger in shadow -> temporal smear on still areas -> chroma blur -> light sharpening, none around highlights -> tone curve with real blacks -> two generations of H.264.

## If there is more time or a GPU, in order of gain
1. Render at 1080x1920 instead of enlarging.
2. 2k-4k scans within 2 m of the camera.
3. More samples, and denoising that uses neighbouring frames.
4. A captured human scan and simulated cloth for any figure closer than 4 m.
5. Moisture: drips, condensation on metal, breath in cold air.
6. Real phone footage of a similar place as reference for noise, colour and shake.
