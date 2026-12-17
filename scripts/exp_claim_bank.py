"""Writes the "surprising everyday claim, explained" test videos (Dec 16 outlier brief) into banks/types/.

    python scripts/exp_claim_bank.py

The format (notes 5 to 9 in ~/virality-research/anatomy-outliers/notes/): the FIRST sentence is an odd claim about
something everyone has done, spoken in the first second (no title-card pause); then the mechanism shown close up in 3D,
one step per shot; then one plain takeaway. Marked "experiment": "everyday claim".

Dec 17 rewrite (Yashas's review: no step labels, ONE continuous story, the camera keeps moving on the same subject):
each video is now a single type, a "one-shot story" (anatomy/types.py STORY_KEYS): one long shot whose camera follows
"cam" keys, and whose moves, capsule, fluid and bubble ("sacs"), glows ("flares") and sounds are timed to the line
that names them ("L3+0.5": half a second after the type's line 3 starts), with "label": "" (no yellow name: notes
label each thing as the story reaches it) and "end_on_shot" (no closing chart). The hook is the same shot's key moment
("flash_single" with a "flash_window").

fmt-types-105: "Is cracking your knuckles actually bad for you?" Model "forearm" (the atlas hand), the middle
finger's knuckle (the joint between the third metacarpal and its proximal phalanx). Landmarks measured Dec 16 from
the .blend (Blender, under the studio lock): the third finger's knuckle at (-0.2745, -0.0395, 0.771), its far joint
at (-0.2851, -0.0809, 0.7099); the knuckles of the second and fifth fingers at (-0.300, -0.038, 0.768) and
(-0.2384, -0.041, 0.782) (the line across the knuckles). The finger and the metacarpal are drawn apart along the
finger's own length, half each way, so the joint's centre stays put under the camera.

fmt-types-106: "Your funny bone isn't a bone." The ulnar nerve drawn as nine straps (below): the whole arm, then the
elbow's groove, the hit, the tingle running to the little and ring fingers, and the humerus.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK, CREDIT, pt, ty  # noqa: E402

MCP = {"second": [-0.300, -0.038, 0.768], "third": [-0.2745, -0.0395, 0.771], "fourth": [-0.2565, -0.0395, 0.7758],
       "fifth": [-0.2384, -0.041, 0.782]}
DIP3 = [-0.2851, -0.0809, 0.7099]  # the third finger's far joint: the finger's direction from the knuckle
# x: across the knuckles (second to fifth), z: along the finger toward the wrist (its tip joint to its knuckle), as
# fmt-types-05's boxer's axes do from the atlas bones; xyz points so only the finger's own bones need to be on screen
AX = {"x": [{"xyz": MCP["second"]}, {"xyz": MCP["fifth"]}], "z": [{"xyz": DIP3}, {"xyz": MCP["third"]}]}


def ph(kind, finger):
    return f"{kind} phalanx of {finger} finger of hand.r"


def meta(finger):
    return f"{finger.title()} metacarpal bone.r"


FINGER3 = [ph(k, "third") for k in ("Proximal", "Middle", "Distal")]
HAND = ["Capitate bone.r", "Hamate bone.r", "Lunate bone.r", "Pisiform bone.r", "Scaphoid bone.r", "Trapezium bone.r",
        "Trapezoid bone.r", "Triquetrum bone.r"] + [f"{o} metacarpal bone.r" for o in ("First", "Second", "Third", "Fourth", "Fifth")] + \
       [f"{k} phalanx of {f} finger of hand.r" for f in ("first", "second", "third", "fourth", "fifth")
        for k in ("Proximal", "Middle", "Distal") if not (f == "first" and k == "Middle")]


def toward_tip(mm):
    """The point mm millimetres from the third knuckle along the finger (toward its tip), body coordinates."""
    d = [DIP3[i] - MCP["third"][i] for i in range(3)]
    n = math.sqrt(sum(x * x for x in d))
    return [round(MCP["third"][i] + d[i] / n * mm / 1000, 4) for i in range(3)]


RAY = [meta("third")] + FINGER3  # just the middle finger's bones: nothing else in the way of the knuckle
KFRAME = [[-0.295, -0.07, 0.735], [-0.255, -0.01, 0.81]]
ORIENT = [0, 0, -70]  # from the little-finger side: the gap in the knuckle is side-on, as fmt-types-05's boxer shows it
J = toward_tip(2.5)  # the joint's centre: between the metacarpal's head and the finger bone's base
GAP = toward_tip(1.2)  # where the gap opens (the first stills put a bubble at J half inside the finger bone's base)
# the screen's left, in body coordinates, for this view (orient z -70: screen x = Rz(-70) @ body x)
LEFT = [-0.342, -0.940, 0.0]


def beside(p, mm, side=1):
    """A point mm millimetres to the screen's left (side 1) or right (side -1) of p, to pin a note on a sac's rim."""
    return {"xyz": [round(p[i] + side * LEFT[i] * mm / 1000, 4) for i in range(3)]}
HALF = 0.0035  # metres each bone is drawn out of the joint (half the gap; exaggerated so the gap reads)
CREEP = 0.002  # how far each has crept apart when the bubble suddenly forms


def apart(t_from, t_to, a, b, sign):
    """Two keys of a slide along the finger: from a to b (metres of HALF, signed: -1 the finger toward its tip, +1 the
    metacarpal toward the wrist)."""
    return [[t_from, 0, 0, 0, 0, 0, sign * a], [t_to, 0, 0, 0, 0, 0, sign * b]]


def pull_keys(sign, flex=True):
    """The knuckle's whole story for one bone: a little glide (the finger bends and straightens while the fluid is
    named), a slow pull, the sudden snap apart as the bubble forms, held; then, on the doctor's line, let go and
    cracked once more."""
    k = [[0, 0, 0, 0, 0, 0, 0]]
    if flex:  # only the finger bends (about the line across the knuckles)
        k += [["L2+0.3", 0, 0, 0, 0, 0, 0], ["L2+1.2", -14, 0, 0, 0, 0, 0], ["L2+2.2", 0, 0, 0, 0, 0, 0]]
    k += apart("L3+0.5", "E4", 0, CREEP, sign) + apart("L5+0.45", "L5+0.6", CREEP, HALF, sign)
    k += apart("L9+0.3", "L9+1.3", HALF, 0, sign) + apart("L9+1.5", "L9+2.55", 0, CREEP, sign)
    k += apart("L9+2.6", "L9+2.75", CREEP, HALF, sign)
    return k


def stretch(rest, open_):
    """Scale keys for a sac that swells in on the capsule's line and stretches along the finger as the joint opens."""
    return [[0, 0, 0, 0], [rest[0], 0, 0, 0], [rest[1], 1, 1, 1], ["L3+0.5", 1, 1, 1], ["E4", 1, 1, 1 + open_ * 0.6],
            ["L5+0.45", 1, 1, 1 + open_ * 0.6], ["L5+0.6", 0.97, 0.97, 1 + open_], ["L9+0.3", 0.97, 0.97, 1 + open_],
            ["L9+1.3", 1, 1, 1], ["L9+1.5", 1, 1, 1], ["L9+2.55", 1, 1, 1 + open_ * 0.6],
            ["L9+2.75", 0.97, 0.97, 1 + open_]]


AXIS = [{"xyz": DIP3}, {"xyz": MCP["third"]}]  # the sacs' long axis: along the finger
SACS = [
    {"name": "Joint capsule", "at": {"xyz": J}, "axis": AXIS, "size": [0.0105, 0.0105, 0.0125], "kind": "capsule",
     "keys": stretch(["L1+0.2", "L1+1.3"], 0.22)},
    {"name": "Synovial fluid", "at": {"xyz": J}, "axis": AXIS, "size": [0.0088, 0.0088, 0.0100], "kind": "fluid",
     "keys": stretch(["L2+0.1", "L2+1.1"], 0.25)},
    {"name": "Gas bubble", "at": {"xyz": GAP}, "axis": AXIS, "size": [0.0052, 0.0052, 0.0032], "kind": "gas",
     "keys": [[0, 0], ["L5+0.45", 0], ["L5+0.62", 1.25], ["L5+0.9", 1.0], ["L9+0.3", 1.0], ["L9+1.3", 0],
              ["L9+2.6", 0], ["L9+2.77", 1.25], ["L9+3.05", 1.0]],
     "wobble": [["L5+0.6", 0.14], ["L9+2.75", 0.14]]},
]
SEEDS = [[0.0022, 0.0012, 0.0], [-0.0018, 0.0019, 0.0], [0.0004, -0.0024, 0.0]]  # tiny bubbles just before the big one
for i, off in enumerate(SEEDS):
    SACS.append({"name": f"Seed bubble {i + 1}", "at": {"xyz": [round(GAP[j] + off[j], 4) for j in range(3)]},
                 "axis": AXIS, "size": [0.0012] * 3, "kind": "gas",
                 "keys": [[0, 0], [f"L5+{0.2 + 0.06 * i:.2f}", 0], [f"L5+{0.34 + 0.06 * i:.2f}", 1], ["L5+0.58", 0.6],
                          ["L5+0.66", 0]]})


def note(text, when, pin, place, color=(255, 220, 120)):
    """A note; pin [] for one with no leader."""
    return {"text": text, "when": when, "pins": [pin] if pin else [], "place": place, "color": list(color)}


WHITE = (255, 255, 255)
AT_J = {"xyz": J}
GOLD_PLACE, LOW_PLACE = [430, 1095], [520, 1170]
CRACK = {
    "model": "forearm", "parts": RAY, "orient": ORIENT, "frame": KFRAME,
    "moves": [{"parts": FINGER3, "pivot": {"xyz": MCP["third"]}, "axes": AX, "keys": pull_keys(-1)},
              {"parts": [meta("third")], "pivot": {"xyz": MCP["third"]}, "axes": AX, "keys": pull_keys(1, flex=False)}],
    "sacs": SACS, "pin": AT_J, "focus": AT_J, "zoom": 0.42, "chart_t": 1.0,
    "clear_parts": ["Gas bubble"],  # the joint's centre (the bubble's spot) stays above the captions in every frame
    "cam": [[-0.45, 1.1, -20, J], ["L1+1.6", 0.66, -12, J], ["E2", 0.55, -4, J], ["E4", 0.46, 4, J],
            ["L5+0.9", 0.38, 9, J], ["E7", 0.36, 15, J], ["E8", 0.62, 9, J], ["E10", 0.55, -2, J], ["E12", 0.5, -10, J],
            ["END+4", 0.46, -16, J]],
    "sounds": [["L5+0.5", "pop"], ["L9+2.65", "pop"]],
    "flash_window": ["L5+0.1", "L5+1.5"],
    "organ": {"notes": [  # structure notes pin the sac's rim on the left or right, so no leader crosses the bubble;
        # the evidence notes have no pin (they're about people, not a part)
        note("Joint capsule", ["L1+0.9", "E2"], beside(J, 10.5), [300, 1080]),
        note("Synovial fluid", ["L2+0.7", "E3"], beside(J, 8, -1), [690, 1150], WHITE),
        note("Bone ends\npulled apart", ["L3+1.0", "E3+0.3"], pt(ph("Proximal", "third"), [0.5, 0.5, 1.0]), [300, 1080]),
        note("Pressure drops", ["L4", "L5+0.4"], beside(J, 8, -1), [690, 1150]),
        note("Gas bubble", ["L5+0.6", "E7"], beside(GAP, 5), [300, 1080]),
        note("Seen on live MRI", ["L7+0.3", "E7+0.3"], [], [690, 1150], WHITE),
        note("Left hand: cracked\ndaily for 50 years", ["L9+0.6", "E9+0.2"], [], [540, 1120]),
        note("No arthritis found\nin either hand", ["L10+0.4", "E10+0.2"], [], [540, 1120]),
        note("No link found\nin larger studies", ["L11+0.4", "E11+0.2"], [], [540, 1120]),
        note("One study: swelling,\nweaker grip", ["L12+0.3", "E12+0.2"], [], [540, 1120], WHITE),
        note("No arthritis link", ["L13+0.3", "END"], [], [540, 1120]),
]},
}

KNUCKLE = {
    "id": "fmt-types-105", "scene": "parts",
    "for": "Everyone who cracks their knuckles (or lives with someone who does), and A&P, nursing and PT students: "
           "'is it actually bad for you?' is the question every knuckle cracker has been told off about, so it gets "
           "sent to the friend who cracks theirs all day, and the mechanism (capsule, synovial fluid, the gas bubble) "
           "plays out on real 3D hand bones in one continuous shot.",
    "title": "Is cracking your knuckles actually bad for you?",
    "question": "Do you crack yours?",
    "hook": "Is cracking your knuckles actually bad for you?",
    "hook_title": "IS CRACKING YOUR KNUCKLES BAD FOR YOU?",
    "intro": "Here's what happens inside the joint.",  # not said ("skip_intro")
    "flash": ["crack"], "flash_single": True, "flash_close": True, "flash_mystery": ["crack"],
    "types": [
        ty("crack", "", ["Knuckle crack"], "none",
           ["Every knuckle is a joint, wrapped in a sealed capsule.",
            "Inside, a slippery fluid lets the bone ends glide.",
            "When you pull on your finger, the bone ends move apart.",
            "The pressure in the fluid drops.",
            "Then, suddenly, a gas bubble forms in the fluid.",
            "Researchers think the bubble forming is what makes the pop.",
            "MRI scans have filmed this bubble forming as a knuckle cracks.",
            "So, is cracking your knuckles bad for you?",
            "One doctor cracked his left knuckles daily for fifty years, but rarely his right.",
            "Then he compared his hands. He reported no arthritis in either one.",
            "Larger studies of knuckle crackers found no link to arthritis either.",
            "One older study did link it to hand swelling and a weaker grip.",
            "But as far as studies show, it won't give you arthritis."], CRACK),
    ],
    "outro": ["Do you crack yours?"],
    "end_on_shot": True,
    "grid_title": "IS CRACKING YOUR KNUCKLES BAD?",
    "why": "A knuckle (metacarpophalangeal joint) is a synovial joint: the ends of a metacarpal and a proximal phalanx sit "
           "inside a joint capsule filled with synovial fluid. Pulling the finger separates the bone ends and lowers "
           "the pressure in the capsule, and a gas-filled cavity suddenly forms in the fluid: that cavity forming is "
           "linked to the crack (real-time MRI, Kawchuk et al., 2015; how the sound is made is still debated). "
           "Donald Unger cracked the knuckles of his left hand at least twice a day for 50 years, and rarely his right, and reported no arthritis "
           "in either hand (1998); larger studies of habitual crackers have not found a link to hand arthritis "
           "(Castellanos and Axelrod 1990, deWeber et al. 2011), though the 1990 study reported more hand swelling "
           "and lower grip strength in habitual crackers.",
    "hashtags": ["#anatomy", "#knucklecracking", "#anatomyandphysiology", "#nursingstudent", "#physicaltherapy"],
    "sources": ["https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0119470",
                "https://pubmed.ncbi.nlm.nih.gov/9588739/",
                "https://pubmed.ncbi.nlm.nih.gov/21385947/",
                "https://pubmed.ncbi.nlm.nih.gov/2337269/"],
    "credit": CREDIT,
    "send": "Send this to the friend who cracks their knuckles all day 🤚",
    "music": "ambient-1",
    "caption_first": "Is cracking your knuckles actually bad for you? Here's what happens inside the joint, and what "
                     "the studies found 🤚",
    "caption_extra": "Follow for the next one",
    "line_gap": 0.32, "caption_clear": True,
    "experiment": "everyday claim", "value": True, "goal": "study",
    "skip_intro": True,  # Dec 16: opens straight on the claim, no intro line (docs/EXPERIMENTS.md)
}

# ---------------------------------------------------------------------------------------------------------------
# fmt-types-106: "Your funny bone isn't a bone." Model "forearm" (the whole arm bone, forearm and hand of the RIGHT arm
# in anatomical position). There is no nerve mesh, so the ulnar nerve is drawn as nine straight strap segments (the
# "bands" block, kind "nerve": the atlas yellow) joined end to end. Medial is toward the body's midline: for the right
# arm that is +x (lateral -x; front -y, back +y), checked on the meshes Dec 16: the ulna lies medial to the radius at
# every level (ulna x -0.2328, radius x -0.2532 at z 1.0), the little finger's metacarpal medial to the index finger's
# (x -0.2534..-0.2325 against -0.3024..-0.2703), the medial epicondyle's tip at x -0.1835 against the lateral one's
# -0.2488, and the olecranon (the point of the elbow) behind it (y 0.0476, epicondyle 0.0356).
NP = [[-0.172, 0.030, 1.33], [-0.1895, 0.043, 1.25], [-0.196, 0.049, 1.17], [-0.195, 0.046, 1.105],
      [-0.214, 0.040, 1.04], [-0.226, 0.012, 0.95], [-0.234, -0.012, 0.865], [-0.2395, -0.044, 0.80],
      [-0.2365, -0.066, 0.757], [-0.231, -0.0865, 0.728]]  # the ulnar nerve's path, shoulder end first
# Probed in Blender Dec 16 (BVH of the bone meshes): every point is OUTSIDE the bones, 3 to 7 mm from the nearest
# surface (humerus, then ulna, then the fifth metacarpal and little finger bones), medial (+x) of each bone's centre
# line at its level, and the groove point (-0.195, 0.046, 1.105) lies 10 mm behind the medial epicondyle's tip
# (-0.1835, 0.0356, 1.107) and medial of the olecranon (x -0.2134): in the groove between them.
ARM = ["Humerus.r", "Ulna.r", "Radius.r"]
ARM_ALL = ARM + HAND
NERVE = [f"Ulnar nerve {i + 1}" for i in range(len(NP) - 1)]
GROOVE = NERVE[2:4]  # the two segments either side of the groove behind the medial epicondyle
BANDS = [{"name": NERVE[i], "from": {"xyz": NP[i]}, "to": {"xyz": NP[i + 1]}, "width": 0.0075, "thick": 0.006,
          "kind": "nerve"} for i in range(len(NP) - 1)]
EPI = pt("Humerus.r", [0.63, 0.66, 0.06])  # the medial epicondyle's tip (-0.1835, 0.0356, 1.107)
ARM_BOX = [[-0.30, -0.09, 0.72], [-0.14, 0.07, 1.42]]
VIEW_BACK = [0, 0, -105]  # camera on the inner (medial) side of the right arm, a little behind it (rz -90 is straight medial)
FIFTH = [meta("fifth")] + [ph(k, "fifth") for k in ("Proximal", "Middle", "Distal")]
RING = [ph(k, "fourth") for k in ("Proximal", "Middle", "Distal")]
ARM_MID = [-0.22, -0.01, 1.07]  # the middle of ARM_BOX: the whole arm in view
HAND_AT = [-0.244, -0.075, 0.74]  # the little and ring fingers' knuckles
HUM_MID = [-0.205, 0.03, 1.2]  # the lower humerus, the epicondyle at the bottom of the picture
SIGNAL, ZAP, TINGLE, GOLD = (1.0, 0.95, 0.6), (0.95, 0.04, 0.02), (0.95, 0.12, 0.03), (0.95, 0.62, 0.05)


def running(line, at, step=0.14, rise=0.12, fall=0.55, first=0, colour=SIGNAL, strength=2.5):
    """A pulse running down the nerve: segment i glows from `at` s after line `line` starts, plus i*step (from
    segment `first` on)."""
    out = []
    for i, n in enumerate(NERVE[first:]):
        t0 = at + step * i
        out.append({"parts": [n], "color": list(colour), "strength": strength,
                    "keys": [[0, 0], [f"L{line}+{t0:.2f}", 0], [f"L{line}+{t0 + rise:.2f}", 1],
                             [f"L{line}+{t0 + fall:.2f}", 0]]})
    return out


FLARES = running(1, 0.7) + running(2, 0.4) + running(6, 0.2, first=3, colour=ZAP, strength=1.6) + [
    {"parts": GROOVE, "color": list(ZAP), "strength": 1.6,
     "keys": [[0, 0], ["L5+1.0", 0], ["L5+1.1", 1], ["E6", 0.7], ["E8", 0]]},
    {"parts": FIFTH, "color": list(TINGLE), "strength": 1.2,
     "keys": [[0, 0], ["L7+0.2", 0], ["L7+0.7", 1], ["E8", 1], ["E8+0.6", 0]]},
    {"parts": RING, "color": list(TINGLE), "strength": 1.2,
     "keys": [[0, 0], ["L7+0.9", 0], ["L7+1.4", 0.55], ["E8", 0.55], ["E8+0.6", 0]]},
    {"parts": ["Humerus.r"], "color": list(GOLD), "strength": 0.5,
     "keys": [[0, 0], ["L10+0.2", 0], ["L10+0.9", 1]]},
]
ELBOW = {"xyz": NP[3]}
FUNNY_SHOW = {
    "model": "forearm", "parts": ARM_ALL, "orient": VIEW_BACK, "frame": ARM_BOX, "bands": BANDS, "lit": NERVE,
    "flares": FLARES, "pin": ELBOW, "focus": ELBOW, "zoom": 0.3, "chart_t": 1.0,
    "clear_parts": GROOVE,  # the groove (the funny bone itself) stays above the captions in every frame
    "cam": [[-0.45, 0.82, -10, ARM_MID], ["E2", 0.76, -2, ARM_MID], ["E3", 0.32, 6, NP[3]], ["E4", 0.27, 12, NP[3]],
            ["L5+1.0", 0.25, 14, NP[3]], ["L5+1.12", 0.22, 14, NP[3]], ["L5+1.5", 0.26, 14, NP[3]],
            ["E6", 0.5, 8, NP[6]], ["E8", 0.42, 2, HAND_AT], ["E9", 0.62, -4, HUM_MID], ["E10", 0.55, -10, HUM_MID],
            ["END+4", 0.6, -16, HUM_MID]],
    "sounds": [["L5+1.0", "thud"]],
    "flash_window": ["L5+0.6", "L6+1.4"],
    "organ": {"notes": [
        note("Ulnar nerve", ["L1+0.5", "E2"], {"xyz": NP[5]}, [420, 1090]),
        note("Medial epicondyle\n(the inner bump)", ["L3+1.0", "E4"], EPI, [345, 1010]),
        note("Ulnar nerve,\njust under the skin", ["L4+0.3", "E5"], ELBOW, [650, 1150], WHITE),
        note("Little finger", ["L7+0.4", "E8"], pt(ph("Distal", "fifth"), [0.5, 0.5, 0.5]), [400, 1060]),
        note("Half of the ring finger", ["L7+1.2", "E8"], pt(RING[0], [0.5, 0.5, 0.5]), [520, 1160]),
        note("Humerus\n(upper arm bone)", ["L10+0.4", "END"], pt("Humerus.r", [0.5, 0.5, 0.5]), [430, 1080]),
    ]},
}

FUNNY = {
    "id": "fmt-types-106", "scene": "parts",
    "for": "Everyone who has banged their funny bone, and A&P, nursing and PT students: 'your funny bone isn't a "
           "bone' is the kind of fact people send to whoever just hit their elbow, and the ulnar nerve's path, the "
           "groove behind the medial epicondyle and the fingers it tingles in are exam material.",
    "title": "Your funny bone isn't a bone: it's a nerve",
    "question": "Which elbow do you always hit?",
    "hook": "Your funny bone isn't a bone.",
    "hook_title": "YOUR FUNNY BONE ISN'T A BONE",
    "intro": "Here's what you're really hitting.",  # not said ("skip_intro")
    "flash": ["funny"], "flash_single": True, "flash_close": True,
    "types": [
        ty("funny", "", ["Ulnar nerve"], "none",
           ["Your funny bone is a nerve: the ulnar nerve.",
            "The ulnar nerve runs down the inside of your arm, into your hand.",
            "At your elbow, the nerve passes behind the end of your upper arm bone.",
            "The nerve lies in a groove behind the inner bump, just under the skin.",
            "So when you bump that spot, the nerve gets pressed against the bone.",
            "The nerve fires, and a jolt of tingling shoots down your arm.",
            "You feel the tingling in your little finger and half of your ring finger.",
            "Those are the fingers this nerve carries feeling from.",
            "So why call this nerve the funny bone?",
            "The upper arm bone this nerve passes is called the humerus.",
            "A popular explanation for the name: humerus sounds like humorous."], FUNNY_SHOW),
    ],
    "outro": ["Send this to someone who always hits their funny bone."],
    "end_on_shot": True,
    "grid_title": "YOUR FUNNY BONE ISN'T A BONE",
    "why": "The 'funny bone' is not a bone: it is the ulnar nerve, which runs down the medial (inner) side of the arm and "
           "passes through a groove behind the medial epicondyle of the humerus (the cubital tunnel), where it lies close "
           "to the skin with little soft tissue over it. A knock there compresses the nerve against the bone, and the "
           "tingling is felt where the nerve supplies the skin: the little finger and the medial half of the ring "
           "finger. A popular explanation for the name is a pun: 'humerus', the upper arm bone, sounds like 'humorous'.",
    "hashtags": ["#anatomy", "#funnybone", "#anatomyandphysiology", "#nursingstudent", "#physicaltherapy"],
    "sources": ["https://my.clevelandclinic.org/health/body/22432-funny-bone",
                "https://www.ncbi.nlm.nih.gov/books/NBK549857/",
                "https://www.orthoinfo.org/en/diseases--conditions/ulnar-nerve-entrapment-at-the-elbow-cubital-tunnel-syndrome/"],
    "credit": CREDIT,
    "send": "Send this to someone who always hits their funny bone 💥",
    "music": "ambient-1",
    "caption_first": "Your funny bone isn't a bone. It's a nerve, and the name is a pun 💥",
    "caption_extra": "Follow for the next one",
    "line_gap": 0.32, "caption_clear": True,
    "experiment": "everyday claim", "value": True, "goal": "study",
    "skip_intro": True,  # Dec 16: opens straight on the claim, no intro line (docs/EXPERIMENTS.md)
}

ITEMS = [("knuckle_crack", KNUCKLE), ("funny_bone_nerve", FUNNY)]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
