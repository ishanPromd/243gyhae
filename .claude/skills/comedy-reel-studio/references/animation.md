# Animation

## Timing at 24 fps
- Normal acting on twos, fast action on ones. Anticipation 4-8 frames, smear 1-2, recoil 3-6, a friend's reaction 8-16.
- Eyes move 2-4 frames before the head; the head 2 before the body.
- A long hold is the joke, not a mistake. During the still beat, freeze everything except the one clue.
- Contact frame, sound and a 2-4 pixel scene dip happen together.
- Falling things follow gravity and land with weight. Planted feet do not slide.
- Text such as HAHAHA jumps on twos; letters of a shout arrive one per frame.
- Longer shots beat fast cutting: one long wide take lets people follow the action.

## Frame script pattern
```python
# K=2 python anim.py OUT [first last [step]]
from reelkit import *
from concurrent.futures import ProcessPoolExecutor
def shot1(f):
    lift=float(kf(f,(0,0),(18,0),(24,1,ei)))      # keys: frame, value, ease into it
    ground_line(); B(3); boy(120,470,E['calm'])
SHOTS=[(0,shot1),(106,shot2)];END=420
def draw(f):
    a,fn=[s for s in SHOTS if s[0]<=f][-1]; start(1); fn(f); save(f'{OUT}/{f:04d}.png')
```
Render in a process pool with one worker per core. Start with a `K=2` preview; it takes a fraction of the time and shows nearly all mistakes.

## Look before you deliver
1. Contact sheet of the full film, every 4th or 5th frame.
2. Full-size: first and last frame of each shot, each contact frame, the clue, the explosion.
3. Every frame in a row for fast passages.

Ask: does a limb jump, does a prop leave the hand, does a clue land off screen, can the face be read at phone size?
