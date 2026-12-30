# Style

## Look
- Flat cream paper `#EFEFD8`, most of the frame empty. No global yellow or orange grade.
- Thin ink lines with small gaps and tapered ends. No thick cartoon outline, gloss or gradients.
- Main characters have skin the color of the paper; only clothes are colored. Big white eyes, tiny pupils, no detailed nose.
- Far people are flat grey `#646464` with no face. Scenery is grey hairlines.
- One oversized saturated object per film (lilac sheep, red card tower). It carries the hook.
- Big moments: one invented world per film, with its own two or three colors. Never repeat the reference's or an earlier film's.
- Give each film its own palette. Keep it to about five strong colors.

## Camera
Locked shots. About 4-13 shots per film, often 1.5-4 s each. A wide first, then a new angle only for new information: high diagonal, low angle, close face, insert. Return to the opening view after the event so the difference is the joke.

## Safe area (1080x1920)
Keep faces, text and clues inside x 80-918, y 220-1536. In world units that is x 27-306, y 73-512. Key details at least 13 units wide.

## Toolkit guide
World units are 360 x 640. Characters stand on `y`; the boy is about 105 units tall at scale 1.
```python
from reelkit import *
start(1)                                   # clear, reset camera and pen
ground_line(); grey('tall',30,268)         # tall, bag, sit, rider
boy(120,470,E['scared'])                   # calm suspicious shocked scared happy angry defeated scream
boy(120,470,dict(E['scream'],hair=8))      # tweak any expression
girl(200,470,.95,'laugh',arms=2)           # blank laugh scream sad; back=1 from behind
goose(300,470); table(40,240,440)
stripes(352,('#7C5CE0','#C3B4F7','#3B2782')); haha(120,200,1,-12)
blast(180,300,110); bristles(180,300,170,600,46,4,INK,3)
save('p1.png')
```
- Ink world: `dry(x0,y0,x1,y1,width,seed,color)` brush stroke, `splat`, `slash` blade line, `glint`, and `sever(draw_function, slide)` which cuts any drawing along a diagonal and slides the top.
- `shape(points, fill, width)` draws a filled form, `line(points, width)` a pen stroke. A third value of 1 makes a corner sharp.
- `place(x,y,scale)`, `rot(x,y,degrees)` push a transform; always call `off()` after.
- `tube(points, start, end, color)` makes arms, legs and necks. Sharp elbows tangle: draw upper and lower arm as two tubes.
- `B(n)` before each character keeps its lines from flickering between frames.
- Draw a new character as one function with arm paths, mood and head tilt as arguments, so the storyboard drawing becomes the animation rig.

## Mistakes seen before
| Problem | Fix |
|---|---|
| Body cut off flat in a close-up and floating | Move it down until the cut edge leaves the frame |
| Background gap near a hat or moustache looks like eyes | Open the gap or lower the shape |
| Arm stub sticking out of the shoulder | Start the arm inside the body and cover the joint |
| Prop or hand runs out of frame | Move the whole character inward |
| Friends overlap in the escape shot | Give each one a clear outline against empty ground |
| Rocks or letters cover the face | Draw them behind the characters |
