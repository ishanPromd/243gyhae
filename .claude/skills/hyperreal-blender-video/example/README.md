# Example: night corridor, 12 s, one shot
- `motion.py` timing, camera, robot, lamps, blackouts, figure, torch
- `scene.py` geometry, materials, lights, render (`--frames 60,320` for test stills)
- `post.py` mist and phone look, uses the depth pass
- `audio_real.py` mix from recordings (file names listed at its top); `audio.py` is a synthesised fallback
- `render.sh` runs everything and resumes. Its header lists the environment variables.

`PH_DIR` needs: concrete_floor_worn_001 garage_floor white_stucco_02 plastered_wall_04 concrete_wall_006 green_metal_rust.
`PROPS_DIR` is optional: the scanned models in `CREDITS.md`, as GLB files. Without it, hand-built stand-ins are used.
`JP_FONT` is any Japanese .ttf, such as BIZ UDGothic. The recordings are not included.
