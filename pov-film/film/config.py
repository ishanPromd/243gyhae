"""Central configuration: paths, shot timing, scene geography and render profiles."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets", "mpfb_cc0")
CACHE = os.path.join(ROOT, "cache")
OUTPUT = os.path.join(ROOT, "output")
BLEND = os.path.join(OUTPUT, "still_on_duty.blend")

FPS = 30
DURATION = 33.0
FRAMES = int(FPS * DURATION)          # frames are numbered 1..FRAMES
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
FREEZE_Y = -0.64                      # bicycle origin when time stops
SAFE_Y = -2.75                        # bicycle origin after the pull-back
HUT = (-6.30, -5.05)                  # hut centre
LANTERN = (-4.72, -3.72, 2.02)        # hook the keeper's lantern hangs from
WALK = (-1.62, -0.55)                 # she steps off the bicycle toward the lantern (x, y)
BARRIER = (-4.30, -1.95)              # barrier post (boom covers the left lane)

# ------------------------------------------------------------------- vehicles
TRAIN_SPEED = 16.0                    # m/s (58 km/h, rural branch line)
TRAIN_GAP = 5.0                       # metres from rider to nose at the freeze
LOCO_LEN, COACH_LEN, COACHES, COUPLING = 14.0, 15.0, 2, 0.7
BIKE_SPEED = 6.2                      # m/s (22 km/h)

# -------------------------------------------------------------- story beats (s)
T = dict(
    mirror_in=0.35, mirror_hold=0.95, mirror_out=1.95,
    hut_in=5.30, hut_hold=5.85, hut_out=6.75,
    glow=6.2, crows=7.00, horn=7.35, head_turn=7.45, brake=7.65,
    freeze_a=8.20, freeze_b=8.90,
    detach=10.30, hands_in=10.9, hands_out=13.4,
    hand_reveal=16.3, keeper_reveal=17.5, keeper_turn=18.7, keeper_nod=20.2,
    ret=21.00, back=22.00,
    restore_a=22.00, bullet_a=22.50, bullet_b=23.70, restore_b=24.30,
    barrier=27.95, look_left=28.95, walk_a=29.40, walk_b=31.15, lantern_out=31.95, end=33.0,
)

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
HERO = [(20, 54, 2.4), (536, 640, 1.5), (912, 965, 1.6)]
