"""Writes set 3 of the sequels of fmt-types-148 ("6 basic movements of your shoulder, and a main muscle behind each",
the channel's best follow rate), in exactly its format: opposite pairs, each movement numbered "i/N", the body part
really moving (keyed moves), its main mover lit red and named on screen and in the voice ("a main mover": which
muscle leads depends on position), and the closing grid of movement and main muscle.

    python scripts/moves_set3_bank.py

fmt-types-173 (banks/types/thumb_muscle_moves.json): the thumb, REBUILT from fmt-types-170 (which named no muscles and
    is never posted). Model "hand_mm" (scripts/extract_organ.py: the right forearm and hand bones with the thumb's and
    the fingers' movers). The thumb's rig is fmt-types-170's (scripts/thumb_moves_bank.py: its joint centres and the
    palm's axes, so the planes are the ones the blind check confirmed for 170).

The thumb's long tendons cross two or three moving joints, so their muscles are skinned to the thumb's bones
("skins", render/types_scene.py's skin block, Dec 25) instead of hooked between two groups: each vertex follows the
bone nearest it, blended at each joint, and the forearm and palm stay still. A label pin on a muscle rides it
("follow").

Body coordinates (z up, -y front, the right side at -x), as fmt-types-148. Points were read from the extracted meshes
(Blender, Dec 25, under the studio lock).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp_habits_bank import CREAM, note  # noqa: E402
from joints_shoulder_bank import BLUE  # noqa: E402
from moves_sequels_bank import TAIL, glow_keys, nth, slide, swings as scalar_swings, tissue, types_of, view  # noqa: E402
from thumb_moves_bank import (ABD, ARM, CMC, D1, EXT, FLEX, IP1, MC1, MCP1, MCP5, OPP, P1, PINKY, PIP5, DIP5, REST,  # noqa: E402
                              THUMB, TIP1, TIP5, end_of, swings, thumb_moves)
from value_b_bank import compact, girdle_moves, xyz  # noqa: E402
from wrist_moves_bank import HAND_ONLY, MCP, WRIST  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

POLL = "[pollicis](pˈɑːlɪsɪs)"
LONGUS, BREVIS = "[longus](lˈɔŋɡʌs)", "[brevis](bɹˈɛvɪs)"
FPL, EPL, EPB = (f"{k} pollicis {w} muscle.r" for k, w in (("Flexor", "longus"), ("Extensor", "longus"),
                                                            ("Extensor", "brevis")))
APL, APB = "Abductor pollicis longus muscle.r", "Abductor pollicis brevis muscle.r"
FPB = ["Superficial head of flexor pollicis brevis muscle.r", "Deep head of flexor pollicis brevis muscle.r"]
ADP = ["Oblique head of adductor pollicis muscle.r", "Transverse head of adductor pollicis muscle.r"]
OPP_M = "Opponens pollicis muscle.r"

# --- the skin's bones: the still forearm and palm (group 0), then the thumb's three bones (groups 1-3, thumb_moves)
ELBOW_END = np.array([-0.235, 0.02, 1.08])
STILL = [[0, xyz(WRIST), xyz(ELBOW_END)], [0, xyz(WRIST), xyz(CMC)],
         *[[0, xyz(WRIST), xyz(MCP[f])] for f in ("second", "third", "fourth", "fifth")]]
THUMB_BONES = [[1, xyz(CMC), xyz(MCP1)], [2, xyz(MCP1), xyz(IP1)], [3, xyz(IP1), xyz(TIP1)]]


def skins(muscles):
    return [{"part": m, "bones": STILL + THUMB_BONES} for m in muscles]


def on(part, at):
    """A label pin on the muscle's deformed surface, so it rides the muscle as the thumb moves."""
    return pt(part, at, follow=True)


BOX = [[-0.36, -0.13, 0.68], [-0.19, 0.01, 0.88]]   # the hand, with room for the thumb either way (as 170)
HAND_BOX = [[-0.35, -0.12, 0.72], [-0.21, 0.0, 0.86]]
FOCUS = xyz((-0.282, -0.045, 0.79))
THUMB_TIP = pt(D1, [0.5, 0.5, 0.3])  # the yellow label rides the moving thumb


def thumb_show(stops, scalar, orient, muscles, notes, bones=THUMB, zoom=0.85, chart_t=2.4, box=BOX, focus=FOCUS):
    """One movement: the thumb moving (fmt-types-170's rig), its main movers lit, skinned to the thumb's bones."""
    return {"model": "hand_mm", "parts": [*ARM, *HAND_ONLY, *muscles], "orient": list(orient), "frame": box,
            "moves": thumb_moves(stops, bones), "pin": THUMB_TIP, "focus": focus, "zoom": zoom, "chart_t": chart_t,
            "skins": skins(muscles), "clear_parts": HAND_ONLY,
            "organ": {"tissue": tissue(muscles), "glow": [glow_keys(muscles, scalar, 100)], "notes": list(notes)}}


FRONT = view(0, 6)          # the palm toward us: the thumb on our left, as you see someone else's right hand
BACK = view(168, 8)         # the back of the hand, a little from the thumb side, where the long extensors run
PALM_UP = view(90, 20, -90)  # the hand laid palm up, seen from the thumb side: abduction points the thumb up
PALM_UP_HIGH = view(90, 45, -90)  # the same from higher up: the adductor shows in the web of the thumb once it's down
OPP_VIEW = view(0, 40)      # from the front and above: the opponens on the thumb's bone and the two tips meeting both show

EXT_FROM, EXT_TO = {"b": 12}, {"b": -32, "i": -10}  # from a little across the palm to well out to the side (the muted
# test found 170's rest-to-24-degree swing the hardest step to read)
T_FLEX = (1.0, 4.2)
T_EXT = (1.0, 4.0)
T_ABD = (1.0, 4.0)
T_OPP = (0.8, 3.4)  # a short shot (three lines): the second reach must land before the names, and hold
# each shot slides its hand to one side (slide(), metres to the screen's right) so the muscles' names sit beside it on
# empty background, never over the hand
YAWS = {"flexion": (0, 0), "extension": (160, 0), "abduction": (90, -90), "adduction": (90, -90), "opposition": (0, 0)}


def placed(name, show, right):
    yaw, tip = YAWS[name]
    return slide(show, yaw, right, tip)


THUMB_SHOWS = {
    "flexion": placed("flexion", thumb_show(
        swings(REST, FLEX, T_FLEX), scalar_swings(0, 100, T_FLEX), FRONT, [*FPB, FPL],
        [note("FLEXOR\nPOLLICIS\nBREVIS", ["L3", "END"], on(FPB[0], [0.405, 0.4, 0.264]), [668, 649], CREAM),
         note("FLEXOR\nPOLLICIS\nLONGUS", ["L4", "END"], on(FPL, [0.674, 0.468, 0.316]), [668, 349], BLUE)], zoom=1.0), -0.04),
    "extension": placed("extension", thumb_show(
        swings(EXT_FROM, EXT_TO, T_EXT), scalar_swings(0, 100, T_EXT), BACK, [EPL, EPB],
        [note("EXTENSOR\nPOLLICIS\nLONGUS", ["L3", "END"], on(EPL, [0.537, 0.632, 0.356]), [398, 649], CREAM),
         note("EXTENSOR\nPOLLICIS\nBREVIS", ["L3+0.3", "END"], on(EPB, [0.611, 0.823, 0.523]), [378, 449], BLUE)], zoom=1.0), 0.06),
    "abduction": placed("abduction", thumb_show(
        swings(REST, ABD, T_ABD), scalar_swings(0, 100, T_ABD), PALM_UP, [APB, APL],
        [note("ABDUCTOR\nPOLLICIS\nBREVIS", ["L3", "END"], on(APB, [0.691, 0.462, 0.729]), [277, 420], CREAM),
         note("ABDUCTOR\nPOLLICIS\nLONGUS", ["L4", "END"], on(APL, [0.084, 0.181, 0.08]), [705, 569], BLUE)],
        box=HAND_BOX, zoom=1.1), 0.015),
    "adduction": placed("adduction", thumb_show(
        swings(ABD, REST, T_ABD), scalar_swings(100, 0, T_ABD), PALM_UP_HIGH, ADP,
        [note("ADDUCTOR\nPOLLICIS", ["L3", "END"], on(ADP[1], [0.688, 0.658, 0.314]), [286, 647], CREAM)],
        box=HAND_BOX, zoom=0.95), 0.015),
    "opposition": placed("opposition", thumb_show(
        swings(REST, OPP, T_OPP, out=1.2), scalar_swings(0, 100, T_OPP, out=1.2), OPP_VIEW, [OPP_M],
        [note("OPPONENS\nPOLLICIS", ["L3", "END"], on(OPP_M, [0.551, 0.62, 0.527]), [484, 467], CREAM)],
        bones=THUMB + PINKY, zoom=1.0), 0.045),
}


def thumb_lines():
    k = 5
    return {
        "flexion": [f"{nth(1, k)}, flexion.", "Your thumb bends in, across your palm.",
                    f"A main mover is the flexor {POLL} {BREVIS}.", f"The flexor {POLL} {LONGUS} helps, and bends the tip."],
        "extension": [f"{nth(2, k)}, extension.", "Now the opposite: your thumb swings back out to the side.",
                      f"Main movers are the extensor {POLL} {LONGUS} and {BREVIS}."],
        "abduction": [f"{nth(3, k)}, abduction.", "Your thumb lifts forward, away from your palm.",
                      f"A main mover is the abductor {POLL} {BREVIS},", f"with help from the abductor {POLL} {LONGUS}."],
        "adduction": [f"{nth(4, k)}, adduction.", "The opposite: your thumb comes back beside your index finger.",
                      f"A main mover is the adductor {POLL}."],
        "opposition": [f"{nth(5, k)}, opposition.", "Your thumb turns to meet your pinky.",
                       f"A main mover is the [opponens](əpˈoʊnənz) {POLL}."],
    }


THUMB_CHART = {"flexion": ["1/5 FLEXION", "Flexion", "flexor pollicis", "brevis, longus"],
               "extension": ["2/5 EXTENSION", "Extension", "extensor pollicis", "longus, brevis"],
               "abduction": ["3/5 ABDUCTION", "Abduction", "abductor pollicis", "brevis"],
               "adduction": ["4/5 ADDUCTION", "Adduction", "adductor pollicis"],
               "opposition": ["5/5 OPPOSITION", "Opposition", "opponens pollicis"]}
THUMB_PLACES = {"flexion": [[540, 540], 1], "extension": [[512, 410], 1], "abduction": [[460, 460], 1], "adduction": [[860, 460], -1], "opposition": [[540, 640], -1]}  # pointer_check layout: no line crosses a label

SEND = "Send this to your A&P study partner 👍"
THUMB_WHY = ("The thumb's carpometacarpal (CMC) joint, between the trapezium and the first metacarpal, is a saddle joint. "
             "Because the thumb sits turned about 90 degrees from the fingers, its movements are named in their own "
             "planes: flexion moves it across the palm and extension back out to the side, in the plane of the palm; "
             "abduction moves it forward, away from the palm, and adduction brings it back beside the index finger. Opposition brings the thumb's "
             "tip to a fingertip. Main movers: flexion, the flexor pollicis brevis (with the flexor pollicis longus, "
             "which also bends the tip); extension, the extensor pollicis longus and brevis; abduction, the abductor "
             "pollicis brevis (with the longus); adduction, the adductor pollicis; opposition, the opponens pollicis.")
THUMB_WHO = ("A&P, nursing, OT and PT students who have to name the thumb's movements and the muscle behind each for a "
             "practical, plus anyone who tries each one along with the video.")

THUMB_ITEM = {
    "id": "fmt-types-173", "scene": "parts",
    "for": THUMB_WHO + " Two opposite pairs and opposition, each shown on a real 3D hand with its main mover glowing "
                       "and the thumb moving; the closing grid (movement and main muscle) is the study sheet. They send "
                       "it to their A&P study partner.",
    "title": "5 basic movements of your thumb, and a main muscle behind each",
    "question": "5 thumb movements. Can you name the muscle behind each one?",
    "hook": "Five basic thumb moves. Learn a main muscle behind each.", "hook_title": "5 THUMB MOVEMENTS",
    "intro": "Here are the 5 movements of your thumb.", "skip_intro": True,
    "flash": ["flexion", "abduction", "opposition", "extension"],
    "types": types_of(THUMB_CHART, thumb_lines(), THUMB_SHOWS, THUMB_PLACES),
    "outro": [SEND.rsplit(" ", 1)[0] + "."],
    "grid_title": "THUMB MOVEMENTS AND THEIR MAIN MOVERS", "why": THUMB_WHY,
    "hashtags": ["#anatomy", "#thumb", "#anatomyandphysiology", "#occupationaltherapy", "#physicaltherapy"],
    "sources": ["https://teachmeanatomy.info/upper-limb/muscles/hand/",
                "https://www.kenhub.com/en/library/anatomy/thenar-muscles",
                "https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs"],
    "credit": CREDIT, "send": SEND, "music": "lofi-3",
    "caption_first": "5 basic ways your thumb moves, and a main muscle behind each one 👍",
    "caption_second": "Two pairs of opposite movements, plus opposition. These are main movers, not the only muscles "
                      "involved.",
    "caption_extra": "Follow for the next one 👀", **TAIL}

# ==================================================================================================== fmt-types-174
# The shoulder blade on fmt-types-86's girdle rig (value_b_bank.girdle: the collarbone turns at the breastbone, the blade
# rides its outer end round the ribs and turns in its own plane, the arm bone hangs from it), on model "scapula_mm" (the
# right girdle and arm bone, the neck and back vertebrae, the right ribs and every blade mover). girdle_moves() gives
# group 1 the collarbone, 2 the blade, 3 the arm bone. The movers are skinned: their still end to the spine, skull or
# ribs, their moving end to the blade (and the upper trapezius's to the collarbone too), with a long, soft blend
# ("soft" 0.025) so each one stretches along its whole length instead of folding in the middle.
PH_TRAP = "[trapezius](tɹəpˈiːziəs)"
PH_LEV = "[levator scapulae](lᵻvˈeɪɾɚ skˈæpjʊliː)"
PH_RHOM = "[rhomboids](ɹˈɑːmbɔɪdz)"
PH_SERR = "[serratus anterior](sɛɹˈeɪɾəs ænˈtɪɹiɚ)"
UTRAP, MTRAP, LTRAP = (f"{w} trapezius muscle.r" for w in ("Upper", "Middle", "Lower"))
LEV, RMAJ, RMIN = "Levator scapulae muscle.r", "Rhomboid major muscle.r", "Rhomboid minor muscle.r"
SERR, PECMIN = "Serratus anterior muscle.r", "Pectoralis minor muscle.r"
RHOMB = [RMAJ, RMIN]
GIRDLE_BONES = ["Clavicle.r", "Scapula.r", "Humerus.r"]
BACK_BONES = (["Occipital bone", "Parietal bone.l", "Parietal bone.r", "Temporal bone.l", "Temporal bone.r", "Atlas (C1)",
               "Axis (C2)"] + [f"Vertebra C{i}" for i in range(3, 8)] + [f"Vertebra T{i}" for i in range(1, 13)]
              + [f"{w} rib.r" for w in ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth",
                                         "Ninth", "Tenth", "Eleventh", "Twelfth")])  # (no breastbone: with the right ribs only
# it floated beside the spine in the views from behind)
# the skins' bones (body coordinates, read from the scapula_mm meshes): still ones on the spine, skull and ribs
SPINE = [0, xyz((0.0, 0.07, 1.1)), xyz((0.0, 0.06, 1.47))]
NECK_UP = [0, xyz((0.0, 0.05, 1.47)), xyz((0.0, 0.07, 1.6))]
CERV_TP = [0, xyz((-0.03, 0.02, 1.45)), xyz((-0.038, 0.016, 1.54))]  # the neck's side, where the levator starts
RIB_SIDE = [0, xyz((-0.14, 0.0, 1.17)), xyz((-0.1, -0.01, 1.4))]
RIB_BACK = [0, xyz((-0.12, 0.06, 1.17)), xyz((-0.08, 0.07, 1.38))]
RIB_FRONT = [0, xyz((-0.09, -0.075, 1.26)), xyz((-0.1, -0.07, 1.33))]
MEDIAL = [2, xyz((-0.0705, 0.0858, 1.3984)), xyz((-0.0948, 0.1012, 1.2561))]   # the blade's inner edge to its tip
SPINE_S = [2, xyz((-0.072, 0.09, 1.39)), xyz((-0.155, 0.04, 1.415))]           # its spine, out to the acromion
SUP_ANGLE = [2, xyz((-0.072, 0.086, 1.398)), xyz((-0.078, 0.09, 1.388))]
CORACOID = [2, xyz((-0.13, 0.0, 1.392)), xyz((-0.135, 0.004, 1.397))]
CLAV_LAT = [1, xyz((-0.106, 0.012, 1.411)), xyz((-0.1516, 0.0339, 1.418))]  # the collarbone's outer third
BLADE_SKIN = {UTRAP: [NECK_UP, SPINE, CLAV_LAT, SPINE_S],  # its outer end rides the collarbone and acromion (without
              # the collarbone it stopped short of the bone, Dec 25 review)
              MTRAP: [SPINE, SPINE_S], LTRAP: [SPINE, SPINE_S],
              LEV: [CERV_TP, SUP_ANGLE], RMAJ: [SPINE, MEDIAL], RMIN: [SPINE, MEDIAL],
              SERR: [RIB_SIDE, RIB_BACK, MEDIAL], PECMIN: [RIB_FRONT, CORACOID]}


BLADE_SOFT = {UTRAP: 0.045}  # the upper trapezius bends over a longer stretch (at 0.025 its outer edge folded into a beak
# at the acromion on the upward turn)


PROT_LIFT = 0.024  # metres the blade lifts off the ribs at full protraction (fmt-types-86's rig let it sink into them,
# Dec 25 review: the serratus and rib ends showed through its back)
DEPR_LIFT = 0.006  # and at full depression (the ribs ran into it a little as it dropped)
LIFT_DIR = np.array([-0.78, 0.62, 0.0]) / np.linalg.norm([-0.78, 0.62, 0.0])  # out of the rib cage, at the blade


def lifted_girdle(p, lift=PROT_LIFT):
    """value_b_bank.girdle with the blade (and the arm on it) lifted out of the rib cage as it protracts, so it rides
    over the ribs and the serratus instead of through them; the collarbone re-aims at the lifted acromion."""
    from value_b_bank import AC as G_AC, SC as G_SC, about as ab, at as at_, girdle
    g = girdle(p)
    d = (lift * max(0.0, p.get("prot", 0.0)) / 24 + DEPR_LIFT * max(0.0, -p.get("elev", 0.0)) / 12) * LIFT_DIR
    t = np.eye(4)
    t[:3, 3] = d
    a0 = at_(g["blade"], G_AC)
    u, v = a0 - G_SC, a0 + d - G_SC
    u, v = u / np.linalg.norm(u), v / np.linalg.norm(v)
    ax, c = np.cross(u, v), float(u @ v)
    k = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    r = np.eye(3) + k + k @ k / (1 + c)
    return {"clav": ab(G_SC, r) @ g["clav"], "blade": t @ g["blade"], "arm": t @ g["arm"]}


def lifted_moves(stops):
    from value_b_bank import AC as G_AC, ARM_FRAME, GH as G_GH, SC as G_SC, move
    return [move(["Clavicle.r"], lambda q: lifted_girdle(q)["clav"], G_SC, stops),
            move(["Scapula.r"], lambda q: lifted_girdle(q)["blade"], G_AC, stops),
            move(["Humerus.r"], lambda q: lifted_girdle(q)["arm"], G_GH, stops, frame=ARM_FRAME)]


def blade_show(stops, scalar, peak, orient, muscles, notes, box, focus, zoom=0.85, chart_t=2.4, ghost=(), bones=None,
               lifted=False):
    """One shoulder blade movement: the girdle moving (fmt-types-86's rig), its main movers lit and skinned."""
    s = {"model": "scapula_mm", "parts": [*(bones or BACK_BONES), *GIRDLE_BONES, *muscles], "orient": list(orient), "frame": box,
         "moves": lifted_moves(stops),  # = girdle_moves, plus the lift off the ribs when protracted or depressed
         "pin": pt("Scapula.r", [0.45, 1.0, 0.45]),
         "focus": xyz(focus), "zoom": zoom, "chart_t": chart_t, "clear_parts": ["Scapula.r", "Clavicle.r"],
         "skins": [{"part": m, "bones": BLADE_SKIN[m], "soft": BLADE_SOFT.get(m, 0.025)} for m in muscles],
         "organ": {"tissue": tissue(muscles), "glow": [glow_keys(muscles, scalar, peak)], "notes": list(notes)}}
    if ghost:
        s["ghost"], s["ghost_alpha"] = list(ghost), 0.14
    return s


def girdle_swings(rest, peak, starts, out=1.1, back=1.0):
    """swings() for girdle poses, and the matching 0-100 strength for the glow."""
    return swings(rest, peak, starts, out, back), scalar_swings(0, 100, starts, out, back)


G_BOX = [[-0.22, -0.02, 1.15], [0.04, 0.14, 1.66]]  # the blade with the neck above it (the upper trapezius and levator)
G_OVER = [[-0.3, -0.02, 1.15], [0.04, 0.14, 1.7]]
G_NECK = [[-0.2, -0.04, 1.28], [0.04, 0.12, 1.66]]  # the shrug: the neck and shoulder only (the whole rib cage dwarfed it)
NECK_BONES = [b for b in BACK_BONES if not b.endswith(" rib.r")
              and not any(b == f"Vertebra T{i}" for i in range(7, 13))] + ["First rib.r", "Second rib.r", "Third rib.r"]
ELEV, DEPR, PROT, RETR, TIPPED = {"elev": 18}, {"elev": -8}, {"prot": 24}, {"prot": -10}, {"up": 26, "arm": 56}  # (depression
# and retraction a little smaller: past these the first rib met the collarbone and the rhomboid minor the blade)
ST_ELEV, SC_ELEV = girdle_swings(REST_G := {}, ELEV, (1.0, 4.2))
ST_DEPR, SC_DEPR = girdle_swings({"elev": 8}, DEPR, (1.0, 4.0))  # from a little raised: the drop reads (muted test)
ST_PROT, SC_PROT = girdle_swings(REST_G, PROT, (1.0, 4.2))
ST_RETR, SC_RETR = girdle_swings(REST_G, RETR, (1.0, 4.0))
ST_UP, SC_UP = girdle_swings(REST_G, TIPPED, (1.0, 4.4), out=1.4)
ST_DOWN, _ = girdle_swings(TIPPED, REST_G, (1.0, 4.4), out=1.4)
SC_DOWN = scalar_swings(0, 100, (1.0, 4.4), 1.4)

BLADE_SHOWS = {
    "elevation": blade_show(ST_ELEV, SC_ELEV, 100, view(125, 10), [UTRAP, LEV],  # behind the side: the levator in front of the trapezius
                            [note("UPPER\nTRAPEZIUS", ["L3", "END"], on(UTRAP, [0.714, 0.601, 0.327]), [686, 487], CREAM),
                             note("LEVATOR\nSCAPULAE", ["L4", "END"], on(LEV, [0.751, 0.131, 0.595]), [684, 347], BLUE)],
                            G_NECK, (-0.08, 0.06, 1.46), bones=NECK_BONES),
    "depression": blade_show(ST_DEPR, SC_DEPR, 100, view(195, 12), [LTRAP],
                             [note("LOWER\nTRAPEZIUS", ["L4", "END"], on(LTRAP, [0.707, 0.72, 0.725]), [646, 547], CREAM)],
                             G_BOX, (-0.07, 0.08, 1.33)),
    "protraction": blade_show(ST_PROT, SC_PROT, 100, view(150, 55), [SERR],  # from behind and above: the slide round the ribs
                              [note("SERRATUS\nANTERIOR", ["L3", "END"], on(SERR, [0.596, 0.632, 0.883]), [746, 547], CREAM)],
                              G_BOX, (-0.1, 0.04, 1.33)),
    "retraction": blade_show(ST_RETR, SC_RETR, 100, view(180, 35), [*RHOMB, MTRAP],
                             [note("RHOMBOIDS", ["L3", "END"], on(RMAJ, [0.582, 0.729, 0.453]), [729, 545], CREAM),
                              note("MIDDLE\nTRAPEZIUS", ["L4", "END"], on(MTRAP, [0.739, 0.794, 0.531]), [626, 427], BLUE)],
                             G_BOX, (-0.06, 0.09, 1.36)),
    "upward": blade_show(ST_UP, SC_UP, 100, view(172, 5), [UTRAP, LTRAP, SERR],
                         [note("TRAPEZIUS", ["L3", "END"], on(LTRAP, [0.707, 0.72, 0.725]), [683, 665], CREAM),
                          note("SERRATUS\nANTERIOR", ["L4", "END"], on(SERR, [0.144, 0.603, 0.36]), [676, 507], BLUE)],
                         G_OVER, (-0.12, 0.06, 1.4)),
    "downward": blade_show(ST_DOWN, SC_DOWN, 100, view(200, 10), [*RHOMB, LEV],
                           [note("RHOMBOIDS", ["L3", "END"], on(RMAJ, [0.618, 0.528, 0.563]), [639, 705], CREAM),
                            note("LEVATOR\nSCAPULAE", ["L3+0.4", "END"], on(LEV, [0.566, 0.559, 0.357]), [584, 587], BLUE)],
                           G_OVER, (-0.1, 0.07, 1.38)),
}


def blade_lines():
    return {
        "elevation": [f"{nth(1, 6)}, elevation.", "Your shoulder blade lifts up, like a shrug.",
                      f"Main movers are your upper {PH_TRAP}", f"and your {PH_LEV}."],
        "depression": [f"{nth(2, 6)}, depression.", "The opposite: your shoulder blade pulls down.",
                       "Gravity does much of this,", f"and your lower {PH_TRAP} can pull it down too."],
        "protraction": [f"{nth(3, 6)}, protraction.", "Your shoulder blade slides forward around your ribs, like a punch.",
                        f"A main mover is your {PH_SERR},", "on the side of your ribs."],
        "retraction": [f"{nth(4, 6)}, retraction.", "The opposite: your shoulder blades squeeze back together.",
                       f"Main movers are your {PH_RHOM}", f"and your middle {PH_TRAP}."],
        "upward": [f"{nth(5, 6)}, upward rotation.", "As your arm lifts out to the side, your shoulder blade turns its socket up.",
                   f"Main movers are your {PH_TRAP} and your {PH_SERR},", "working together."],
        "downward": [f"{nth(6, 6)}, downward rotation.", "The opposite: it turns back down as you pull your arm down.",
                     f"Your {PH_RHOM} and {PH_LEV} can turn it down.", "In an easy lowering, gravity helps bring it down."],
    }


BLADE_CHART = {"elevation": ["1/6 ELEVATION", "Elevation", "upper trapezius,", "levator scapulae"],
               "depression": ["2/6 DEPRESSION", "Depression", "gravity,", "lower trapezius"],
               "protraction": ["3/6 PROTRACTION", "Protraction", "serratus anterior"],
               "retraction": ["4/6 RETRACTION", "Retraction", "rhomboids,", "middle trapezius"],
               "upward": ["5/6 UPWARD", "Upward rot.", "trapezius,", "serratus anterior"],
               "downward": ["6/6 DOWNWARD", "Downward rot.", "rhomboids,", "levator scapulae"]}
BLADE_PLACES = {"elevation": [[580, 640], 1], "depression": [[460, 470], 1], "protraction": [[490, 340], 1], "retraction": [[460, 340], 1], "upward": [[540, 340], 1], "downward": [[420, 470], 1]}  # pointer_check layout: no line crosses a label
BLADE_WHY = ("The shoulder blade (scapula) glides on the back of the rib cage, carried by the collarbone. Elevation lifts "
             "it (a shrug): the upper trapezius and the levator scapulae. Depression lowers it: largely gravity, helped "
             "actively by the lower trapezius and the pectoralis minor. Protraction slides it forward around the ribs: the serratus "
             "anterior. Retraction pulls it back toward the spine: the rhomboids and the middle trapezius. Upward "
             "rotation turns the socket up as the arm lifts: the trapezius (upper and lower fibers) and the serratus "
             "anterior. Downward rotation turns it back down: gravity helps, and the rhomboids and the levator "
             "scapulae (with the pectoralis minor) can pull it there. These are main movers, not the only muscles involved.")
BLADE_ITEM = {
    "id": "fmt-types-174", "scene": "parts",
    "for": "Gym-goers, physical-therapy, nursing and A&P students who have to name the shoulder blade's six movements "
           "and the muscle behind each. Three opposite pairs, each shown on a real 3D shoulder blade with its main "
           "mover glowing and the blade moving; the closing grid (movement and main muscle) is the study sheet. They "
           "send it to their A&P study partner.",
    "title": "6 basic movements of your shoulder blade, and a main muscle behind each",
    "question": "6 shoulder blade movements. Can you name the muscle behind each one?",
    "hook": "Six basic shoulder blade moves. Learn a main muscle behind each.", "hook_title": "6 SHOULDER BLADE MOVES",
    "intro": "Here are the 6 movements of your shoulder blade.", "skip_intro": True,
    "flash": ["elevation", "protraction", "retraction", "upward"],
    "types": types_of(BLADE_CHART, blade_lines(), BLADE_SHOWS, BLADE_PLACES),
    "outro": ["Send this to your A&P study partner."],
    "grid_title": "SHOULDER BLADE MOVEMENTS AND THEIR MAIN MOVERS", "why": BLADE_WHY,
    "hashtags": ["#anatomy", "#scapula", "#anatomyandphysiology", "#physicaltherapy", "#gymtok"],
    "sources": ["https://www.kenhub.com/en/library/anatomy/scapulothoracic-joint",
                "https://www.kenhub.com/en/library/anatomy/trapezius-muscle",
                "https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs"],
    "credit": CREDIT, "send": "Send this to your A&P study partner 💪", "music": "lofi-3",
    "caption_first": "6 basic ways your shoulder blade moves, and a main muscle behind each one 💪",
    "caption_second": "Three pairs of opposite movements. These are main movers, not the only muscles involved.",
    "caption_extra": "Follow for the next one 👀", **TAIL}

# ==================================================================================================== fmt-types-175
# The jaw on model "jaw_mm" (the skull, both sides' teeth and chewing muscles, the hyoid). One group: the lower jaw and
# its teeth, turning about the line through both condyles (opening, + chin down and back) and gliding forward on the
# joint's slope as it opens wide; side to side it turns about one condyle (+ the chin to the LEFT, about the left
# condyle, so the right condyle swings forward). Muscles are skinned between the skull (still) and the jaw.
COND_R, COND_L = np.array([-0.0422, -0.008, 1.5767]), np.array([0.0422, -0.008, 1.5767])
COND = (COND_R + COND_L) / 2
LOWER_TEETH = [f"Lower {t}.{s}" for s in ("l", "r") for t in ("medial incisor", "lateral incisor", "canine",
                                                               "first premolar", "second premolar", "first molar tooth",
                                                               "second molar tooth")]
UPPER_TEETH = [t.replace("Lower", "Upper") for t in LOWER_TEETH]
JAW = ["Mandible", *LOWER_TEETH]
SKULL_B = ["Frontal bone", "Parietal bone.l", "Parietal bone.r", "Occipital bone", "Temporal bone.l", "Temporal bone.r",
           "Sphenoid bone", "Zygomatic bone.l", "Zygomatic bone.r", "Maxilla.l", "Maxilla.r", "Nasal bone.l",
           "Nasal bone.r", "Vomer", "Ethmoid bone", "Lacrimal bone.l", "Lacrimal bone.r", "Palatine bone.l",
           "Palatine bone.r", "Hyoid bone", *UPPER_TEETH]


def jaw_pose(p):
    """The lower jaw's 4x4 for {"open": degrees, "fwd": metres forward, "side": degrees (+ chin to the left)}."""
    from value_b_bank import about as ab, rot as rt, X as XX, Z as ZZ
    o = p.get("open", 0.0)
    glide = p.get("fwd", 0.0) + 0.006 * max(0.0, o) / 25  # wide opening slides the condyles forward
    m = ab(COND, rt(XX, o), (0, -glide, -0.002 * max(0.0, o) / 25))
    sd = p.get("side", 0.0)
    if sd:
        m = ab(COND_L if sd > 0 else COND_R, rt(ZZ, sd)) @ m
    return m


def jaw_moves(stops):
    from value_b_bank import keys_for
    return [{"parts": JAW, "pivot": xyz(COND), "keys": keys_for(jaw_pose, stops, COND)}]


def jside(side, pts):
    """Mirror points [x, y, z] to the left side when side is 'l'."""
    return [[(-x if side == "l" else x), y, z] for x, y, z in pts]


def jbones(name, side="r"):
    """Each jaw muscle's skin: still bones where it starts on the skull or hyoid, the jaw's bones where it ends."""
    still, moving = {"lpt": ([(-0.024, -0.031, 1.558), (-0.024, -0.03, 1.583)], [(-0.04, -0.009, 1.57), (-0.042, -0.009, 1.578)]),
                     "mpt": ([(-0.017, -0.033, 1.565), (-0.02, -0.026, 1.576)], [(-0.034, -0.017, 1.528), (-0.036, -0.011, 1.535)]),
                     "mas": ([(-0.058, -0.05, 1.572), (-0.06, -0.012, 1.578)], [(-0.045, -0.042, 1.514), (-0.046, -0.01, 1.52)]),
                     "tem": ([(-0.068, -0.04, 1.63), (-0.066, 0.04, 1.63)], [(-0.042, -0.044, 1.548), (-0.042, -0.034, 1.562)]),
                     "dig": ([(-0.014, -0.036, 1.502), (-0.016, -0.03, 1.502)], [(-0.006, -0.07, 1.502), (-0.006, -0.064, 1.502)])}[name]
    a, b = jside(side, still), jside(side, moving)
    return [[0, xyz(a[0]), xyz(a[1])], [1, xyz(b[0]), xyz(b[1])]]


MUSCLES_OF = {"lpt": ["Superior head of lateral pterygoid muscle", "Inferior head of lateral pterygoid muscle"],
              "mpt": ["Medial pterygoid muscle"], "mas": ["Superficial part of masseter muscle", "Deep part of masseter muscle"],
              "tem": ["Temporalis muscle"], "dig": ["Anterior belly of digastric muscle"]}


def jaw_muscles(names, sides=("r",)):
    return [(f"{m}.{s}", k, s) for k in names for s in sides for m in MUSCLES_OF[k]]


def jaw_show(stops, scalar, orient, lit, notes, zoom=0.9, chart_t=2.4, box=None, focus=(-0.03, -0.04, 1.55), ghost=(),
             soft=0.01):
    ms = [m for m, _, _ in lit]
    s = {"model": "jaw_mm", "parts": [*SKULL_B, *JAW, *ms], "orient": list(orient),
         "frame": box or [[-0.08, -0.1, 1.49], [0.08, 0.06, 1.67]], "moves": jaw_moves(stops),
         "pin": pt("Mandible", [0.5, 0.0, 0.2]), "focus": xyz(focus), "zoom": zoom, "chart_t": chart_t,
         "clear_parts": ["Mandible", "Maxilla.r", "Maxilla.l"],
         "skins": [{"part": m, "bones": jbones(k, sd), "soft": soft} for m, k, sd in lit],
         "organ": {"tissue": tissue(ms), "glow": [glow_keys(ms, scalar, 100)], "notes": list(notes)}}
    if ghost:
        s["ghost"], s["ghost_alpha"] = list(ghost), 0.3
    return s


OPEN, SHUT, FWD_J, LEFT = {"open": 24}, {}, {"fwd": 0.009, "open": 5}, {"side": 9, "open": 4}  # (protrusion drops
# the jaw a little so the lower teeth clear the upper ones; with the teeth shut they ran into each other)
T_J = (1.0, 4.0)
JAW_SIDE = view(90, 5)          # from the right side
JAW_SEE = view(75, -12)
JAW_TIGHT = [[-0.075, -0.09, 1.49], [0.0, 0.03, 1.61]]  # the jaw and its joint: the pterygoids read bigger         # from the side and a little below and in front, the bones in front of the pterygoids see-through
JAW_SEE2 = view(105, -8)        # the same from a little behind
SEE_THROUGH = ["Mandible", "Zygomatic bone.r", "Temporal bone.r", "Maxilla.r", "Sphenoid bone"]
JAW_FRONT_LOW = view(180, -60)  # from behind and below: the jaw's arch swings to its left and the right pterygoids show
# big inside it, through the see-through bones (from the front they hid behind the upper jaw)
SEE_ACROSS = SEE_THROUGH + ["Maxilla.l", "Zygomatic bone.l", "Temporal bone.l", "Palatine bone.l", "Palatine bone.r",
                            "Hyoid bone"]  # (seen from below, the hyoid crossed the pterygoids' dot)
JAW_FRONT_BOX = [[-0.07, -0.1, 1.49], [0.07, 0.0, 1.6]]
JAW_SHOWS = {
    "depression": jaw_show(swings(SHUT, OPEN, T_J), scalar_swings(0, 100, T_J), JAW_SEE, jaw_muscles(["lpt", "dig"]),
                           [note("LATERAL\nPTERYGOID", ["L4", "END"], on(MUSCLES_OF["lpt"][1] + ".r", [0.665, 0.341, 0.486]), [270, 687], CREAM),
                            note("DIGASTRIC", ["L4+0.8", "END"], on(MUSCLES_OF["dig"][0] + ".r", [0.368, 0.195, 0.064]), [379, 1065], BLUE)], ghost=SEE_THROUGH,
                           box=JAW_TIGHT, focus=(-0.035, -0.035, 1.55), zoom=0.85),
    "elevation": jaw_show(swings(OPEN, SHUT, T_J), scalar_swings(0, 100, T_J),  # (brightest as it contracts)
                          JAW_SIDE, jaw_muscles(["mas", "tem"]),
                          [note("MASSETER", ["L3", "END"], on(MUSCLES_OF["mas"][0] + ".r", [0.561, 0.439, 0.488]), [318, 1065], CREAM),
                           note("TEMPORALIS", ["L3+0.4", "END"], on("Temporalis muscle.r", [0.191, 0.459, 0.658]), [702, 285], BLUE)]),
    "protrusion": jaw_show(swings(SHUT, FWD_J, T_J), scalar_swings(0, 100, T_J), JAW_SEE2, jaw_muscles(["lpt"], ("r", "l")),
                           [note("LATERAL\nPTERYGOID", ["L3", "END"], on(MUSCLES_OF["lpt"][1] + ".r", [0.665, 0.341, 0.486]), [290, 607], CREAM)], ghost=SEE_THROUGH,
                           box=JAW_TIGHT, focus=(-0.035, -0.03, 1.56), zoom=0.85),
    "retrusion": jaw_show(swings(FWD_J, SHUT, T_J), scalar_swings(0, 100, T_J), view(62, 2), jaw_muscles(["tem"]),
                          [{**note("TEMPORALIS\n(BACK FIBERS)", ["L3", "END"], on("Temporalis muscle.r", [0.06, 0.838, 0.756]), [382, 347], CREAM),
                            "zone": {"axis": 1, "min": 0.7}}],  # the dot on the back (posterior) fibres: the back fifth
                          box=[[-0.08, -0.09, 1.49], [0.0, 0.06, 1.67]], focus=(-0.05, -0.01, 1.58), zoom=0.95),  # its back edge in frame
    "side": jaw_show(swings(SHUT, LEFT, T_J), scalar_swings(0, 100, T_J), JAW_FRONT_LOW, jaw_muscles(["mpt", "lpt"]),
                     [note("RIGHT\nPTERYGOIDS", ["L3", "END"], on("Medial pterygoid muscle.r", [0.314, 0.599, 0.433]), [421, 787], CREAM)], ghost=SEE_ACROSS,
                     box=JAW_FRONT_BOX, focus=(-0.01, -0.05, 1.54), zoom=0.85),
}
PH_PTER = "[pterygoid](tˈɛɹɪɡɔɪd)"
PH_DIG = "[digastric](daɪɡˈæstɹɪk)"
PH_MASS = "[masseter](mˈæsətɚ)"
PH_TEMP = "[temporalis](tˌɛmpɚɹˈælɪs)"


def jaw_lines():
    return {
        "depression": [f"{nth(1, 5)}, depression.", "Your jaw drops, and your mouth opens.",
                       "Gravity does much of the work.", f"The lateral {PH_PTER} and the {PH_DIG}, under your chin, help pull it open."],
        "elevation": [f"{nth(2, 5)}, elevation.", "The opposite: your jaw closes.",
                      f"Main movers are the {PH_MASS} and the {PH_TEMP}."],
        "protrusion": [f"{nth(3, 5)}, protrusion.", "Your jaw slides forward.",
                       f"A main mover is the lateral {PH_PTER}, on both sides."],
        "retrusion": [f"{nth(4, 5)}, retrusion.", "The opposite: your jaw slides back.",
                      f"A main mover is the back part of the {PH_TEMP}."],
        "side": [f"{nth(5, 5)}, side to side.", "Your jaw slides over to one side.",
                 f"To go left, main movers are the {PH_PTER} muscles on the right side."],
    }


JAW_CHART = {"depression": ["1/5 DEPRESSION", "Depression", "gravity, lat. pterygoid,", "digastric"],
             "elevation": ["2/5 ELEVATION", "Elevation", "masseter,", "temporalis"],
             "protrusion": ["3/5 PROTRUSION", "Protrusion", "lateral pterygoids"],
             "retrusion": ["4/5 RETRUSION", "Retrusion", "temporalis", "(back fibers)"],
             "side": ["5/5 SIDE TO SIDE", "Side to side", "opposite-side", "pterygoids"]}
JAW_PLACES = {"depression": [[500, 400], 1], "elevation": [[572, 820], 1], "protrusion": [[500, 400], 1], "retrusion": [[540, 940], -1], "side": [[860, 460], -1]}  # pointer_check layout: no line crosses a label
JAW_WHY = ("The lower jaw (mandible) moves at the temporomandibular joints. Depression opens the mouth: mostly gravity, "
           "helped by the lateral pterygoid, the digastric, the mylohyoid and the geniohyoid. Elevation closes it: the "
           "masseter and the temporalis (with the medial pterygoid). Protrusion slides the jaw forward: the lateral "
           "pterygoids (with the medial pterygoids). Retrusion slides it back: the posterior fibers of the temporalis. "
           "Side to side (lateral excursion): moving the jaw to the left is done mainly by the RIGHT medial and lateral "
           "pterygoids, helped by the left temporalis. These are main movers, not the only muscles involved.")
JAW_ITEM = {
    "id": "fmt-types-175", "scene": "parts",
    "for": "Dental, nursing, PT and A&P students who have to name the jaw's movements and the muscle behind each. Two "
           "opposite pairs and side to side, each shown on a real 3D skull with its main mover glowing and the jaw "
           "moving; the closing grid (movement and main muscle) is the study sheet. They send it to their A&P study "
           "partner.",
    "title": "5 basic movements of your jaw, and a main muscle behind each",
    "question": "5 jaw movements. Can you name the muscle behind each one?",
    "hook": "Five basic jaw moves. Learn a main muscle behind each.", "hook_title": "5 JAW MOVEMENTS",
    "intro": "Here are the 5 movements of your jaw.", "skip_intro": True,
    "flash": ["depression", "elevation", "protrusion", "side"],
    "types": types_of(JAW_CHART, jaw_lines(), JAW_SHOWS, JAW_PLACES),
    "outro": ["Send this to your A&P study partner."],
    "grid_title": "JAW MOVEMENTS AND THEIR MAIN MOVERS", "why": JAW_WHY,
    "hashtags": ["#anatomy", "#jaw", "#anatomyandphysiology", "#dentalstudent", "#tmj"],
    "sources": ["https://teachmeanatomy.info/head/joints/temporomandibular/",
                "https://www.kenhub.com/en/library/anatomy/the-temporomandibular-joint",
                "https://openstax.org/books/anatomy-and-physiology-2e/pages/11-3-axial-muscles-of-the-head-neck-and-back"],
    "credit": CREDIT, "send": "Send this to your A&P study partner 🦷", "music": "lofi-3",
    "caption_first": "5 basic ways your jaw moves, and a main muscle behind each one 🦷",
    "caption_second": "Two pairs of opposite movements, plus side to side. These are main movers, not the only muscles "
                      "involved.",
    "caption_extra": "Follow for the next one 👀", **TAIL}

# ==================================================================================================== fmt-types-176
# The four fingers on model "hand_mm": each finger's three bones turn at its knuckles (MCP, PIP, DIP; centres read from
# the meshes, halfway between one bone's far end and the next one's near end), bending about the line across the
# knuckles (FX, as fmt-types-170's little finger) and spreading about the palm's normal (N: negative carries the index
# finger toward the thumb, positive the ring and little fingers toward the pinky side, scripts/wrist_moves_bank.py).
# The atlas fingers rest a little curled (5-22 degrees a joint), so "straight" is a small extension. Groups 1-12: the
# index finger's three bones, then the middle, ring and little fingers'. The long flexors and extensors are skinned
# from the forearm through every knuckle to the fingertips; the interossei from the palm to the fingers.
from thumb_moves_bank import FX  # noqa: E402
from value_b_bank import about as _about, rot as _rot  # noqa: E402
from wrist_moves_bank import N as PALM_N  # noqa: E402

FINGERS4 = ("second", "third", "fourth", "fifth")
FJ = {"second": [(-0.2962, -0.0377, 0.7686), (-0.3095, -0.0543, 0.7346), (-0.3161, -0.0723, 0.7199), (-0.3178, -0.0869, 0.7097)],
      "third": [(-0.2745, -0.0378, 0.77), (-0.2809, -0.0617, 0.7321), (-0.2851, -0.0811, 0.7103), (-0.2867, -0.0956, 0.7007)],
      "fourth": [(-0.2555, -0.0382, 0.7748), (-0.2567, -0.0595, 0.7379), (-0.2571, -0.0813, 0.718), (-0.2592, -0.0944, 0.7122)],
      "fifth": [(-0.2362, -0.0418, 0.7823), (-0.2336, -0.0576, 0.7517), (-0.2297, -0.0709, 0.7351), (-0.2295, -0.0821, 0.7249)]}
FJ = {f: [np.array(v) for v in vs] for f, vs in FJ.items()}
FBONES = {f: [f"{k} phalanx of {f} finger of hand.r" for k in ("Proximal", "Middle", "Distal")] for f in FINGERS4}
SPREAD = {"second": -1.0, "third": 0.0, "fourth": 0.7, "fifth": 1.3}  # each finger's share of a spread (the middle finger stays)
# where each knuckle turns: inside the head of the bone before it (turned about the gap, the next bone's base sank into
# that head in a fist), 4 / 3 / 2 mm back from the gap along the finger
FJP = {f: [j - (FJ[f][1] - FJ[f][0]) / np.linalg.norm(FJ[f][1] - FJ[f][0]) * 0.006 if i == 0 else
           j - (FJ[f][i + 1] - FJ[f][i - 1]) / np.linalg.norm(FJ[f][i + 1] - FJ[f][i - 1]) * (0.0045 if i == 1 else 0.003)
           for i, j in enumerate(FJ[f][:3])] for f in FINGERS4}


def finger_pose(p):
    """4x4 poses of every finger bone for {"m", "p", "d": degrees of bend at the three knuckles, "s": degrees of spread}."""
    out = {}
    for f in FINGERS4:
        mcp, pip, dip = FJP[f]
        a = _about(mcp, _rot(PALM_N, SPREAD[f] * p.get("s", 0)) @ _rot(FX, p.get("m", 0)))
        b = a @ _about(pip, _rot(FX, p.get("p", 0)))
        c = b @ _about(dip, _rot(FX, p.get("d", 0)))
        out.update(dict(zip(FBONES[f], (a, b, c))))
    return out


def finger_moves(stops):
    from value_b_bank import keys_for
    moves = []
    for f in FINGERS4:
        for bone, piv in zip(FBONES[f], FJP[f]):
            moves.append({"parts": [bone], "pivot": xyz(piv),
                          "keys": keys_for(lambda q, bone=bone: finger_pose(q)[bone], stops, piv)})
    return moves


THUMB_STILL = [[0, xyz(CMC), xyz(MCP1)], [0, xyz(MCP1), xyz(IP1)], [0, xyz(IP1), xyz(TIP1)]]
FINGER_BONES = [[1 + 3 * i + j, xyz(FJ[f][j]), xyz(FJ[f][j + 1])] for i, f in enumerate(FINGERS4) for j in range(3)]
FDS = ["Humero-ulnar head of flexor digitorum superficialis muscle.r", "Radial head of flexor digitorum superficialis muscle.r"]
FDP, EDC = "Flexor digitorum profundus muscle.r", "Extensor digitorum muscle.r"
DORSAL, PALMAR = "Dorsal interossei muscles of hand.r", "Palmar interossei muscles.r"


def finger_show(stops, scalar, orient, muscles, notes, zoom=0.9, chart_t=2.4, box=BOX, focus=FOCUS, pin_finger="third",
                clear=HAND_ONLY, chart_frame=None):
    return {**({"chart_frame": chart_frame} if chart_frame else {}), "model": "hand_mm", "parts": [*ARM, *HAND_ONLY, *muscles], "orient": list(orient), "frame": box,
            "moves": finger_moves(stops), "pin": pt(FBONES[pin_finger][2], [0.5, 0.5, 0.3]), "focus": focus, "zoom": zoom,
            "chart_t": chart_t, "clear_parts": list(clear),
            "skins": [{"part": m, "bones": STILL + THUMB_STILL + FINGER_BONES} for m in muscles],
            "organ": {"tissue": tissue(muscles), "glow": [glow_keys(muscles, scalar, 100)], "notes": list(notes)}}


STRAIGHT = {"m": -8, "p": -14, "d": -8}
FIST = {"m": 58, "p": 74, "d": 42}
SPREAD_OUT = {**STRAIGHT, "s": 18}
T_F = (1.0, 4.2)
F_SIDE = view(-75, 10)     # from the little finger's side, a little from the front: the fingers curl in profile
F_BACK = view(-140, 10)    # the back of the hand and forearm, where the extensor runs
F_DORSUM = view(180, 12)   # the back of the hand: the dorsal interossei between the long bones
F_PALM = view(0, 10)       # the palm: the palmar interossei
# The atlas has ONE palmar interosseous: the little finger's (it lies on the fifth metacarpal's thumb side and reaches the
# little finger's first bone; read from the mesh, Dec 25). So adduction is a close-up of the little and ring fingers,
# the little finger coming in toward the others, the voice naming the group and what the others do.
PI_BOX = [[-0.27, -0.08, 0.73], [-0.222, -0.015, 0.845]]
FINGER_SHOWS = {
    "flexion": slide(finger_show(swings(STRAIGHT, FIST, T_F), scalar_swings(0, 100, T_F), F_SIDE, [*FDS, FDP],
                                 [note("FLEXOR\nDIGITORUM\nSUPERFICIALIS", ["L3", "END"], on(FDS[0], [0.532, 0.394, 0.413]), [640, 389], CREAM),
                                  note("FLEXOR\nDIGITORUM\nPROFUNDUS", ["L3+0.6", "END"], on(FDP, [0.63, 0.457, 0.316]), [639, 589], BLUE)]),
                     -75, 0.045),
    "extension": finger_show(swings(FIST, STRAIGHT, T_F), scalar_swings(0, 100, T_F),  # (brightest as it contracts)
                             F_BACK, [EDC],
                             [note("EXTENSOR\nDIGITORUM", ["L3", "END"], on(EDC, [0.652, 0.456, 0.298]), [278, 547], CREAM)]),
    "abduction": finger_show(swings(STRAIGHT, SPREAD_OUT, T_F), scalar_swings(0, 100, T_F), F_DORSUM, [DORSAL],
                             [note("DORSAL\nINTEROSSEI", ["L3", "END"], on(DORSAL, [0.449, 0.741, 0.4]), [291, 1167], CREAM)],
                             box=HAND_BOX),
    "adduction": finger_show(swings(SPREAD_OUT, STRAIGHT, T_F), scalar_swings(0, 100, T_F),  # (brightest as it contracts)
                             F_PALM, [PALMAR],
                             [note("PALMAR\nINTEROSSEI\n(ONE SHOWN)", ["L3", "END"], on(PALMAR, [0.351, 0.695, 0.568]), [733, 449], CREAM)],
                             box=PI_BOX, zoom=0.85, focus=xyz((-0.245, -0.04, 0.795)), pin_finger="fifth",
                             clear=["Fifth metacarpal bone.r", PALMAR], chart_frame=HAND_BOX),  # the recap shows the
    # whole hand (the close-up's box cut the bones off at the picture's edge; Dec 25 frame look)
}
PH_DIG = "[digitorum](dˌɪdʒɪtˈɔːɹəm)"
PH_SUP = "[superficialis](sˌuːpɚfˌɪʃiˈeɪlɪs)"
PH_PROF = "[profundus](pɹəfˈʌndəs)"
PH_INT = "[interossei](ˌɪntɚɹˈɑːsiˌaɪ)"


def finger_lines():
    return {
        "flexion": [f"{nth(1, 4)}, flexion.", "Your fingers curl into a fist.",
                    f"Main movers are the flexor {PH_DIG} {PH_SUP} and {PH_PROF}.",
                    f"The {PH_SUP} bends your middle knuckles,", f"and only the {PH_PROF} bends your fingertips."],
        "extension": [f"{nth(2, 4)}, extension.", "The opposite: your fingers straighten.",
                      f"A main mover is the extensor {PH_DIG}, on the back of your forearm."],
        "abduction": [f"{nth(3, 4)}, abduction.", "Your fingers spread apart, away from your middle finger.",
                      f"Main movers are the dorsal {PH_INT}.", "Remember DAB: dorsal, abduct.",
                      "Your little finger has its own abductor."],
        "adduction": [f"{nth(4, 4)}, adduction.", "The opposite: your fingers come back together.",
                      f"Main movers are the palmar {PH_INT}.", "This one pulls your little finger in.",
                      "Others pull in your index and ring fingers too.", "Remember PAD: palmar, adduct."],
    }


FINGER_CHART = {"flexion": ["1/4 FLEXION", "Flexion", "flexor digitorum", "superficialis, profundus"],
# (two lines under the picture: a third line ran under the next row's picture in the recap; Dec 25 frame look)
                "extension": ["2/4 EXTENSION", "Extension", "extensor digitorum"],
                "abduction": ["3/4 ABDUCTION", "Abduction", "dorsal interossei", "(DAB)"],
                "adduction": ["4/4 ADDUCTION", "Adduction", "palmar interossei", "(PAD)"]}
FINGER_PLACES = {"flexion": [[180, 580], 1], "extension": [[512, 410], -1], "abduction": [[540, 340], 1], "adduction": [[500, 340], 1]}  # pointer_check layout: no line crosses a label
FINGER_WHY = ("The fingers (digits 2-5) move at three knuckles each: the metacarpophalangeal (MCP) joint and two "
              "interphalangeal joints (PIP and DIP). Flexion (a fist): the flexor digitorum superficialis (MCP and PIP) "
              "and profundus (the only muscle that bends the DIP, the fingertip). Extension: the extensor digitorum. "
              "Abduction spreads the fingers away from the middle finger: the dorsal interossei (DAB). Adduction brings "
              "them back toward it: the palmar interossei (PAD); the little finger also has its own abductor (abductor digiti "
              "minimi). "
              "These are main movers, not the only muscles involved.")
FINGER_ITEM = {
    "id": "fmt-types-176", "scene": "parts",
    "for": "A&P, nursing, OT and PT students who have to name the fingers' movements and the muscle behind each, plus "
           "anyone who tries each one along with the video. Two opposite pairs, each shown on a real 3D "
           "hand with its main mover glowing and the fingers moving; the closing grid (movement and main muscle) is the "
           "study sheet. They send it to their A&P study partner.",
    "title": "4 basic movements of your fingers, and a main muscle behind each",
    "question": "4 finger movements. Can you name the muscle behind each one?",
    "hook": "Four basic finger moves. Learn a main muscle behind each.", "hook_title": "4 FINGER MOVEMENTS",
    "intro": "Here are the 4 movements of your fingers.", "skip_intro": True,
    "flash": ["flexion", "abduction", "adduction", "extension"],
    "types": types_of(FINGER_CHART, finger_lines(), FINGER_SHOWS, FINGER_PLACES),
    "outro": ["Send this to your A&P study partner."],
    "grid_title": "FINGER MOVEMENTS AND THEIR MAIN MOVERS", "why": FINGER_WHY,
    "hashtags": ["#anatomy", "#hand", "#anatomyandphysiology", "#occupationaltherapy", "#physicaltherapy"],
    "sources": ["https://teachmeanatomy.info/upper-limb/muscles/hand/",
                "https://teachmeanatomy.info/upper-limb/muscles/anterior-forearm/",
                "https://www.kenhub.com/en/library/anatomy/dorsal-interossei-muscles-of-the-hand"],
    "credit": CREDIT, "send": "Send this to your A&P study partner ✋", "music": "lofi-3",
    "caption_first": "4 basic ways your fingers move, and a main muscle behind each one ✋",
    "caption_second": "Two pairs of opposite movements. These are main movers, not the only muscles involved. The 3D "
                      "model shows one of the palmar interossei, the little finger's.",
    "caption_extra": "Follow for the next one 👀", **TAIL}

ITEMS = [("thumb_muscle_moves", THUMB_ITEM), ("blade_muscle_moves", BLADE_ITEM), ("jaw_muscle_moves", JAW_ITEM),
         ("finger_muscle_moves", FINGER_ITEM)]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
