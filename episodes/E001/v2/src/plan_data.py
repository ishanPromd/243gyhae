"""Builds and validates storyboard.csv, cue_sheet.csv and assets.csv for E001 v2. Usage: python plan_data.py [v2 folder]"""
import csv, os, sys
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
END = 480
SB = [  # start, end, shot, key, action, principle (anticipation / action / impact / recovery), eye target, sound, silence, environment
(0,12,"A","A","Cup already in the air, coffee crown rising. Courier bent over it, gripping the rim, pupils pinned to it","action > impact: cup lands, hops higher","cup","rattle and knee from frame 0","","steam bends; stacked cups chatter; neighbor reads"),
(12,24,"A","","Vibration climbs his arms: fingers, elbows, cheeks, cap, one frame later each. A drop lands on his nose; he goes cross-eyed","follow-through","nose drop","rattle, drop","","guest behind stirs a cup"),
(24,48,"B","B","Hard cut to face behind the huge shaking cup. Teeth rattle, cheeks ripple, brows leave the head, eyes track the cup up and down","squash and stretch on every hit","eyes, then teeth","rattle, dental chatter","","window light trembles on the cup"),
(48,60,"A","","Same wide. He dips (2 frames), then springs upright. Cup drops dead on its saucer","anticipation > action > settle","cup","chair, last clink, STOP","51-60","steam straightens; coffee ring spreads"),
(60,72,"C1","","Floor insert. A napkin is folded like surgery: three crisp folds, pinky raised","small, precise action","napkin","fold","","knee absent: he is kneeling"),
(72,84,"C1","","He slides it under the foot, tests it with one fingertip, pats it like a pet","anticipation > press > soft recovery","napkin wedge","slide, pat","","table foot settles 2 px"),
(84,102,"C","","Back to seat. Sits, chest out, forms a perfect-circle hand sign","weight drop, chair compresses, belly follows","hand sign","chair","92-102","neighbor glances over the book"),
(102,123,"C","C","The cup leaps again. His smile stays while his eyes slowly slide down to it","held pose; only the eyes act","dying smile","rattle returns faster","","dust puffs from the napkin"),
(123,132,"D","","Two-shot. He looks at the cup, at the book, at the cup. Head snaps with 1-frame smears","anticipation","neighbor's book","rattle","","neighbor turns a page"),
(132,144,"D","","He snatches the book. The neighbor's hands stay in reading pose, then turn a page of air","smear > overshoot > settle","empty hands","swish; one air page","","page flutters"),
(144,156,"D","","Book rammed under the foot with his heel; whole body follows","anticipation > stomp > recoil","book","book thud","","cups jump once"),
(156,168,"D","","He sits in slow motion, one inch at a time, cheeks puffed","slow in; held breath","his face","chair creak","158-168","guest stops stirring"),
(168,192,"E","","Cup close-up. It taps to the table edge like a tiny dancer, tips off, hangs one beat","arc, hang, true gravity","cup","rattle, faster","","coffee slides to the low side"),
(192,204,"E","","He catches it one-handed on frame 194. Not a drop lost. He looks into the lens: enough","impact squash > still","his eyes","catch","197-204","all cups slide 2 px"),
(204,216,"F","","Low angle. Parcel ripped open; cold light rises on his face","anticipation: shoulders rise","parcel","parcel tear","","packing paper flies"),
(216,234,"F","","He draws the driver like a sword. Coat and satchel lag behind","drag, overlap, overshoot","driver tip","trigger pulse","","lamp starts to sway"),
(234,252,"G","D","MAXIMUM. Heroic low angle, roaring, driver overhead; room becomes navy burst; neighbor below still reads air","anticipation > held extreme","roaring face","motor swell","","lamps swing; chips fly; guests duck"),
(252,264,"G","","Three bolts, one cut closer each, every hit deforms his whole body","impact, recoil through wrist, elbow, jowl","bolt head","bolt 1, 2, 3","","floorboards bow; cups jump"),
(264,270,"G","","Palm winds up behind his head, 1 smear frame, SLAM on 267. Two-frame silhouette 268-270","anticipation > smear > impact freeze","palm","slam","","dust ring; shelf cups hop"),
(270,282,"H","","Same wide as A. Smoke clears. Table gleams, utterly immovable. He pushes it with his hip: nothing","overlap settles","table","","274-300","dust falls; lamp slows"),
(282,300,"H","","He lowers himself. Cup down. Total stillness. A proud smile grows from one corner","slow settle; smile leads, eyes follow","cup","","274-300","nothing moves: only steam"),
(300,318,"H","","Everything explodes into shaking EXCEPT the table: cups, chairs, lamp, shelf, his cap and jowls","full secondary motion","whole room","rattle at full speed, room joins","","guests lift their cups clear on the beat"),
(318,330,"H","","He hugs the table in terror. The neighbor's eyes slide down. Only the eyes","contrast: panic beside calm","neighbor's eyes","quake","","shelf cup teeters"),
(330,342,"I","","Camera sinks through the tabletop, led by the neighbor's look. Sound goes underwater","motivated move, slow in, slow out","table edge","rattle muffles; bare knee knocks","","bolts pass frame"),
(342,363,"I","E","THE KNEE hammering the underside. Bolts gleam, book and napkin intact. Neighbor leans in sideways, deadpan","thigh compresses on contact; heel lifts, toes planted","knee, then neighbor","knee knocks alone","","cups dance above a still table"),
(363,378,"I","","A brown hand enters and simply presses the knee down. Everything stops on one frame","anticipation: fingers flex > clamp > stillness","hand","clamp, then nothing","365-380","steam rises straight"),
(378,384,"J","","Two-shot. Both hold. He looks at the hand. The neighbor looks at him. One blink each, out of step","held poses","both faces","","365-380",""),
(384,399,"J","","The trapped shake travels: hip, belly, shoulder, jaw. Each part swells as it passes","wave: squash moves through the body","moving bulge","belly wobble, shoulder, teeth","","buttons bounce in order"),
(399,405,"J","","It reaches his head. The cap launches up 60 px, spinning","build > launch","cap","cap pop","","hair stands"),
(405,417,"J","","Without looking, the neighbor's other hand catches the cap and presses it back on. Silence again","action > impact > stillness","hand on cap","pat on cap, then nothing","407-420","dust drifts"),
(417,429,"J","","He exhales. Then the neighbor's sleeve begins to ripple, from hand to elbow to shoulder","wave travels the other way","sleeve ripple","sleeve flutter","407-420","neighbor's collar shivers"),
(429,444,"K","","Same wide as A. The neighbor is hurled into their seat, shaking head to toe, hair escaping. Their cup starts to hop","full-body vibration, echo drawings","neighbor","neighbor's rattle takes over","","their little table shakes; bolted table does not"),
(444,456,"K","","The courier checks his hand: steady. Checks his knee: steady. Takes one perfect sip","tiny actions, complete calm","level coffee","soft sip over rattle","","steam rises straight from his cup only"),
(456,471,"K","F","He notices the neighbor's cup. Kind, helpful smile. The driver rises into frame. The neighbor sees it","anticipation held; neighbor's pupils shrink","driver, then neighbor","trigger pulse, rattle faster","","guest quietly lifts their cup"),
(471,480,"K","","He leans in, motor spins up. Cut mid-anticipation: the next rattle is frame 0 of the loop","anticipation with no release","driver tip","motor cut dead at 479","","lamp frozen mid-swing"),
]
f = 0
for r in SB:
    assert r[0] == f and r[1] > r[0], r; f = r[1]
assert f == END
QUIET = [(51, 60), (92, 102), (158, 168), (197, 204), (274, 300), (365, 380), (407, 420)]

LIC = "https://mixkit.co/license/modal/sfxFree/"
OK = "Speech detector 0% of time above 0.5; no person has listened"
A = {  # title, id, listing, peak ms, use, fallback, note
"S01": ("Hotel restaurant ambience and footsteps", 452, "restaurant", 0, "PRIMARY cafe bed, very low", "S17", "Mean speech probability 0.01, 0% above 0.5: cleanest of 8 candidates. Replaces 453 from v1"),
"S17": ("Small stove extractor fan", 1833, "", 0, "VOICE-FREE replacement bed, low-passed, with an occasional distant cup", "synth room tone", "Mechanical source. Use this if any word is heard in S01. Mean speech probability 0.01"),
"S02": ("Plate over a plate", 2935, "kitchen", 5, "HERO cup rattle, 70 ms, 5 pitch variants", "synth ceramic ping", ""),
"S03": ("Dish placed in a wood table", 2933, "kitchen", 75, "Cup lands or is set down", "Bowl put in table (2934)", ""),
"S04": ("Chair seat wood squeak", 1016, "chair", 115, "Stand and sit", "synth creak", ""),
"S05": ("Quick paper crumple sound", 2996, "paper", 260, "Napkin fold", "synth noise", ""),
"S06": ("Paper slide", 1530, "paper", 355, "Napkin under foot", "synth noise sweep", ""),
"S08": ("Mouth sipping a hot small drink", 153, "glass", 1245, "The one perfect sip", "Soft slurp (3207)", "Quiet file, needs gain"),
"S09": ("Single book paging", 1101, "book", 2050, "Page turn, then an air page", "synth noise", ""),
"S10": ("Paper quick movement", 2380, "paper", 420, "Book snatch", "synth swish", ""),
"S11": ("Wood hard hit", 2182, "wood", 55, "Book stomp, slam, clamp", "Hammer hit on wood (830)", ""),
"S12": ("Paper crumble", 2382, "paper", 310, "Parcel torn open", "synth", ""),
"S13": ("Quick drilling machine hum", 815, "tools", 285, "Trigger, bolts, final motor", "Electrical drill (855)", ""),
"S14": ("Hammer hit on wood", 830, "tools", 110, "Knee under tabletop", "synth knock", ""),
"Y01": ("Synth low thump 55 to 40 Hz, 180 ms", None, "", 0, "Weight under slam and clamp", "", "No clean recorded sub-hit was selected"),
"Y02": ("Synth body wobble: pitch-bent damped tone", None, "", 0, "Tremor travelling through a body", "", "An invented event with no real recording"),
}
C = []
def c(fr, src, layer, g, pan, why, note=""): C.append((fr, src, layer, g, pan, why, note))
c(0, "S01", "bed", -26, 0, "cafe room", "ducks to silence in every marked zone; ends at 479")
# rattle phrases: one phrase = one edited clip whose hits follow the listed knee contacts
PH = [(0, 24, 6, -12, "wide"), (24, 48, 6, -9, "close"), (102, 132, 5, -11, "after napkin"), (168, 192, 4, -10, "after book"), (300, 330, 3, -8, "after bolts"), (330, 363, 3, -16, "low-passed, under the table"), (429, 471, 4, -10, "NEIGHBOR's cup"), (471, 480, 3, -8, "NEIGHBOR's cup, into loop")]
for a, b, step, g, n in PH:
    c(a, "S02", "rattle phrase", g, -30 if "NEIGHBOR" in n else 8, "cup meets saucer", f"{n}; hits every {step} frames {a}-{b}: " + " ".join(map(str, range(a, b, step))))
    if a < 363:
        c(a, "S14", "knee phrase", -30 if a < 330 else -7, 5, "knee meets underside", ("hidden clue; " if a < 330 else "revealed; ") + "same contact frames as the rattle")
for x in [
 (16,"S03",-24,5,"drop lands on nose"),(48,"S04",-13,8,"stands"),(50,"S03",-13,8,"cup drops dead on saucer"),
 (62,"S05",-14,0,"first fold"),(68,"S05",-15,0,"last fold"),(76,"S06",-13,0,"napkin slides in"),(81,"S14",-24,0,"proud pat"),
 (86,"S04",-15,8,"sits"),(125,"S09",-20,-25,"neighbor turns page"),(133,"S10",-11,-12,"book snatched"),(141,"S09",-22,-25,"neighbor turns a page of air"),
 (148,"S11",-10,0,"book stomped in"),(156,"S04",-16,8,"slow sit begins"),(194,"S03",-9,0,"cup caught"),
 (206,"S12",-11,8,"parcel torn"),(220,"S13",-12,5,"trigger pulse"),(236,"S13",-9,0,"motor swell under roar pose"),
 (252,"S13",-7,-8,"bolt 1"),(256,"S13",-6,8,"bolt 2"),(260,"S13",-5,0,"bolt 3"),(267,"S11",-1.5,0,"palm slam"),(267,"Y01",-5,0,"slam weight"),
 (306,"S03",-16,30,"shelf cups join"),(364,"S11",-12,0,"hand clamps knee"),(364,"Y01",-12,0,"clamp weight"),
 (384,"Y02",-16,0,"hip and belly wobble"),(390,"Y02",-15,5,"shoulder wobble, higher"),(395,"S02",-15,5,"teeth chatter"),(400,"Y02",-10,5,"cap pops, highest"),
 (406,"S11",-15,0,"cap pressed down"),(421,"Y02",-15,-20,"tremor crosses into neighbor's arm"),(430,"S04",-14,-28,"neighbor lands in seat"),
 (450,"S08",-10,8,"courier sips"),(459,"S13",-14,8,"friendly trigger pulse"),(471,"S13",-8,0,"motor spins up, cut dead at 479"),
]: c(x[0], x[1], "foley", *x[2:])
C.sort(key=lambda r: r[0])
for r in C:
    assert r[1] in A, r
    assert not any(a <= r[0] < b for a, b in QUIET), ("cue in silence", r)
    assert any(s[0] <= r[0] < s[1] for s in SB)
def out(n, head, rows):
    with open(os.path.join(D, n), "w", newline="") as h:
        w = csv.writer(h); w.writerow(head.split(",")); w.writerows(rows)
out("storyboard.csv", "start,end_exclusive,start_s,shot,keyframe,visible_action,motion_principle,eye_target,sound,silence_frames,environment", [(r[0], r[1], f"{r[0]/24:.3f}", *r[2:]) for r in SB])
rows = []
for fr, s, l, g, p, w, n in C:
    pk = A[s][3]; pre = min(pk, 40, fr * 2000 / 48)
    st = round(fr * 2000 - pre * 48)
    assert not any(a * 2000 < st < (b - 1) * 2000 for a, b in QUIET), (fr, s)
    rows.append((fr, fr * 2000, st, round(pk - pre, 1), l, s, g, p, w, n))
out("cue_sheet.csv", "contact_frame,contact_sample,file_start_sample,head_trim_ms,layer,source_id,gain_db,pan_pct,visible_cause,note", rows)
ar = []
for k, (t, i, pg, pk, u, fb, n) in A.items():
    if i:
        st = OK if k in ("S01", "S17") else "UNVERIFIED BY EAR: decoded and measured only"
        ar.append((k, t, i, f"https://mixkit.co/free-sound-effects/{pg}/" if pg else "", f"https://assets.mixkit.co/active_storage/sfx/{i}/{i}-preview.mp3", "Mixkit Sound Effects Free License", LIC, "allowed inside a larger work", pk, u, "2026-12-30", st, fb, n))
    else:
        ar.append((k, t, "", "", "", "original", "", "allowed", "", u, "2026-12-30", "to be synthesized on GENERATE", fb, n))
out("assets.csv", "id,exact_title,mixkit_id,source_page,preview_url,license,license_url,commercial_social_use,transient_peak_ms,use,date_checked,status,fallback,notes", ar)
print(len(SB), "beats,", len(C), "cues,", len(A), "sources; silence frames", sum(b - a for a, b in QUIET), "unused:", set(A) - {r[1] for r in C})
