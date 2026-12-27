"""Central configuration: paths, shot timing, scene geography and render profiles."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets", "mpfb_cc0")
CACHE = os.path.join(ROOT, "cache")
OUTPUT = os.path.join(ROOT, "output")
BLEND = os.path.join(OUTPUT, "still_on_duty.blend")

FPS = 30
DURATION = 34.0
FRAMES = int(round(FPS * DURATION))          # frames are numbered 1..FRAMES
SEED = 4117


def f2t(frame):
    return (frame - 1) / FPS


def t2f(t):
    return int(round(t * FPS)) + 1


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
TRAIN_SPEED = 16.0                    # m/s (58 km/h, rural branch line)
TRAIN_GAP = 3.0                       # metres from her to the nose when she is back in her body
LOCO_LEN, COACH_LEN, COACHES, COUPLING = 14.0, 15.0, 2, 0.7
BIKE_SPEED = 6.2                      # m/s (22 km/h)
FLEE_SPEED = 8.4                      # m/s (30 km/h): what fear does to her legs
HOLE = (-1.40, -0.01, 0.075)          # broken deck board: x, y of the front wheel in it, depth

# -------------------------------------------------------------- story beats (s)
T = dict(
    mirror_in=0.35, mirror_hold=0.95, mirror_out=1.75,          # a man with a lantern, far behind
    mirror2_in=2.55, mirror2_hold=3.00, mirror2_out=3.95,       # he is right behind her, reaching
    flee=3.75, mirror3_in=4.62, mirror3_hold=4.95, mirror3_out=5.40,   # she flees; the mirror is empty
    hut_in=5.45, hut_hold=5.90, hut_out=6.45,
    glow=6.2, crows=6.30, brake=6.75, jam=7.60,                 # rails, brakes, the board breaks
    tug1=8.02, horn=8.20, head_turn=8.42, tug2=9.02,            # she looks up early enough to watch it come, still pulling at the bars
    freeze_a=9.62, freeze_b=10.15,
    detach=11.35, hands_in=11.85, hands_out=14.0,
    face=14.95, hand_reveal=16.75, keeper_reveal=17.80, keeper_turn=18.90, keeper_nod=20.25,
    ret=20.95, back=21.90,
    restore_a=21.90, bullet_a=22.20, pull_a=23.05, bullet_b=23.75, pull_b=23.98, restore_b=24.35,
    lamp_lit=26.75, barrier=28.45, look_left=29.55, walk_a=30.05, walk_b=31.85, lantern_out=32.75, end=34.0,
)

# Her heart is the only clock left in the frozen world: on every beat time slips forward a few
# milliseconds and the train jumps closer. (seconds on screen; the last ones fall in bullet time)
BEATS_HELD = [10.85, 11.95, 13.05, 14.10, 15.10, 16.05, 16.95, 17.80, 18.65, 19.45, 20.20, 20.90, 21.50]
BEATS_FEAR = [7.75, 8.15, 8.55, 8.90, 9.22, 9.50, 9.80]
BEATS_BULLET = [22.05, 22.62, 23.10, 23.50, 23.80]
SLIP = 0.0055                          # world seconds per held beat (9 cm of train)

# ------------------------------------------------------------ render profiles
PROFILES = {
    # name:      (w,    h,    samples, adaptive, volume, motion blur)
    "draft":    dict(res=(360, 640), samples=12, adaptive=0.1, volume=True, mb=False),
    "preview":  dict(res=(540, 960), samples=32, adaptive=0.05, volume=True, mb=True),
    "container": dict(res=(540, 960), samples=10, adaptive=0.06, volume=True, mb=True),
    "final":    dict(res=(1080, 1920), samples=256, adaptive=0.01, volume=True, mb=True),
    "master":   dict(res=(1080, 1920), samples=512, adaptive=0.005, volume=True, mb=True),
}

# On the low-sample "container" profile these frames get extra samples (first, last, factor):
# the figure in the mirror and the keeper's close-up carry the story in small detail.
HERO = [(28, 52, 2.0), (86, 119, 2.4), (240, 266, 1.6), (440, 482, 2.0), (536, 632, 1.5), (925, 985, 1.6)]
