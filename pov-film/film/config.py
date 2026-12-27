"""Central configuration: paths, shot timing, scene geography and render profiles."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets", "mpfb_cc0")
CACHE = os.path.join(ROOT, "cache")
OUTPUT = os.path.join(ROOT, "output")
BLEND = os.path.join(OUTPUT, "still_on_duty.blend")

FPS = 30
# The story clock. Zero is an anchor inside the ride; the film opens before it. The approach of the train was
# lengthened by opening earlier, so every second from the stop of time onward kept its number.
START, END = -3.6, 34.0
DURATION = END - START
FRAMES = int(round(FPS * DURATION))          # frames are numbered 1..FRAMES
SEED = 4117


def f2t(frame):
    return START + (frame - 1) / FPS


def t2f(t):
    return int(round((t - START) * FPS)) + 1


# ------------------------------------------------------------------ geography
# Road runs along +Y, railway runs along X and crosses it at y = 0.
# The rider keeps left (x < 0). All units are metres.
LANE_X = -1.40
ROAD_HALF = 3.0
TRACK_GAUGE = 1.435
TRAIN_HALF_W = 1.42
EYE = (0.0, -0.075, 1.63)               # eye position in bicycle space
LEAN_IN = (-0.115, 0.255, -0.215)      # head offset while she checks the mirror
MIRROR = (-0.292, 0.465, 1.205)         # centre of the mirror glass in bicycle space
FREEZE_Y = -0.64                      # bicycle origin when time stops
SAFE_Y = -2.75                        # bicycle origin after the pull-back
HUT = (-6.30, -5.05)                  # hut centre
LANTERN = (-4.72, -3.72, 2.02)        # hook the keeper's lantern hangs from
WALK = (-1.62, -0.55)                 # she steps off the bicycle toward the lantern (x, y)
BARRIER = (-4.30, -1.95)              # barrier post (boom covers the left lane)

# ------------------------------------------------------------------- vehicles
TRAIN_SPEED = 12.0                    # m/s (43 km/h: a rural branch line, and every brake is on)
TRAIN_GAP = 1.9                       # metres from her to the nose when she is back in her body
LOCO_LEN, COACH_LEN, COACHES, COUPLING = 14.0, 15.0, 2, 0.7
BIKE_SPEED = 6.2                      # m/s (22 km/h)
FLEE_SPEED = 8.4                      # m/s (30 km/h): what fear does to her legs
HOLE = (-1.40, -0.01, 0.075)          # broken deck board: x, y of the front wheel in it, depth

# ------------------------------------------- story beats (s on the story clock)
T = dict(
    mirror_in=-3.25, mirror_hold=-2.65, mirror_out=-1.85,       # a man with a lantern, far behind
    mirror2_in=-1.05, mirror2_hold=-0.60, mirror2_out=0.35,     # he is right behind her, reaching
    flee=0.15, mirror3_in=1.02, mirror3_hold=1.35, mirror3_out=1.80,   # she flees; the mirror is empty
    hut_in=1.85, hut_hold=2.30, hut_out=2.85,
    glow=2.60, brake=3.15, jam=4.00,                            # rails, brakes, the board breaks
    horn_far=5.05, look1=5.35, lock=5.75, down1=6.25,           # a train, fifty metres away; it brakes; she fights the wheel
    crows=6.30, horn=6.85, look2=7.15, down2=7.84,              # thirty metres; from here the horn never lets go
    horn_full=8.15, head_turn=8.46,                             # fourteen metres, and nothing left to do but watch
    freeze_a=9.75, freeze_b=9.85,                               # time does not slow down: on one heartbeat it stops dead
    detach=11.35, hands_in=11.85, hands_out=14.0,
    face=14.95, hand_reveal=16.75, keeper_reveal=17.80, keeper_turn=18.90, keeper_nod=20.25,
    ret=20.95, back=21.90,
    restore_a=21.90, bullet_a=22.20, pull_a=23.05, bullet_b=23.75, pull_b=23.98, restore_b=24.35,
    lamp_lit=26.75, barrier=28.45, look_left=29.55, walk_a=30.05, walk_b=31.85, lantern_out=32.75, end=34.0,
)

# Her heart is the only clock left in the frozen world: on every beat time slips forward a few
# milliseconds and the train jumps closer. (seconds on screen; the last ones fall in bullet time)
BEATS_HELD = [10.85, 11.95, 13.05, 14.10, 15.10, 16.05, 16.95, 17.80, 18.65, 19.45, 20.20, 20.90, 21.50]
BEATS_FEAR = [4.15, 4.56, 4.96, 5.35, 5.73, 6.10, 6.46, 6.81, 7.14, 7.46, 7.77, 8.07, 8.36, 8.64, 8.90, 9.14, 9.80]      # the last one stands alone in silence
TUGS = [4.46, 4.96, 6.66, 6.96, 8.27, 9.02]  # she wrenches at the bars; the wheel does not come out
HUSH = (9.28, 9.36)                    # just before the train reaches her all sound falls away but that one beat
BEATS_BULLET = [22.05, 22.62, 23.10, 23.50, 23.80]
SLIP = 0.0045                          # world seconds per held beat (5 cm of train)

# ------------------------------------------------------------ render profiles
PROFILES = {
    # name:      (w,    h,    samples, adaptive, volume, motion blur)
    "draft":    dict(res=(360, 640), samples=12, adaptive=0.1, volume=True, mb=False),
    "preview":  dict(res=(540, 960), samples=32, adaptive=0.05, volume=True, mb=True),
    "container": dict(res=(540, 960), samples=10, adaptive=0.06, volume=True, mb=True),
    "social":   dict(res=(1080, 1920), samples=4, adaptive=0.06, volume=True, mb=True),
    "final":    dict(res=(1080, 1920), samples=256, adaptive=0.01, volume=True, mb=True),
    "master":   dict(res=(1080, 1920), samples=512, adaptive=0.005, volume=True, mb=True),
}

# "social" cleans its noise with the sharper denoiser guide, which keeps pores, wool and wood grain. On the nose of the train,
# seen through lit fog, that guide draws worms into the paint; there the softer one is used (first, last).
FOGGED = [(268, 545), (741, 950)]

# On the low-sample "container" and "social" profiles these frames get extra samples (first, last, factor):
# the figure in the mirror and the keeper's close-up carry the story in small detail.
HERO = [(28, 52, 2.0), (86, 119, 2.4), (240, 256, 1.6), (264, 292, 1.4), (300, 320, 1.6), (548, 590, 2.0), (644, 740, 1.5), (1033, 1093, 1.6)]
