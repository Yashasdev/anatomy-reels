"""Writes fmt-types-185, "6 ways you can hurt your neck, from whiplash to a broken C2", into banks/types/hurt_neck.json.

The neck in the "Every way you can hurt your X" mold (fmt-types-17 knee, 18 shoulder, 180 arm; titled "6 ways", not "every way": the blind check found no source ranking these six): something happening
on frame 1, the big title from frame 0, a change every 2-3 s, one send line. For the 20:00 reach slot
(priority.md, Dec 27). None of it repeats the atlas/axis study video (fmt-types-102: names and joints, no injuries)
or the back-pain video (fmt-types-11: the lower back). Three soft-tissue injuries (whiplash, a herniated disc, a
stinger), then the three named fractures students get tested on (Jefferson C1, hangman's C2, dens C2), ending on a
memory line for which vertebra each breaks.

Models: "neck" (bones: skull, C1-T6, the right clavicle, scapula, humerus and first rib) for every shot but whiplash,
which uses "neck_mm" (both sternocleidomastoids and splenius capitis, moved by fmt-types-164's neck chain). Points
measured in Blender on Dec 28 (both models share body coordinates).

    python scripts/hurt_neck_bank.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from moves_sequels_bank import (FLEX, NECK_BEND, NECK_JOINTS, NECK_ROWS, SCM, SKULL, SPLEN, neck_show,  # noqa: E402
                                spine_moves, view)
from value_b_bank import Y, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, ty  # noqa: E402

C1, C2 = "Atlas (C1)", "Axis (C2)"
LOWER = [f"Vertebra C{i}" for i in range(3, 8)] + ["Vertebra T1", "Vertebra T2"]
NECK = SKULL + [C1, C2] + LOWER
ARM = ["Clavicle.r", "Scapula.r", "Humerus.r", "First rib.r"]
BOX = [[-0.075, -0.09, 1.42], [0.075, 0.105, 1.71]]  # the whole skull and the neck down to T1 (fmt-types-102)
COND = [0.0, 0.0265, 1.556]   # the skull's condyles, where it sits on the atlas
C1_MID = [0.0, 0.021, 1.543]  # the middle of the atlas's ring
C23 = [0.0, 0.008, 1.513]     # the joint between C2 and C3
DENS_BASE = [0.0, 0.009, 1.5355]


def at(part, f, snap=True):
    return {"part": part, "at": f} if snap else {"part": part, "at": f, "snap": False}


def brk(part, p, normal, seed, groups=None, gap=0.002, chips=16, delay=0.1, jag=0.0012):
    t = {"part": part, "at": p, "normal": normal, "jagged": jag, "seed": seed, "gap": gap, "delay": delay, "chips": chips}
    return {**t, "groups": groups} if groups else t


def hold(t0, pose, dt=0.14):
    """Keys: still until t0, then into the pose by t0 + dt, held."""
    return [[0, 0, 0, 0], [t0, 0, 0, 0], [round(t0 + dt, 2)] + pose, [2.0] + pose]


def hit(name, to, d, t=(0.1,), length=0.06):
    return {"name": name, "to": to, "dir": d, "len": length, "r": 0.005, "at": list(t)}


# 1. Whiplash: hit from behind (an arrow into the upper back), the head snaps back then forward, twice (the second
# time as the line says it), and the neck muscles turn red.
WHIP_PTS = [(0, 0), (0.1, 0), (0.5, -42), (1.0, 32), (1.4, -6), (1.7, 0),
            (3.0, 0), (3.4, -42), (3.9, 32), (4.3, -6), (4.6, 0)]
WHIP = neck_show(view(80, 4), FLEX, NECK_BEND, SCM + SPLEN, WHIP_PTS, [], xyz((-0.03, 0.06, 1.47)),
                 xyz((0, 0.01, 1.51)), 0.85, chart_t=1.6)
# The organ tissue has no red "hurt" mix: the strained muscles take the red-orange wash, on from the first whip.
WHIP["organ"]["glow"][0]["keys"] = [[0, 0.2], [0.5, 0.2], [1.2, 0.9], [9.0, 0.9]]
WHIP.update({"impacts": [0.1, 3.0], "frame": [[-0.1, -0.11, 1.38], [0.1, 0.12, 1.74]],
             "arrows": [hit("car", at("Vertebra C5", [0.5, 1.0, 0.5]), [0, -1, 0], (0.1, 3.0))]})  # above the captions

# 2. Herniated disc between C5 and C6: the soft centre bulges out on the right, back toward the nerve root, which
# turns red down toward the arm. From the right and a little behind, C5 and C6
# see-through (solid, they hid the disc and the bulge). Discs drawn between the vertebrae (the atlas has none).
DISC_Z = {"C2-C3": (0.008, 1.513), "C3-C4": (0.008, 1.499), "C4-C5": (0.009, 1.486), "C5-C6": (0.011, 1.473),
          "C6-C7": (0.014, 1.459), "C7-T1": (0.018, 1.443)}
DISCS = [{"name": f"Disc {k}", "at": xyz((0, y, z)), "size": [0.015, 0.009, 0.0024], "kind": "disc", "square": 0.6}
         for k, (y, z) in DISC_Z.items()]
DISC = {
    "model": "neck", "parts": NECK + ["Clavicle.r", "Humerus.r", "First rib.r"], "orient": [0, 0, 105],
    "frame": [[-0.12, -0.06, 1.36], [0.05, 0.09, 1.56]],
    "blobs": DISCS + [{"name": "Bulge", "at": xyz((-0.015, 0.021, 1.4715)), "size": [0.012, 0.008, 0.005],
                       "kind": "nucleus", "grow": [0.0, 0.35]}],
    "bands": [{"name": "Nerve root", "from": xyz((-0.012, 0.021, 1.472)), "to": xyz((-0.034, 0.012, 1.462)),
               "width": 0.004, "thick": 0.004, "kind": "nerve"},
              {"name": "Nerve to the arm", "from": xyz((-0.034, 0.012, 1.462)), "to": xyz((-0.095, 0.01, 1.385)),
               "width": 0.006, "thick": 0.006, "kind": "nerve"}],
    "ghost": ["Vertebra C5", "Vertebra C6"], "ghost_alpha": 0.35,  # see-through, so the disc and the bulge show
    "lit": ["Bulge", "Disc C5-C6"], "hurt": ["Nerve root", "Nerve to the arm"], "pulse": 2.0,
    "pin": xyz((-0.017, 0.02, 1.4715)), "focus": xyz((-0.014, 0.015, 1.47)), "zoom": 0.45, "chart_t": 1.5}

# 3. Stinger: the head is shoved toward the left (the neck chain bends sideways) while the right shoulder is driven
# down, and the nerves from the right side of the neck to the arm (C5, C6, C7 roots) stretch and turn red.
STING_PTS = [(0, 0), (0.1, 0), (0.45, 30), (2.2, 30), (3.2, 6)]
STING_MOVES, _ = spine_moves(NECK_ROWS, NECK_JOINTS, NECK_BEND, Y, STING_PTS)
SHOULDER_G = len(STING_MOVES) + 1
ROOT_G = {"C5": 3, "C6": 2, "C7": 1}  # the row groups (C7 first): each root leaves above its vertebra's row
ROOTS = {"C5": (-0.026, 0.012, 1.486), "C6": (-0.027, 0.014, 1.473), "C7": (-0.029, 0.017, 1.459)}
PLEXUS_END = (-0.09, 0.012, 1.39)
STING = {
    "model": "neck", "parts": NECK + ARM, "orient": [0, 0, -15],
    "frame": [[-0.17, -0.09, 1.3], [0.08, 0.1, 1.71]],
    "moves": STING_MOVES + [{"parts": ["Clavicle.r", "Scapula.r", "Humerus.r"], "pivot": xyz((-0.015, -0.03, 1.40)),
                             "keys": [[0, 0, 0, 0], [0.1, 0, 0, 0], [0.45, 0, -6, 0, 0, 0, -0.012], [2.2, 0, -6, 0, 0, 0, -0.012],
                                      [3.2, 0, -1, 0, 0, 0, -0.002]]}],
    "bands": [{"name": f"{k} nerve", "from": {**xyz(p), "group": ROOT_G[k]}, "to": {**xyz(PLEXUS_END), "group": SHOULDER_G},
               "width": 0.004, "thick": 0.004, "kind": "nerve"} for k, p in ROOTS.items()],
    "arrows": [hit("tackle", at("Clavicle.r", [0.0, 0.5, 1.0]), [0, 0, -1]),
               hit("head", at("Parietal bone.r", [0.0, 0.5, 0.6]), [1, 0, 0])],
    "impacts": [0.1], "lit": ["C5 nerve", "C6 nerve", "C7 nerve"], "hurt": ["C5 nerve", "C6 nerve", "C7 nerve"],
    "pulse": 1.2, "pin": xyz((-0.06, 0.012, 1.425)), "focus": xyz((-0.05, 0.0, 1.46)), "zoom": 0.75, "chart_t": 1.2}

# 4. Jefferson: a blow straight down on the top of the head (diving into shallow water) drives the skull onto the
# atlas, and its ring bursts: it splits front and back and the two halves spread apart. From behind and a little above.
JEFF = {
    "model": "neck", "parts": NECK, "orient": [12, 0, 180], "frame": BOX,
    "moves": [{"parts": SKULL, "pivot": xyz(COND), "keys": hold(0.1, [0, 0, 0, 0, 0, -0.003], 0.1)},
              {"parts": [], "pivot": xyz(C1_MID), "keys": hold(0.12, [0, 0, 0, 0.004, 0, 0])},
              {"parts": [], "pivot": xyz(C1_MID), "keys": hold(0.12, [0, 0, 0, -0.004, 0, 0])}],
    "tears": [brk(C1, xyz(C1_MID), [1, 0, 0], 71, groups=[2, 3], gap=0.001, chips=18)],
    "arrows": [hit("dive", at("Parietal bone.r", [1.0, 0.5, 1.0]), [0, 0, -1])],
    "impacts": [0.1], "lit": [C1], "hurt": [C1],
    "pin": at(C1, [0.0, 1.0, 0.5]), "focus": xyz(C1_MID), "zoom": 0.55, "chart_t": 1.0}

# 5. Hangman's: the head is thrown back (an arrow up under the chin), both sides of C2's back ring crack, and the
# front of C2 (its body and the dens) slides forward with the skull and the atlas, a step ahead of C3. From the LEFT side (the dens shot is from the
# right; from behind, the crack faced the camera and the muted test couldn't see it).
HANG = {
    "model": "neck", "parts": NECK, "orient": [0, 0, -90], "frame": [[-0.075, -0.12, 1.38], [0.075, 0.105, 1.71]],
    "moves": [{"parts": SKULL + [C1], "pivot": xyz(C23),
               "keys": [[0, 0, 0, 0], [0.1, 0, 0, 0], [0.3, -25, 0, 0, 0, 0, 0], [0.9, -12, 0, 0, 0, -0.007, 0],
                        [2.0, -12, 0, 0, 0, -0.007, 0]]}],
    "tears": [brk(C2, at(C2, [0.5, 0.42, 0.45], snap=False), [0, 1, 0], 81, groups=[0, 1], gap=0.004, chips=20,
                  delay=0.2)],
    "arrows": [hit("crash", at("Mandible", [0.5, 0.0, 0.0]), [0, 0.7, 0.7], length=0.045)],
    "impacts": [0.3], "lit": [C2], "hurt": [C2],
    "pin": at(C2, [0.5, 0.6, 0.5]), "focus": xyz((0, 0.022, 1.525)), "zoom": 0.5, "chart_t": 1.0}

# 6. Dens: a fall onto the forehead (an arrow from the front) snaps the peg off the top of C2, and the skull, the
# atlas and the peg tip back together, the peg clearly off its base (muted test: a small shift read as no break). From the side, the atlas see-through so the lit peg shows inside its ring.
DENS = {
    "model": "neck", "parts": NECK, "orient": [0, 0, 90], "frame": BOX,
    "moves": [{"parts": SKULL + [C1], "pivot": xyz(DENS_BASE), "keys": hold(0.12, [-14, 0, 0, 0, 0.006, 0], 0.25)}],
    "tears": [brk(C2, xyz(DENS_BASE), [0, 0, 1], 91, groups=[1, 0], gap=0.004, chips=14)],
    "arrows": [hit("fall", at("Frontal bone", [0.5, 0.0, 0.6]), [0, 1, 0])],
    "ghost": [C1], "ghost_alpha": 0.5,
    "impacts": [0.1], "lit": [C2], "hurt": [C2],
    "pin": at(C2, [0.5, 0.25, 0.6]), "focus": xyz((0, 0.012, 1.537)), "zoom": 0.38, "chart_t": 1.0}

TYPES = [
    ty("whiplash", "WHIPLASH", ["Whiplash", "rear-ended in a car"], "thud",
       ["Whiplash. Often, a car hits yours from behind,", "and your head snaps back, then forward.",
        "The muscles and ligaments in your neck can get strained."], WHIP),
    ty("disc", "HERNIATED DISC", ["Herniated disc", "pain down the arm"], "none",
       ["Herniated disc. The soft center of a disc in your neck pushes out", "and can press on a nerve root.",
        "That can send pain, tingling or numbness down your arm."], DISC),
    ty("stinger", "STINGER", ["Stinger", "a hit in football"], "thud",
       ["Stinger. In a tackle, your head gets shoved one way", "and your shoulder gets driven down.",
        "That stretches the nerves to your arm.", "It burns or goes numb, usually for seconds to minutes."], STING),
    ty("jefferson", "JEFFERSON (C1)", ["Jefferson", "C1, diving head first"], "snap",
       ["Jefferson fracture. Dive into shallow water and hit the bottom,",
        "and your skull gets driven down onto your top vertebra, the atlas.", "Its ring can burst apart."], JEFF),
    ty("hangman", "HANGMAN'S (C2)", ["Hangman's", "C2, head thrown back"], "snap",
       ["Hangman's fracture. In a crash, your head can get thrown back hard.",
        "Both sides of the back of your second vertebra crack.",
        "It's named after hangings, but today it's mostly car crashes."], HANG),
    ty("dens", "DENS (C2)", ["Dens", "C2, a fall when older"], "snap",
       ["Dens fracture. The peg on top of your second vertebra breaks.",
        "In older adults, even a simple fall can do it.",
        "To remember it: Jefferson is C1. Hangman's and the dens are both C2."], DENS),
]

ITEM = {
    "id": "fmt-types-185", "scene": "parts",
    "for": "Anyone who's been rear-ended or plays a contact sport (whiplash and stingers are the ones people have had), "
           "people with an older parent (a simple fall can break the dens), and nursing, PT, EMT and pre-med students "
           "(Jefferson, hangman's and dens fractures are named neck fractures they get tested on, and the last line is "
           "the which-vertebra memory trick). They send it to the friend who dives into the shallow end (a tease that "
           "also protects: diving into shallow water is how the Jefferson break happens) or to the football teammate "
           "who had a stinger, and students send it to a classmate before the spine exam.",
    "goal": "reach", "sports": False,
    "title": "6 ways you can hurt your neck, from whiplash to a broken C2",
    "question": "6 ways people hurt their neck. Which one have you had?",
    "hook": "6 ways you can hurt your neck. One of them starts in a swimming pool.",
    # (no hook_title_scale: the usual 104 px already fills 3 rows, and the largest 3-row size differs between the Mac's
    # fonts and CI's, so no bigger size passes the opt-in test on both)
    "hook_title": "6 WAYS YOU CAN HURT YOUR NECK",
    "intro": "Here are 6.",  # (short: the full script planned 78.7 s of the 80 s cap)
    # (whiplash is left out of the hook: its wide shot puts the skull under the title, pointer_check's hook rule)
    "flash": ["jefferson", "hangman", "stinger", "dens"], "flash_seconds": 2.0, "flash_close": True,
    "flash_hit": "snap", "hook_marks": False,  # (the hook's small names sat on the neck: pointer_check)
    "types": TYPES,
    "outro": ["Neck pain, numbness or weakness after a hard hit? Keep still and call 911.",
              "Which one have *you* had?", "Send this to the friend who dives into the shallow end."],
    "grid_title": "WAYS TO HURT YOUR NECK", "grid_title_clear_mark": True,
    "why": "Whiplash: a neck injury from rapid back-and-forth movement of the head, most often a rear-end car crash; it "
           "strains or sprains the soft tissues (muscles, ligaments) of the neck (NHS; StatPearls 'Whiplash'). "
           "Cervical disc herniation: the soft inner nucleus pulposus pushes out through the annulus and can compress a "
           "nerve root, causing radiating arm pain, numbness or tingling (cervical radiculopathy); C5-C6 and C6-C7 are "
           "the most common levels (StatPearls 'Cervical Disc Herniation'; AAOS OrthoInfo). Stinger (burner): a "
           "stretch or compression of the brachial plexus or cervical nerve roots, common in football, when the head "
           "is forced to one side and the shoulder down; burning pain or numbness down one arm that usually lasts "
           "seconds to minutes (AAOS OrthoInfo 'Burners and Stingers'; StatPearls). Jefferson fracture: a burst "
           "fracture of the ring of C1 (the atlas), front and back arches, from an axial load on the top of the head, "
           "classically diving into shallow water (StatPearls 'Jefferson Fracture'). Hangman's fracture: a fracture "
           "through both pars interarticularis of C2 (the axis), from hyperextension; named after judicial hangings, "
           "now mostly from motor vehicle crashes (StatPearls 'Hangman Fractures'). Odontoid (dens) fracture: a "
           "fracture of the dens of C2; in older adults often from a low-energy fall, frequently onto the head "
           "(StatPearls 'Odontoid Fractures').",
    "hashtags": ["#neck", "#whiplash", "#anatomy", "#nursingstudent", "#spine"],
    "sources": ["https://www.ncbi.nlm.nih.gov/books/NBK541016/",
                "https://www.ncbi.nlm.nih.gov/books/NBK546618/",
                "https://www.ncbi.nlm.nih.gov/books/NBK470570/",
                "https://www.ncbi.nlm.nih.gov/books/NBK448186/",
                "https://www.orthoinfo.org/en/diseases--conditions/burners-and-stingers/",
                "https://www.orthoinfo.org/en/diseases--conditions/herniated-disk-in-the-cervical-spine/",
                "https://www.nhs.uk/conditions/whiplash/"],
    "credit": CREDIT,
    "send": "Send this to the friend who dives into the shallow end 🏊",
    "music": "ambient-2", "line_gap": 0.32, "type_tail": 0.15, "speed": 1.1,
    "caption_first": "6 ways you can hurt your neck 🦴",
    "caption_second": "From whiplash to three named neck fractures, plus the trick for which vertebra each one breaks.",
    "youtube_title": "6 ways you can hurt your neck",
}

if __name__ == "__main__":
    (BANK / "hurt_neck.json").write_text(json.dumps([ITEM], indent=1, ensure_ascii=False) + "\n")
    print("wrote", ITEM["id"])
