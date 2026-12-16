"""Writes the "surprising everyday claim, explained" test videos (Dec 16 outlier brief) into banks/types/.

    python scripts/exp_claim_bank.py

The format (notes 5 to 9 in ~/virality-research/anatomy-outliers/notes/): the FIRST sentence is an odd claim about
something everyone has done, spoken in the first second (no title-card pause); then the mechanism shown close up in 3D,
one step per shot; then one plain takeaway. Marked "experiment": "everyday claim".

fmt-types-105: "That crack in your knuckles is not your bones." Model "forearm" (the atlas hand), the middle finger's
knuckle (the joint between the third metacarpal and its proximal phalanx). Landmarks measured Dec 16 from the .blend
(Blender, under the studio lock): the joints of the third finger's knuckle at (-0.2745, -0.0395, 0.771), and for the
four-finger shot the knuckles of the second, fourth and fifth fingers at (-0.300, -0.038, 0.768), (-0.2565, -0.0395,
0.7758) and (-0.2384, -0.041, 0.782). The renderer has no capsule, fluid or bubble, so the "blobs" block draws them:
a see-through glowing sphere (kind "slab") is the capsule and its fluid, a small pale sphere that swells fast
(kind "disc", "grow") is the gas bubble. The finger is pulled along its own length (the "axes" block, as fmt-types-05's
boxer's fracture bends it about the line across the knuckles).
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK, CREDIT, jolts, old, pt, ty  # noqa: E402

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
NEAR = [meta("third"), ph("Proximal", "third")]  # the two bones that meet at the knuckle


def toward_tip(mm):
    """The point mm millimetres from the third knuckle along the finger (toward its tip), body coordinates."""
    d = [DIP3[i] - MCP["third"][i] for i in range(3)]
    n = math.sqrt(sum(x * x for x in d))
    return [round(MCP["third"][i] + d[i] / n * mm / 1000, 4) for i in range(3)]


PULL = 0.005  # metres the finger is drawn out of the joint
FRAME = [[-0.3, -0.1, 0.7], [-0.22, -0.01, 0.86]]
ORIENT = [0, 0, -70]  # from the little-finger side: the gap in the knuckle is side-on, as fmt-types-05's boxer shows it
CAPSULE = {"name": "Capsule", "at": {"xyz": toward_tip(2.5)}, "size": [0.0145, 0.0125, 0.0125], "kind": "slab"}
BUBBLE = {"name": "Gas bubble", "at": {"xyz": toward_tip(PULL * 1000 / 2)}, "size": [0.0026] * 3, "kind": "nucleus",
          "grow": [0.0, 0.3]}


def pull_keys(hold_from=0.0, ret=None):
    """Keys for the finger drawn out by PULL along its length (tz < 0 is away from the wrist), then held."""
    k = [[0, 0, 0, 0, 0, 0, 0]]
    if hold_from == 0:
        return k + [[0.01, 0, 0, 0, 0, 0, -PULL], [9.0, 0, 0, 0, 0, 0, -PULL]]
    k += [[hold_from, 0, 0, 0, 0, 0, 0], [hold_from + 0.9, 0, 0, 0, 0, 0, -PULL]]
    if ret:
        k += [[ret, 0, 0, 0, 0, 0, -PULL], [ret + 0.8, 0, 0, 0, 0, 0, 0]]
    return k


RAY = [meta("third")] + FINGER3  # just the middle finger's bones: nothing else in the way of the knuckle
KFRAME = [[-0.295, -0.07, 0.735], [-0.255, -0.01, 0.81]]


def shot(moves=(), blobs=(), lit=(), pin=None, zoom=0.34, notes=(), frame=KFRAME, focus=None, parts=RAY, **extra):
    s = {"model": "forearm", "parts": parts, "orient": ORIENT, "frame": frame, "moves": list(moves),
         "blobs": list(blobs), "lit": list(lit), "pin": pin or pt(ph("Proximal", "third"), [0.5, 0.2, 0.5]),
         "focus": {"xyz": focus or toward_tip(1.5)}, "zoom": zoom, "chart_t": 1.0, **extra}
    if not s["blobs"]:
        del s["blobs"]
    if not s["moves"]:
        del s["moves"]
    if notes:
        s["organ"] = {"notes": list(notes)}
    return s


def finger_move(keys, parts=FINGER3):
    return {"parts": parts, "pivot": {"xyz": MCP["third"]}, "keys": keys, "axes": AX}


JOINT = pt(ph("Proximal", "third"), [0.5, 0.5, 1.0])  # the base of the finger bone, at the knuckle


def note(text, when, pin, place, color=(255, 220, 120)):
    return {"text": text, "when": when, "pins": [pin], "place": place, "color": list(color)}


# 1. the sealed capsule, the fluid in it, the two bone ends
SEALED = shot(blobs=[CAPSULE], pin=pt("Capsule", [0.5, 0.5, 0.5]), zoom=0.3,
              moves=[finger_move([[0, 0, 0, 0], [0.5, 0, 0, 0], [2.0, -6, 0, 0], [4.0, 0, 0, 0]])],
              notes=[note("Joint capsule\nfull of fluid", ["L1+0.2", "END"], JOINT, [420, 1050])])
# 2. the bone ends move apart: the pressure inside drops
APART = shot(blobs=[CAPSULE], pin=pt("Capsule", [0.5, 0.5, 0.5]), zoom=0.3,
             moves=[finger_move(pull_keys(0.4))],
             notes=[note("Bone ends apart", ["L1+0.8", "L2"], JOINT, [420, 1050]),
                    note("Pressure drops", ["L2", "END"], JOINT, [420, 1050])])
# 3. the gas bubble forms in the gap: the pop
BUBBLE_SHOT = shot(blobs=[CAPSULE, BUBBLE], pin=pt("Gas bubble", [0.5, 0.5, 0.5]), zoom=0.26, lit=["Gas bubble"],
                   moves=[finger_move(pull_keys(0.0))],
                   notes=[note("Gas pocket\nforms", ["L1+0.1", "END"], JOINT, [420, 1050])])
# 4. the finger back in place: wait for the gas to go back into the fluid
WAIT = shot(blobs=[CAPSULE], pin=pt("Capsule", [0.5, 0.5, 0.5]), zoom=0.3,
            moves=[finger_move([[0, 0, 0, 0, 0, 0, -PULL], [0.8, 0, 0, 0, 0, 0, 0], [2.0, 0, 0, 0, 0, 0, 0], [3.0, -8, 0, 0],
                                [4.0, 0, 0, 0], [6.0, 0, 0, 0]])],
            notes=[note("About 20 minutes", ["L1", "L2"], JOINT, [420, 1050]),
                   note("Gas thought to dissolve\nback into the fluid", ["L2", "END"], JOINT, [420, 1050])])
# 5. every knuckle of the hand, bending in turn: no link to arthritis found
KNUCKLES = [ph("Proximal", f) for f in ("second", "third", "fourth", "fifth")]


def knuckle_bends():
    out = []
    for i, f in enumerate(("second", "third", "fourth", "fifth")):
        parts = [ph(k, f) for k in ("Proximal", "Middle", "Distal")]
        t0 = 0.2 + 0.7 * i
        out.append({"parts": parts, "pivot": {"xyz": MCP[f]}, "axes": AX,
                    "keys": [[0, 0, 0, 0], [t0, 0, 0, 0], [t0 + 0.5, -35, 0, 0], [t0 + 1.4, 0, 0, 0], [9, 0, 0, 0]]})
    return out


ARTHRITIS = shot(moves=knuckle_bends(), lit=KNUCKLES, zoom=0.7, orient=None, focus=toward_tip(-5), parts=HAND, frame=FRAME,
                 pin=pt(ph("Proximal", "third"), [0.5, 0.2, 0.5]),
                 notes=[note("No link to arthritis\nfound in studies", ["L1+0.6", "END"], JOINT,
                             [440, 1050])])
ARTHRITIS["orient"] = [15, -25, -15]  # the whole back of the hand, as fmt-types-06's finger shot sees it

KNUCKLE = {
    "id": "fmt-types-105", "scene": "parts",
    "for": "Everyone who cracks their knuckles (or lives with someone who does), and A&P, nursing and PT students: "
           "the claim 'that crack is not your bones' is odd enough to send to the friend who cracks theirs all day, "
           "and the mechanism (sealed capsule, fluid, a bubble) is shown on real 3D hand bones.",
    "title": "That crack in your knuckles is not your bones: 5 steps inside the joint",
    "question": "Do you crack your knuckles? Which finger first?",
    "hook": "That crack in your knuckles is not your bones.",
    "hook_title": "THAT CRACK IS NOT BONE",
    "intro": "5 steps, inside the joint.",
    "flash": ["sealed", "apart", "bubble", "arthritis"],
    "types": [
        ty("sealed", "SEALED", ["Sealed", "capsule of fluid"], "none",
           ["Sealed. Each knuckle is a joint inside a closed capsule.",
            "The capsule is filled with slippery fluid."], SEALED),
        ty("apart", "PULLED APART", ["Pulled apart", "pressure drops"], "none",
           ["Pulled apart. Stretch the finger, and the two bones move apart.",
            "The pressure inside the capsule drops."], APART),
        ty("bubble", "BUBBLE", ["Bubble", "gas in the fluid"], "pop",
           ["Bubble. Then gas forms a bubble in the fluid.",
            "Live scans caught a gas pocket opening right as it cracked."], BUBBLE_SHOT),
        ty("wait", "WAIT", ["Wait", "about 20 minutes"], "none",
           ["Wait. You can't crack the same knuckle again for about twenty minutes.",
            "The gas is thought to dissolve back into the fluid by then."], WAIT),
        ty("arthritis", "ARTHRITIS", ["Arthritis", "no link found"], "none",
           ["Arthritis. Studies that looked have not found a link to cracking."],
           ARTHRITIS),
    ],
    "outro": ["So the pop is gas in the joint fluid, not bone.",
              "Do you crack yours? Which finger goes first?",
              "Save this for your exam, and follow for the next one.",
              "Send this to the friend who cracks their knuckles all day."],
    "grid_title": "THAT CRACK IS NOT BONE",
    "why": "A knuckle (metacarpophalangeal joint) is a synovial joint: the ends of a metacarpal and a proximal phalanx sit "
           "inside a joint capsule filled with synovial fluid. Pulling or bending the finger separates the bone ends "
           "and lowers the pressure in the capsule, and a gas-filled cavity opens in the synovial fluid: that "
           "cavitation is thought to be the 'crack' (how the sound is made is still debated). A real-time MRI study (Kawchuk et al., 2015) showed a cavity forming during "
           "the crack. The joint can't be cracked again for roughly twenty minutes while the gas goes back into "
           "solution. Studies of habitual knuckle crackers have not found a link between cracking and arthritis.",
    "hashtags": ["#anatomy", "#knucklecracking", "#anatomyandphysiology", "#nursingstudent", "#physicaltherapy"],
    "sources": ["https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0119470",
                "https://www.ncbi.nlm.nih.gov/books/NBK544356/",
                "https://www.health.harvard.edu/blog/knuckle-cracking-and-arthritis-2020051519716"],
    "credit": CREDIT,
    "send": "Send this to the friend who cracks their knuckles all day 🤚",
    "music": "ambient-1",
    "caption_first": "That crack in your knuckles is not your bones. Here's what it is, illustrated inside the joint 🤚",
    "caption_extra": "Follow for the next one",
    "line_gap": 0.32, "flash_close": True, "caption_clear": True,
    "experiment": "everyday claim", "value": True, "goal": "study",
    "skip_intro": True,  # Dec 16: opens straight on the claim, no intro line (docs/EXPERIMENTS.md)
}

# ---------------------------------------------------------------------------------------------------------------
# fmt-types-106: "Your funny bone is not a bone. It's a nerve." Model "forearm" (the whole arm bone, forearm and hand
# of the RIGHT arm in anatomical position). There is no nerve mesh, so the ulnar nerve is drawn as ten straight strap
# segments (the "bands" block, kind "nerve": the atlas yellow) joined end to end. Medial is toward the body's midline:
# for the right arm that is +x (lateral -x; front -y, back +y), checked on the meshes Dec 16: the ulna lies medial
# to the radius at every level (ulna x -0.2328, radius x -0.2532 at z 1.0), the little finger's metacarpal medial to
# the index finger's (x -0.2534..-0.2325 against -0.3024..-0.2703), the medial epicondyle's tip at x -0.1835 against
# the lateral one's -0.2488, and the olecranon (the point of the elbow) behind it (y 0.0476, epicondyle 0.0356).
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
ELBOW_BOX = [[-0.27, -0.02, 1.03], [-0.15, 0.08, 1.17]]
GROOVE_AT = {"xyz": NP[3]}


def jolt(times, drop=0.003, parts=ARM):
    return [{"parts": parts, "pivot": pt("Ulna.r", [0.5, 0.5, 0.9], snap=False), "keys": jolts(times, drop)}]


def arm_shot(orient, frame=ARM_BOX, parts=ARM_ALL, bands=BANDS, lit=tuple(NERVE), focus=None, zoom=0.9, pin=None,
             notes=(), moves=(), **extra):
    s = {"model": "forearm", "parts": parts, "orient": orient, "frame": frame, "bands": bands, "lit": list(lit),
         "pin": pin or {"xyz": NP[3]}, "focus": {"xyz": focus or NP[3]}, "zoom": zoom, "chart_t": 1.0, **extra}
    if moves:
        s["moves"] = list(moves)
    if notes:
        s["organ"] = {"notes": list(notes)}
    return s


VIEW_BACK = [0, 0, -105]  # camera on the inner (medial) side of the right arm, a little behind it (rz -90 is straight medial)
FIFTH = [meta("fifth")] + [ph(k, "fifth") for k in ("Proximal", "Middle", "Distal")]
RING_PROX = ph("Proximal", "fourth")
ULNA_MID = pt("Ulna.r", [0.5, 0.5, 0.45])


def n(text, when, pin, place, color=(255, 220, 120)):
    return note(text, when, pin, place, color)


SIDE = VIEW_BACK  # the camera sees the inner (medial) side of the right arm, from behind
# 1. the whole nerve down the inside of the arm
S_NERVE = arm_shot(SIDE, zoom=0.7, focus=NP[4], pin={"xyz": NP[5]},
                   notes=[n("Ulnar nerve", ["L1+0.2", "END"], ULNA_MID, [400, 1050])])
# 2. the groove behind the bump on the inside of the elbow
S_GROOVE = arm_shot(SIDE, frame=ELBOW_BOX, parts=ARM, zoom=0.22, lit=GROOVE,
                    notes=[n("Medial epicondyle", ["L1+0.5", "END"], EPI, [400, 1050]),
                           n("Ulnar nerve", ["L1+1.5", "END"], ULNA_MID, [560, 1150])])
# 3. almost nothing over it but skin
S_EXPOSED = arm_shot(SIDE, frame=ELBOW_BOX, parts=ARM, zoom=0.2, lit=GROOVE,
                     moves=[{"parts": ARM, "pivot": pt("Ulna.r", [0.5, 0.5, 0.9], snap=False),
                             "keys": [[0, 0, 0, 0], [1.0, 0, 0, 0], [3.0, 0, 8, 0], [5.0, 0, 0, 0]]}],
                     notes=[n("Little padding", ["L1+0.2", "END"], EPI, [400, 1050])])
# 4. a knock presses the nerve against the bone
S_KNOCK = arm_shot(SIDE, frame=ELBOW_BOX, parts=ARM, zoom=0.22, hurt=GROOVE, impacts=[0.1], pulse=1.0,
                   moves=jolt([0.1]),
                   notes=[n("Nerve hit\nnear bone", ["L1", "END"], EPI, [400, 1050])])
# 5. the tingle: the nerve's feeling from the little finger and half the ring finger
S_TINGLE = arm_shot(SIDE, frame=ARM_BOX, zoom=0.65, lit=FIFTH + [RING_PROX], hurt=NERVE, focus=NP[7], pulse=1.0,
                    notes=[n("Little finger", ["L1+0.2", "END"], pt(ph("Distal", "fifth"), [0.5, 0.5, 0.5]), [400, 1050]),
                           n("Inner half of ring finger", ["L1+1.6", "END"], pt(RING_PROX, [0.5, 0.5, 0.5]), [560, 1150])])
# 6. the name: humerus sounds like humorous
S_NAME = arm_shot(SIDE, frame=ARM_BOX, parts=ARM, bands=[], lit=["Humerus.r"], zoom=0.7, focus=NP[1], pin=pt("Humerus.r", [0.5, 0.5, 0.5]),
                  notes=[n("Humerus", ["L1+0.2", "END"], pt("Humerus.r", [0.5, 0.5, 0.5]), [400, 1050])])

FUNNY = {
    "id": "fmt-types-106", "scene": "parts",
    "for": "Everyone who has banged their funny bone, and A&P, nursing and PT students: the claim 'your funny bone is "
           "not a bone, it's a nerve' is the kind of fact people send to whoever just hit their elbow, and the nerve's "
           "path, the groove and the finger it tingles in are exam material.",
    "title": "Your funny bone is not a bone: 6 steps down the arm",
    "question": "Which arm do you always bang?",
    "hook": "Your funny bone is not a bone. It's a nerve.",
    "hook_title": "YOUR FUNNY BONE IS A NERVE",
    "intro": "6 steps, down the arm.",
    "flash": ["nerve", "groove", "knock", "tingle"],
    "types": [
        ty("nerve", "ULNAR NERVE", ["Ulnar nerve", "down the inner arm"], "none",
           ["Ulnar nerve. It runs along the inner side of your arm.",
            "It passes the elbow and reaches your hand."], S_NERVE),
        ty("groove", "GROOVE", ["Groove", "behind inner bump"], "none",
           ["Groove. At the elbow, it runs in a groove behind the inner bump.",
            "That bump is the [medial epicondyle](mˈiːdiəl ˌɛpɪkˈɑːndɪl)."], S_GROOVE),
        ty("exposed", "EXPOSED", ["Exposed", "little padding"], "none",
           ["Exposed. There's very little padding over it, so it sits close to the skin."], S_EXPOSED),
        ty("knock", "KNOCK", ["Knock", "nerve near bone"], "thud",
           ["Knock. A knock hits the nerve right where it sits close to the bone.",
            "The nerve fires, and you feel a jolt."], S_KNOCK),
        ty("tingle", "TINGLE", ["Tingle", "little finger"], "none",
           ["Tingle. It carries feeling from your little finger.",
            "And from the inner half of your ring finger.",
            "So that's where the tingle shoots."], S_TINGLE),
        ty("name", "NAME", ["Name", "humerus / humorous"], "none",
           ["Name. Humerus sounds like humorous: one common explanation."], S_NAME),
    ],
    "outro": ["So your funny bone is a nerve, hit close to the bone.",
              "Which arm do you always bang?",
              "Save this for your exam, and follow for the next one.",
              "Send this to the friend who just hit their funny bone."],
    "grid_title": "YOUR FUNNY BONE IS A NERVE",
    "why": "The 'funny bone' is not a bone: it is the ulnar nerve, which runs down the medial (inner) side of the arm and "
           "passes through a groove behind the medial epicondyle of the humerus (the cubital tunnel), where it lies close "
           "to the skin with little soft tissue over it. A knock there compresses the nerve against the bone, and the "
           "tingling is felt where the nerve supplies the skin: the little finger and the medial half of the ring "
           "finger. 'Humerus' sounding like 'humorous' is one popular explanation for the name.",
    "hashtags": ["#anatomy", "#funnybone", "#anatomyandphysiology", "#nursingstudent", "#physicaltherapy"],
    "sources": ["https://my.clevelandclinic.org/health/body/22432-funny-bone",
                "https://www.ncbi.nlm.nih.gov/books/NBK549857/",
                "https://www.orthoinfo.org/en/diseases--conditions/ulnar-nerve-entrapment-at-the-elbow-cubital-tunnel-syndrome/"],
    "credit": CREDIT,
    "send": "Send this to the friend who just hit their funny bone 💥",
    "music": "ambient-1",
    "caption_first": "Your funny bone is not a bone. It's a nerve. Here's the path, illustrated down the arm 💥",
    "caption_extra": "Follow for the next one",
    "line_gap": 0.32, "flash_close": True, "caption_clear": True,
    "experiment": "everyday claim", "value": True, "goal": "study",
    "skip_intro": True,  # Dec 16: opens straight on the claim, no intro line (docs/EXPERIMENTS.md)
}

ITEMS = [("knuckle_crack", KNUCKLE), ("funny_bone_nerve", FUNNY)]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
