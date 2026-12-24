# "I live alone." – a horror clip that happens inside your own phone

`i_live_alone_test.mp4` (38 s, 1080×1920) is one unbroken phone screen recording. No voices, no cuts, no camera filming a fake world:
it is 3:07, an alert says somebody is in your living room, and every new alert is closer to your bed.

Why this form: a screen recording really *is* code, so nothing has to be faked, and a cheap night camera is supposed to look bad.
The man is never shown fully. First only fingers on a door edge (they are there from the first picture, nobody is told), then two eyes, a coat, a back.

| file | what it does |
| --- | --- |
| `tl.py` | when everything happens; picture and sound both read it |
| `hd.py`, `cam.py`, `depth.py` | read the 360° room photo, look into it with a wide home-camera lens, work out how far away everything is |
| `ir.py` | switch the lights off: daylight photo to infrared night picture (light comes from the camera, windows go black) |
| `feeds.py` | what the three cameras see: the man, sensor noise, dust, 12 pictures a second, low-bitrate compression |
| `ui.html`, `shot.js` | the phone: lock screen, alerts, app, pinch zoom, lost connection; one picture per frame |
| `snd.py` | the 3D sound: the room around you, the phone's small speaker, the house, your breath and heart (only after you have seen him) |

## Make it again

Needs `numpy scipy opencv-python OpenEXR onnxruntime`, ffmpeg, node with Playwright, the font Inter, and the files in `CREDITS.md`
(photos in `hd/`, the depth model as `dep/da.onnx`).

    python depth.py                                         # photos -> v_living.npz, v_stairs.npz, v_bed.npz
    for n in living stairs bed; do python feeds.py $n fe; done
    node shot.js fr 0 1140                                  # about 2 minutes; split the range to use more cores
    python snd.py SFX KEMAR.npz w.wav
    ffmpeg -framerate 30 -i fr/%04d.jpg -i w.wav -vf "scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -crf 17 -c:a aac -b:a 256k -t 38 i_live_alone_test.mp4

`python feeds.py --still bed 32.2 33.0` gives quick test pictures. `snd.py` reuses the measured-ears code in `blender/vacuum-3am/`.

The video is computer generated: label it that way when you post it.
