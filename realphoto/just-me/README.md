# "Just Me" – next film (script and look test)

- `SCRIPT.md`: the whole script and every voice line
- `look_test.jpg`: three moments of the film: the opening, the light on the road, the man at the hood
- `plate.py`: a real road photo by day -> materials and distances (`plate.npz`)
- `night.py`: the same road at night: headlights, hazard lights, rain on the windshield, wiper, flashlight, the man

Needs `numpy scipy opencv-python pillow`, the font Inter, and the photo [Small Rural Road 02](https://polyhaven.com/a/small_rural_road_02) (Poly Haven, CC0), 8K, saved as `road.png`.

    python plate.py
    python night.py /usr/share/fonts/opentype/inter

Everything seen is computer generated on top of the photo; no real person is shown.
