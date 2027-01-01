"""Writes fmt-types-180, "6 ways you can break your arm, from the shoulder to the wrist", into banks/types/break_arm.json.

The arm sequel of the broken-leg videos (fmt-types-33; its part 2, fmt-types-136, hit on Dec 21 with 11K views), in
the same mold (titled "6 ways", not "every way": the blind check noted forearm shaft breaks are left out): a break on frame 1, the big title from frame 0, a change every 2-3 s. None of its six breaks repeats
the wrist (fmt-types-19: Colles, Smith, scaphoid, chauffeur, buckle, hamate), the causes video (fmt-types-05:
nightstick) or the elbow (fmt-types-32: radial head). Three of them (supracondylar, Monteggia, Galeazzi) are named
fractures nursing, PT and pre-med students get tested on, and the video ends on the Monteggia/Galeazzi pair.
The shots use the atlas arm (model "forearm": humerus, radius, ulna, hand; model "shoulder" for the top of the humerus).

    python scripts/break_arm_bank.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import BANK, CREDIT, ty  # noqa: E402

HUM, RAD, ULN = "Humerus.r", "Radius.r", "Ulna.r"
ARM = json.loads((Path(__file__).resolve().parent.parent / "assets" / "models" / "parts.json").read_text())["forearm"]
HAND = [p for p in ARM if p not in (HUM, RAD, ULN)]
BELOW_ELBOW = [RAD, ULN] + HAND


def at(part, f, snap=True):
    return {"part": part, "at": f} if snap else {"part": part, "at": f, "snap": False}


def brk(part, f, normal, seed, groups=None, gap=0.003, chips=18, delay=0.1, jag=0.0016):
    t = {"part": part, "at": at(part, f, snap=False), "normal": normal, "jagged": jag, "seed": seed, "gap": gap,
         "delay": delay, "chips": chips}
    return {**t, "groups": groups} if groups else t


def hold(t0, pose):
    """Keys: still until t0, then into the pose by t0 + 0.14 s, held."""
    return [[0, 0, 0, 0], [t0, 0, 0, 0], [t0 + 0.14] + pose, [1.8] + pose]


# 1. The top of the humerus (surgical neck), on the shoulder model: the shaft drops and tilts a little below the ball.
# The pointer sits on the front of the bone just above the break (at the break itself it hung in the gap).
TOP = {
    "model": "shoulder", "parts": ["Clavicle.r", "Scapula.r", HUM], "orient": [0, 0, 0],
    "frame": [[-0.26, -0.06, 1.2], [-0.05, 0.12, 1.45]],
    "moves": [{"parts": [], "pivot": at(HUM, [0.5, 0.5, 0.83], snap=False), "keys": hold(0.1, [0, 6, 0, 0, 0, -0.003])}],
    "tears": [brk(HUM, [0.5, 0.5, 0.83], [0.2, 0, 1], 11, groups=[0, 1], chips=20)],
    "impacts": [0.1], "lit": [HUM], "hurt": [HUM],
    "pin": at(HUM, [0.572, 0.263, 0.855]), "focus": at(HUM, [0.5, 0.5, 0.84], snap=False), "zoom": 0.5, "chart_t": 1.0}

# 2. The humerus shaft, seen from behind: it snaps mid-shaft and the radial nerve, drawn as a band down the back of
# the bone (its groove runs from high on the inner side to low on the outer side), turns red.
# The pointer sits on bare bone just above the break, beside the nerve (it used to land on the nerve).
SHAFT = {
    "model": "forearm", "parts": ARM, "orient": [0, 0, 180],
    "frame": [[-0.3, -0.06, 0.98], [-0.12, 0.08, 1.42]],
    "moves": [{"parts": BELOW_ELBOW, "pivot": at(HUM, [0.5, 0.5, 0.5], snap=False),
               "keys": hold(0.1, [0, 12, 0, 0, 0, 0])}],
    "tears": [brk(HUM, [0.5, 0.5, 0.5], [0.15, 0.1, 1], 21, groups=[0, 1], gap=0.006, chips=26, jag=0.0024)],
    # Two straps, about 6 mm off the back of the bone (measured slices of the atlas humerus): high on the inner side
    # down to the break, then across it to the outer side below, so the lower strap stretches with the moving half.
    "bands": [{"name": "Radial nerve", "from": {"xyz": [-0.181, 0.043, 1.31]}, "to": {"xyz": [-0.2, 0.0505, 1.256]},
               "width": 0.008, "thick": 0.005},
              {"name": "Radial nerve, lower", "from": {"xyz": [-0.2, 0.0505, 1.256]},
               "to": {"xyz": [-0.225, 0.0475, 1.18], "group": 1}, "width": 0.008, "thick": 0.005}],
    "impacts": [0.1], "lit": ["Radial nerve", "Radial nerve, lower"], "hurt": [HUM], "pulse": 1.0,
    "pin": at(HUM, [0.375, 0.743, 0.533]), "focus": at(HUM, [0.5, 0.5, 0.5], snap=False), "zoom": 0.6, "chart_t": 1.0}

# 3. Supracondylar: the humerus snaps just above the elbow and the elbow end shifts back (the usual kind), side view.
SUPRA = {
    "model": "forearm", "parts": ARM, "orient": [0, 0, 90],
    "frame": [[-0.31, -0.08, 0.95], [-0.15, 0.08, 1.25]],
    "moves": [{"parts": BELOW_ELBOW, "pivot": at(HUM, [0.5, 0.5, 0.14], snap=False),
               "keys": hold(0.1, [8, 0, 0, 0, 0.005, 0])}],
    "tears": [brk(HUM, [0.5, 0.5, 0.14], [0, -0.3, 1], 31, groups=[0, 1], chips=20)],
    "impacts": [0.1], "lit": [HUM], "hurt": [HUM],
    "pin": at(HUM, [0.0, 0.5, 0.2]), "focus": at(HUM, [0.5, 0.5, 0.12], snap=False), "zoom": 0.45, "chart_t": 1.0}

# 4. Olecranon: a fall onto the point of the elbow (an arrow from behind) cracks the tip of the ulna off, and the
# triceps tendon (a lit strap) pulls the piece up. Seen from behind and outside (muted test: a side view with a lower
# break read as a Monteggia).
OLEC = {
    "model": "forearm", "parts": ARM, "orient": [0, 0, 140],
    "frame": [[-0.31, -0.08, 0.95], [-0.15, 0.08, 1.25]],
    "moves": [{"parts": [], "pivot": at(ULN, [0.5, 0.5, 0.95], snap=False),
               "keys": hold(0.12, [0, 0, 0, 0, 0.002, 0.011])}],
    "tears": [brk(ULN, [0.5, 0.5, 0.95], [0, 0.6, 1], 41, groups=[1, 0], chips=14, delay=0.12)],
    # the triceps tendon, from the back of the humerus down to the tip: it rides the tip as it pulls it up
    "bands": [{"name": "Triceps tendon", "from": at(HUM, [0.5, 1.0, 0.42]),
               "to": {"part": ULN, "at": [0.5, 1.0, 1.0], "group": 1}, "width": 0.014, "thick": 0.004}],
    "arrows": [{"name": "fall", "to": at(ULN, [0.5, 1.0, 0.97]), "dir": [0, -1, 0], "len": 0.06, "r": 0.005,
                "at": [0.1]}],
    "impacts": [0.12], "lit": ["Triceps tendon"], "hurt": [ULN],
    "pin": at(ULN, [0.628, 0.961, 0.949]), "focus": at(ULN, [0.5, 0.5, 0.95], snap=False), "zoom": 0.42, "chart_t": 1.0}

# 5. Monteggia: the ulna breaks high, and the head of the radius slips forward out of the elbow (the radius turns
# about its wrist end, so its head moves to the front).
# The pointer sits on the ulna just above its break: the ulna is the broken bone (it used to be on the radius).
MONT = {
    "model": "forearm", "parts": ARM, "orient": [0, 0, 90],
    "frame": [[-0.31, -0.08, 0.88], [-0.15, 0.08, 1.2]],
    "moves": [{"parts": [RAD], "pivot": at(RAD, [0.5, 0.5, 0.04], snap=False), "keys": hold(0.1, [7, 0, 0])}],
    "tears": [brk(ULN, [0.5, 0.5, 0.7], [0, 0.2, 1], 51, chips=18)],
    "impacts": [0.1], "lit": [ULN, RAD], "hurt": [ULN, RAD],
    "pin": at(ULN, [0.406, 0.741, 0.73]), "focus": at(ULN, [0.5, 0.5, 0.8], snap=False), "zoom": 0.5, "chart_t": 1.0}

# 6. Galeazzi: the radius breaks low, and its wrist end (with the hand) shifts up and toward the thumb side, while the
# end of the ulna swings the other way (the whole ulna turns a few degrees about its elbow end): the joint between the
# two bones at the wrist opens into a gap. Front view.
GAL = {
    "model": "forearm", "parts": ARM, "orient": [0, 0, 0],
    "frame": [[-0.33, -0.08, 0.7], [-0.18, 0.08, 1.02]],  # the wrist mid-screen, above the captions
    "moves": [{"parts": HAND, "pivot": at(RAD, [0.5, 0.5, 0.3], snap=False),
               "keys": hold(0.1, [0, -12, 0, -0.008, 0, 0.009])},
              {"parts": [ULN], "pivot": at(ULN, [0.5, 0.5, 0.95], snap=False), "keys": hold(0.2, [0, -5, 0])}],
    "tears": [brk(RAD, [0.5, 0.5, 0.3], [0, 0, -1], 61, groups=[1, 0], chips=18)],
    "impacts": [0.1], "lit": [RAD, ULN], "hurt": [RAD],
    "pin": at(RAD, [0.0, 0.5, 0.3]), "focus": at(ULN, [0.5, 0.5, 0.05], snap=False), "zoom": 0.6, "chart_t": 1.0}

# The hook's four flashes (Dec 31, Main's review): each break sits between the title and the captions (its shot lowered,
# the wrist's also shown smaller, since its break was under the title), and frame 0 is a bone already broken and red
# (the red ramps in 0.05-0.35 s after the event).
for _s, _z, _d in ((SUPRA, 1.1, 0.09), (SHAFT, 1.0, 0.04), (OLEC, 1.05, 0.04), (GAL, 1.8, 0.11)):
    _s.update(flash_zoom=_z, flash_drop=_d)
SUPRA["flash_window"] = [0.4, 0.9]

# The shaft's step (same review: "hardly moves for 8 s"): one framing of the whole upper arm, then, on "Your radial nerve
# wraps around the bone right here", the camera moves in on the break while the arm turns, so the nerve is seen going
# round the bone; it keeps drifting in on the last line. (Turned the other way, the ring slid to the edge of the bone; past
# about -15 degrees the top of the nerve left it. Seconds after the snap, from the voice: that line runs 4.3-6.8.)
SHAFT["steady_cam"] = {"zoom": 0.9, "focus": at(HUM, [0.5, 0.5, 0.5], snap=False), "turn": 5, "push": [
    {"t": [0.4, 4.1], "zoom": 0.68, "turn": 0},
    {"t": [4.1, 6.3], "zoom": 0.42, "turn": -11},
    {"t": [6.3, 9.2], "zoom": 0.36, "turn": -13}]}

SUPRA_SAY = "[Supracondylar](sˌuːpɹəkˈɑːndɪlɚ)"
OLEC_SAY = "[Olecranon](oʊlˈɛkɹənˌɑːn)"
MONT_SAY = "[Monteggia](mɑːntˈɛdʒiə)"
GAL_SAY = "[Galeazzi](ɡˌæliˈɑːtsi)"
TYPES = [
    ty("top", "TOP OF HUMERUS", ["Top of humerus", "a fall, older adults"], "snap",
       ["Top of your humerus, the upper arm bone.", "Fall onto your arm when you're older,",
        "and it can break just below the ball of your shoulder.",
        "It's one of the most common breaks in older adults."], TOP),
    ty("shaft", "HUMERUS SHAFT", ["Humerus shaft", "the wrist can droop"], "snap",
       ["Humerus shaft. A hard hit or a bad fall can snap the middle of the bone.",
        "Your radial nerve wraps around the bone right here,", "so a break can leave your wrist drooping."], SHAFT)
    | {"label_place": [[542, 375], 1]},  # beside the bone (placed by the step's first frames, the name covered the break
    # once the camera moved in: Dec 31's render)
    ty("supra", "SUPRACONDYLAR", ["Supracondylar", "kids, above the elbow"], "snap",
       [f"{SUPRA_SAY} fracture. A kid falls onto an outstretched hand,",
        "and the humerus snaps just above the elbow.", "It's the most common elbow break in children."], SUPRA),
    ty("olecranon", "OLECRANON", ["Olecranon", "a fall on the elbow"], "snap",
       [f"{OLEC_SAY} fracture. Land right on the point of your elbow,",
        "and that bony tip of your ulna cracks off.", "Your triceps can pull the piece away."], OLEC),
    ty("monteggia", "MONTEGGIA", ["Monteggia", "ulna breaks"], "snap",
       [f"{MONT_SAY} fracture. The ulna breaks,",
        "and the top of your radius pops out of place at the elbow."], MONT),
    ty("galeazzi", "GALEAZZI", ["Galeazzi", "radius breaks"], "snap",
       [f"{GAL_SAY} fracture. The reverse. Your radius breaks,",
        "and the joint between your two forearm bones comes apart at the wrist.",
        f"To remember it: {GAL_SAY}, a broken radius. {MONT_SAY}, a broken ulna."], GAL),
]

ITEM = {
    "id": "fmt-types-180", "scene": "parts",
    "for": "Everyone who broke an arm as a kid or has a kid who might (the supracondylar break is the classic "
           "monkey-bars injury), people with an older parent (the top of the humerus breaks in a fall), and nursing, "
           "PT, EMT and pre-med students (supracondylar, olecranon, Monteggia and Galeazzi are named fractures they get "
           "tested on, and the last line is the Monteggia/Galeazzi memory trick). They send it to the friend who broke "
           "their arm as a kid ('which one was yours?', a tease that starts a story) and students send it to a "
           "classmate before the musculoskeletal exam.",
    "goal": "reach", "sports": False,
    "title": "6 ways you can break your arm, from the shoulder to the wrist",
    "question": "6 ways people break their arm. Which one have you had?",
    "hook": "6 ways you can break your arm. Two of them are mirror images.",
    "hook_title": "6 WAYS YOU CAN BREAK YOUR ARM",
    "intro": "Here are 6, from the shoulder down.",
    "flash": ["supra", "shaft", "olecranon", "galeazzi"], "flash_seconds": 2.0, "flash_close": True,
    "flash_hit": "snap", "hook_marks": False,  # (Dec 31, Main's review: the small names showed behind the title)
    "types": TYPES,
    "outro": ["Arm at an odd angle, bone through skin, or a numb, cold hand? Go to the ER.", "Which one have *you* had?",
              "Send this to the friend who broke their arm as a kid."],
    "grid_title": "WAYS TO BREAK YOUR ARM",
    "why": "Proximal humerus fracture: most common in older adults, usually from a fall; the surgical neck, just below "
           "the humeral head, is the most frequently fractured site (StatPearls). Humeral shaft fracture: from a direct "
           "blow or a fall; the radial nerve runs in the spiral groove around the middle of the humerus, and radial "
           "nerve palsy (wrist drop) is seen in about 2-17% of these fractures (StatPearls). Supracondylar humerus "
           "fracture: a break of the distal humerus just above the elbow, usually from a fall on an outstretched hand; "
           "about 60% of children's elbow fractures, the most common (StatPearls; NCBI Elbow Fractures Overview); "
           "most are extension type, the distal piece moving backward. Olecranon fracture: the bony tip of the ulna at "
           "the back of the elbow, often from a direct fall onto the elbow; the triceps pulls the piece upward "
           "(StatPearls). Monteggia fracture: a fracture of the proximal ulna with dislocation of the radial head "
           "(StatPearls). Galeazzi fracture: a fracture of the radius (mid to distal) with dislocation of the distal "
           "radioulnar joint at the wrist (StatPearls). Memory aid used by students: 'GRUM' - Galeazzi radius, "
           "ulna Monteggia.",
    "hashtags": ["#brokenarm", "#fracture", "#anatomy", "#nursingstudent", "#xray"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/elbow-fractures-in-children/",
                "https://www.orthoinfo.org/en/diseases--conditions/elbow-olecranon-fractures/",
                "https://www.msdmanuals.com/professional/injuries-poisoning/fractures/proximal-humeral-fractures",
                "https://www.msdmanuals.com/professional/injuries-poisoning/fractures/ulnar-and-radial-shaft-fractures",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC5788098",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC7845564",
                "https://www.nhs.uk/conditions/broken-arm-or-wrist/"],
    "credit": CREDIT,
    "send": "Send this to the friend who broke their arm as a kid 💪",
    "music": "ambient-2", "line_gap": 0.32, "type_tail": 0.15, "speed": 1.1,  # fmt-types-136's pace (80.6 s at 1.0)
    "caption_first": "6 ways you can break your arm 💪",
    "caption_second": "From the shoulder to the wrist, plus the trick for telling Monteggia and Galeazzi apart.",
    "youtube_title": "6 ways you can break your arm",
}

if __name__ == "__main__":
    (BANK / "break_arm.json").write_text(json.dumps([ITEM], indent=1, ensure_ascii=False) + "\n")
    print("wrote", ITEM["id"])
