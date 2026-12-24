# Pitfalls met in real jobs

| Symptom | Cause | Fix |
|---|---|---|
| Floor reflections flicker or change shape | Lamp mesh is hidden from glossy rays or not sampled as a light, so rays hit it by luck | Two meshes per tube: a camera-only one (`emission_sampling='NONE'`), and a simple sampled one that glossy rays can see |
| Solid black strip on a face | Two faces in exactly the same plane | Inset one by a few mm |
| Texture swims on a moving object | World-space coordinates | Use object coordinates from the moving parent |
| Far floor looks like water | Bump too strong at a grazing angle | Cut low-frequency bump first, then its distance |
| Jagged white lamp edges | HDR values enlarged or sharpened after clipping | Spread highlights before resizing, mask sharpening near them |
| Exposure fights a blackout | Auto-exposure too fast | Slow it and clamp its range |
| Everything looks like an HDR sketch | Local contrast and sharpening too high | Reduce both, use one tone curve |
| Render slow, cause unclear | Guessing | Time variants at small size. A plain material override also removes the lights, so it misleads |
| Heavy scans are slow | Every light bounce evaluates them | Mix by Light Path "Is Camera Ray": full material for camera, flat diffuse for bounces. Saved about a third |
| Many emissive triangles are slow | Each is a light | Few-sided emitters, `NONE` on LEDs, signs, windows, facades |
| Depth pass "missing" from EXR | Blender 5 writes multi-part files | Read all `parts`, not only the first |
| OpenCV cannot read EXR | Wheel built without it | Use the `OpenEXR` package |
| Imported GLB far from its spot | Origin not at the base | Place by bounding box after scaling |
| Sound host returns 403 | Session network list | Ask the user to allow the exact host, then fetch the link already issued |
| Post script hangs at the first frame | OpenCV had started threads before the worker processes were forked | `cv2.setNumThreads(0)` before the fork, set it back after |
| A process vanishes without an error | Out of memory: renders, voice models and previews share it | One heavy job type at a time; pause renders (`kill -STOP` / `-CONT`) while voices are made |
| Post step takes longer than expected | Fresh noise and big blurs each frame | Reuse a pool of noise fields with random shifts; blur at quarter size |

Edits by script: assert that each replaced string occurs exactly once, and compile the file before a render.
