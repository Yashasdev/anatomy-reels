"""Writes fmt-types-186, "What happens inside your shoulder when it pops out", into banks/types/shoulder_pop.json.

The 20:00 reach slot (priority.md, Dec 27, item 2; a sports video: the tackle is the hook, the anatomy is the video).
One anterior shoulder dislocation, step by step, each step its own shot on the real bones, in the normal grey Types
look: the shallow socket and its labrum, the arm caught out to the side and forced back (abduction and external
rotation), the ball levered forward against the front ligaments, the ball popping out the front, the labrum torn off
the front of the socket (Bankart), the dent the socket's edge leaves in the back of the ball (Hill-Sachs), and the
axillary nerve stretched under the ball. None of it repeats fmt-types-18 ("every way you can hurt your shoulder",
one dislocation shot among six injuries) or fmt-types-54 (the sports ranking).

Models: "abduct_mm" (the skeleton torso and right arm; bones only) for the tackle position, "shoulder" (the
right collarbone, shoulder blade, arm bone and the glenoid labrum) for the rest. Body coordinates (z up, -y front,
the right side at -x). The labrum's centre, rim axes and facing were measured in Blender on Dec 29 (shoulder.blend):
centre (-0.1482, 0.0344, 1.3784), facing (-0.845, -0.496, 0.200), up the rim (0.196, 0.061, 0.979), back along
it (-0.498, 0.866, 0.046); the ball's centre is value_b_bank.GH.

    python scripts/shoulder_pop_bank.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from moves_sequels_bank import view  # noqa: E402
from moves_set3_bank import BACK_BONES  # noqa: E402
from samples_dec26_bank import LONG_AXIS, lift  # noqa: E402
from value_b_bank import ARM_FRAME, AC, GH, N, SC, Z, about, at, compact, move, rot, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt, ty  # noqa: E402

HUM, SCAP, CLAV, LAB = "Humerus.r", "Scapula.r", "Clavicle.r", "Glenoid labrum.r"
BONES = [CLAV, SCAP, HUM]
LAB_C = np.array([-0.1482, 0.0344, 1.3784])
UP_RIM, BACK_RIM = np.array([0.196, 0.061, 0.979]), np.array([-0.498, 0.866, 0.046])
FRONT_LOW = LAB_C - 0.012 * UP_RIM - 0.010 * BACK_RIM  # the front-lower rim (the "3 to 6 o'clock" of a right socket)


def nth(i, of=7):
    return f"[{i}/{of}]({['', 'wˈʌn', 'tˈuː', 'θɹˈiː', 'fˈɔːɹ', 'fˈaɪv', 'sˈɪks', 'sˈɛvən'][i]})"


def hit(name, to, d, t=(0.1,), length=0.06):
    return {"name": name, "to": to, "dir": d, "len": length, "r": 0.005, "at": list(t)}


def arm_pose(q):
    """The arm bone (shoulder model, blade still) for a pose {"arm": lifted out in the blade's plane, "back": swung
    backward about the vertical, "out": turned outward about its own long axis, "dx", "dy", "dz": the ball sliding}."""
    r = rot(Z, -q.get("back", 0.0)) @ rot(N, q.get("arm", 0.0)) @ rot(LONG_AXIS, q.get("out", 0.0))
    return about(GH, r, (q.get("dx", 0.0), q.get("dy", 0.0), q.get("dz", 0.0)))


def arm_move(stops):
    return move([HUM], arm_pose, GH, stops, frame=ARM_FRAME)


REST = {}
CAUGHT = {"arm": 80, "back": 25, "out": 55}
LEVER = {**CAUGHT, "dy": -0.004, "dz": -0.002}           # the ball pushed forward against the front of the socket
OUT = {"arm": 20, "out": 25, "dx": 0.019, "dy": -0.027, "dz": -0.021}  # out the front, under the socket's front edge
MID = {"arm": 8, "out": 12, "dx": -0.0101, "dy": -0.0179, "dz": -0.0036}  # out over the front rim: 12 mm off the socket,
# 12 mm forward, 6 mm down (pointer_check: straight from in to out, the ball ran through the labrum)
BALL_OUT = at(arm_pose(OUT), GH)

# 1. The shallow socket: looking into the socket, the ball drops down off it (a little outward, clear of the rim) so
# the shallow dish and its rim, the labrum (lit), show,
# and it stays off for the labrum line (it used to settle back then, under the label's ring: Dec 31).
FACING = np.array([-0.845, -0.496, 0.200])
def off(v):
    return {k: round(float(x), 4) for k, x in zip(("dx", "dy", "dz"), v)}


SIDE = off(0.014 * FACING)                                  # off the socket first, clear of the labrum's rim
APART = off(0.014 * FACING + np.array([0, 0, -0.05]))       # then down
SOCKET = {"model": "shoulder", "parts": [CLAV, SCAP, HUM, LAB], "smooth": [LAB], "orient": view(62, 6),
          "frame": [[-0.24, -0.04, 1.28], [-0.1, 0.09, 1.44]],
          "moves": [arm_move([(0, REST), (0.1, REST), (0.35, SIDE), (0.8, APART), (9.0, APART)])],
          "lit": [LAB], "pulse": 3.4,
          "pin": pt(LAB, [0.5, 0.15, 0.25]), "focus": xyz(LAB_C + np.array([0, 0, -0.012])), "zoom": 0.6, "chart_t": 5.0}

# 2. The tackle position: the whole arm out to the side (the girdle rig of fmt-types-177), then forced backward and
# turned outward by a hit on the forearm from the front.
ELBOW = np.array([-0.235, 0.02, 1.08])
ARM_BONES = [HUM, "Radius.r", "Ulna.r"]


def caught(q):
    g = lift({"arm": q.get("arm", 0.0) * 2 / 3, "up": q.get("arm", 0.0) / 3, "elev": q.get("arm", 0.0) * 0.05,
              "out": q.get("out", 0.0)})
    g["arm"] = about(at(g["arm"], GH), rot(Z, -q.get("back", 0.0))) @ g["arm"]
    return g


T_STOPS = [(0, {}), (0.2, {}), (1.4, {"arm": 85, "out": 20}), (2.6, {"arm": 85, "out": 20}),
           (3.3, {"arm": 85, "back": 30, "out": 60}), (6.0, {"arm": 85, "back": 30, "out": 60})]
NO_SKULL = [b for b in BACK_BONES if "bone" not in b]
TACKLE = {"model": "abduct_mm", "parts": NO_SKULL + [CLAV, SCAP] + ARM_BONES, "orient": view(15, 62),
          "frame": [[-0.46, -0.06, 1.24], [0.02, 0.22, 1.5]],
          "moves": [move([CLAV], lambda q: caught(q)["clav"], SC, T_STOPS),
                    move([SCAP], lambda q: caught(q)["blade"], AC, T_STOPS),
                    move(ARM_BONES, lambda q: caught(q)["arm"], GH, T_STOPS, frame=ARM_FRAME)],
          "arrows": [hit("tackle", pt("Radius.r", [0.5, 0.5, 0.1]), [0, 1, 0], (2.9,), 0.08)],
          "lit": [HUM], "pin": pt(HUM, [0.5, 0.5, 0.9]), "focus": xyz(GH), "zoom": 0.6, "chart_t": 4.0,
          "clear_parts": [CLAV, SCAP] + ARM_BONES}

# 3. The lever: the arm in that position (shoulder model), from the front and below; the ball pushed forward onto
# the front of the socket (an arrow from the ball into the front rim), and the labrum, the rim taking the strain, turns
# red. (A drawn ligament strap was tried here: on this mesh it ran into the arm bone's head in every placement.)
LEVER_SHOW = {"model": "shoulder", "parts": BONES + [LAB], "smooth": [LAB], "orient": view(20, -38),
              "frame": [[-0.22, -0.04, 1.32], [-0.11, 0.07, 1.43]],
              "moves": [arm_move([(0, CAUGHT), (0.6, CAUGHT), (1.6, LEVER), (6.0, LEVER)])],
              "lit": [LAB], "hurt": [LAB], "pulse": 1.6,
              "arrows": [hit("lever", xyz(FRONT_LOW + np.array([0.0, -0.004, 0.0])), [0.3, -0.9, 0.0], (0.6, 1.8), 0.05)],
              "pin": xyz(FRONT_LOW), "focus": xyz((-0.158, 0.022, 1.37)), "zoom": 0.45, "chart_t": 3.0}

# 4. The pop: from the front, the ball slides out of the socket's front and comes to rest in front of it and lower.
POP = {"model": "shoulder", "parts": BONES + [LAB], "smooth": [LAB], "orient": view(80, 8),
       "frame": [[-0.26, -0.06, 1.2], [-0.04, 0.12, 1.45]],
       "moves": [arm_move([(0, REST), (0.1, REST), (0.22, MID), (0.36, OUT), (6.0, OUT)])],
       "impacts": [0.1], "lit": [HUM, LAB], "pin": pt(HUM, [0.9, 0.3, 0.95]), "focus": xyz(BALL_OUT), "zoom": 0.6,
       "chart_t": 1.5}

# 5. Bankart: looking into the socket from the side, the ball out in front (see-through), the labrum's front-lower
# part torn off the rim (fmt-types-18's labral tear, here where a dislocation tears it).
BANKART = {"model": "shoulder", "parts": [SCAP, HUM, LAB], "smooth": [LAB], "orient": view(70, 5),
           "frame": [[-0.2, -0.04, 1.3], [-0.11, 0.09, 1.46]],
           "moves": [arm_move([(0, OUT), (6.0, OUT)])], "ghost": [HUM], "ghost_alpha": 0.25,
           "tears": [{"part": LAB, "at": xyz(LAB_C + 0.55 * (FRONT_LOW - LAB_C)), "normal": [round(float(v), 4) for v in
                      (FRONT_LOW - LAB_C) / np.linalg.norm(FRONT_LOW - LAB_C)], "gap": 0.004, "delay": 0.1}],
           "lit": [LAB], "hurt": [LAB], "pin": xyz(FRONT_LOW), "focus": xyz(LAB_C), "zoom": 0.6,
           "chart_t": 1.5}

# (The pin names the arm bone, so its ring rides with the dent; a bare point stays still while the ball moves.)
# 6. Hill-Sachs: the ball out in front, its back slams into the socket's front edge (a thud) and caves in there (a
# shape-key dent, red), then the ball goes back in and turns so the dent faces the camera, from behind and outside.
DENT_AT = GH + 0.0235 * np.array([-0.55, 0.68, 0.48]) / np.linalg.norm([-0.55, 0.68, 0.48])  # the back-top-outside
HILL = {"model": "shoulder", "parts": BONES, "orient": view(140, -5),
        "frame": [[-0.24, -0.04, 1.28], [-0.1, 0.1, 1.45]],
        "moves": [arm_move([(0, OUT), (0.15, {**OUT, "dy": -0.022}), (0.3, OUT), (1.9, OUT), (2.5, MID), (3.2, {"out": -15}),
                            (6.0, {"out": -15})])],
        "organ": {"tissue": {p: "bone" for p in BONES}, "notes": [],
                  "swell": [{"part": HUM, "by": -0.004, "near": [round(float(v), 4) for v in DENT_AT], "radius": 0.009,
                             "keys": [[0, 0], [0.25, 0], [0.4, 1], [60, 1]]}],
                  "regions": [{"parts": [HUM], "seeds": [{"xyz": [round(float(v), 4) for v in DENT_AT]}],
                               "keys": [[-30, 0.0], [0.25, 0.0], [0.6, 0.009], [300, 0.009]], "dead": [0.75, 0.06, 0.04],
                               "soft": 0.002}]},
        "impacts": [0.3], "pin": {"part": HUM, **xyz(DENT_AT)}, "focus": xyz(GH), "zoom": 0.5, "chart_t": 3.6}

# 7. The axillary nerve: from behind and below, the nerve drawn running under the ball and round the back of the
# arm bone's neck; as the ball drops out the front again it is pulled tight under it and turns red.
NERVE_FROM = xyz((-0.122, 0.03, 1.332))
NERVE_UNDER = {"xyz": [-0.16, 0.03, 1.336], "group": 1}    # (rest) just under the ball
NERVE_BACK = {"xyz": [-0.192, 0.05, 1.322], "group": 1}    # (rest) round the back of the arm bone's neck
NERVE = {"model": "shoulder", "parts": BONES + [LAB], "smooth": [LAB], "orient": view(150, -18),
         "frame": [[-0.23, -0.02, 1.26], [-0.1, 0.1, 1.42]],
         "moves": [arm_move([(0, REST), (0.8, REST), (0.95, MID), (1.15, OUT), (6.0, OUT)])],
         "bands": [{"name": "Axillary nerve", "from": NERVE_FROM, "to": NERVE_UNDER, "width": 0.0055, "thick": 0.0055,
                    "kind": "nerve"},
                   {"name": "Axillary nerve 2", "from": NERVE_UNDER, "to": NERVE_BACK, "width": 0.0055, "thick": 0.0055,
                    "kind": "nerve"}],
         "lit": ["Axillary nerve", "Axillary nerve 2"], "hurt": ["Axillary nerve", "Axillary nerve 2"], "pulse": 1.2,
         "pin": NERVE_UNDER, "focus": xyz(GH + np.array([0.01, 0.01, -0.035])), "zoom": 0.6, "chart_t": 2.5}

PH_LAB = "[labrum](lˈeɪbɹəm)"
TYPES = [
    ty("socket", "1/7 THE SOCKET", ["Shallow socket", "the labrum deepens it"], "none",
       [f"{nth(1)}, your shoulder is a big ball on a small, shallow socket.",
        f"A rim of cartilage, the {PH_LAB}, makes the socket deeper."], SOCKET),
    ty("tackle", "2/7 ARM BACK", ["Arm caught", "out to the side, back"], "thud",
       [f"{nth(2)}, in a tackle, your arm gets caught out to the side,", "then forced back and twisted out."], TACKLE),
    ty("lever", "3/7 LEVERED", ["Levered forward", "front rim strained"], "none",
       [f"{nth(3)}, that levers the ball forward, against the front of the socket.",
        "The rim at the front takes the strain."], LEVER_SHOW),
    ty("pop", "4/7 BALL POPS OUT", ["Ball pops out", "most go forward"], "pop",
       [f"{nth(4)}, the ball pops out the front of the socket.",
        "The vast majority of shoulder dislocations go forward like this."], POP),
    ty("bankart", "5/7 BANKART", ["Bankart lesion", "labrum ripped off"], "pop",
       [f"{nth(5)}, on the way out, it can rip the {PH_LAB} off the front of the socket.",
        "That's called a [Bankart](bˈæŋk ˌɑːɹt) lesion."], BANKART),
    ty("hillsachs", "6/7 HILL-SACHS", ["Hill-Sachs", "a dent in the ball"], "thud",
       [f"{nth(6)}, the back of the ball slams into the socket's edge.",
        "It can leave a dent, called a [Hill-Sachs](hˈɪl sˈæks) lesion."], HILL),
    ty("nerve", "7/7 AXILLARY NERVE", ["Axillary nerve", "can get stretched"], "none",
       [f"{nth(7)}. The [axillary](ˈæksɪlɛɹi) nerve, just under the ball, can get stretched.",
        "That can leave a numb patch on the outside of your shoulder."], NERVE),
]

ITEM = {
    "id": "fmt-types-186", "scene": "parts",
    "for": "Athletes in contact and overhead sports (football, rugby, wrestling, hockey, basketball) and anyone who's "
           "had a shoulder pop out or watched it happen, plus PT, nursing, EMT and pre-med students (Bankart and "
           "Hill-Sachs lesions and the axillary nerve are what they get tested on after a dislocation). They send it "
           "to the teammate whose shoulder has popped out before, or to the friend who says they'd just pop it back "
           "in themselves (a tease that protects: the video says not to force it), and students send it to a "
           "classmate before the shoulder exam.",
    "goal": "reach", "sports": True,
    "title": "What happens inside your shoulder when it pops out, in 7 steps",
    "question": "Has your shoulder ever popped out? What were you doing?",
    "hook": "Your shoulder pops out in a tackle. Here's what happens inside.",
    "hook_title": "WHAT HAPPENS WHEN YOUR SHOULDER POPS OUT",
    "intro": "Here it is, in 7 steps.",
    "flash": ["pop", "bankart", "tackle", "hillsachs"], "flash_seconds": 2.0, "flash_close": True,
    "flash_hit": "pop", "hook_marks": False,
    "types": TYPES,
    "outro": ["If the torn tissue heals loose, it can pop out again.", "That's more likely the younger you are.",
              "If your shoulder pops out, don't force it back in. Get to an ER.",
              "Send this to the friend who thinks they can pop it back in."],
    "grid_title": "WHEN YOUR SHOULDER POPS OUT", "grid_title_clear_mark": True,
    "why": "The glenohumeral joint: a large humeral head on a small, shallow glenoid; the glenoid labrum, a fibrocartilage "
           "rim, deepens the socket (TeachMeAnatomy 'The Shoulder Joint'). Anterior dislocation: about 95% of shoulder "
           "dislocations, from abduction, extension and external rotation of the arm (a tackle, a fall); the humeral head "
           "is levered forward and down, the capsule and the inferior glenohumeral ligament are stretched or torn, and "
           "the head usually ends up under the coracoid (AAOS OrthoInfo 'Dislocated Shoulder'; patient.info 'Shoulder "
           "Dislocation'; Crichton et al., BJSM 2012). Bankart lesion: the front-lower labrum torn off the glenoid rim. "
           "Hill-Sachs lesion: an impaction fracture of the back-outer humeral head where it hits the front rim of the "
           "socket (Sports Med Open 2019 review, PMC6624218). Axillary nerve: the nerve most often injured, by traction; "
           "it runs under the joint and round the surgical neck, and injury can leave numbness over the outer shoulder, "
           "the 'regimental badge' area (Avis and Power, EFORT Open Rev 2018, PMC5890131). Recurrence falls with age at "
           "the first dislocation (Galvin et al., PMC5685954). Don't force it back in: get emergency care (NHS; AAOS).",
    "hashtags": ["#shoulder", "#dislocation", "#anatomy", "#physicaltherapy", "#sportsmedicine"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/dislocated-shoulder/",
                "https://www.nhs.uk/conditions/dislocated-shoulder/",
                "https://teachmeanatomy.info/upper-limb/joints/shoulder/",
                "https://teachmeanatomy.info/upper-limb/nerves/axillary-nerve/",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC6624218",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC5890131",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC5685954"],
    "credit": CREDIT,
    "send": "Send this to the friend who thinks they can pop it back in 🏈",
    "music": "ambient-2", "line_gap": 0.32, "type_tail": 0.15, "speed": 1.1,
    "caption_first": "What happens inside your shoulder when it pops out 🏈",
    "caption_second": "Step by step: the ball levers out the front, and it can tear the labrum, dent the ball and "
                      "stretch a nerve on the way.",
    "youtube_title": "What happens inside your shoulder when it pops out",
}

if __name__ == "__main__":
    (BANK / "shoulder_pop.json").write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print("wrote", ITEM["id"])
