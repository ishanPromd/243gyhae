# Night bridge - a video without Blender

A look test: a phone video made from one real 360-degree night photo instead of a 3D render.

- `view.py` - looks into the panorama like a camera.
- `plate.py` - turns the photo into a plate where every lamp has its own switch (`plate.npz`). The glare of each lamp is a separate layer; the snow is lit by distance from the lamps.
- `clip.py` - lamps, the figure, falling snow in 3D, the hand holding the phone, and the phone look (shared with `blender/vacuum-3am/post.py`). `python clip.py OUT.mp4` or `python clip.py DIR --frames 30,155`.
- `sound.py` - the soundtrack from licensed library sounds (not in this repository).

Get the photo first: `pano/night_bridge_8k.png`, the "Night Bridge" HDRI from Poly Haven (CC0).

Limits: the camera can turn, tilt and shake but not walk far, because there is only one photo. The figure is drawn, so it stays small or dark.

The video is computer generated: label it that way when you post it.
