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
        [note("FLEXOR\nPOLLICIS\nBREVIS", ["L3", "END"], on(FPB[0], [0.5, 0.0, 0.5]), [745, 760], CREAM),
         note("FLEXOR\nPOLLICIS\nLONGUS", ["L4", "END"], on(FPL, [0.5, 0.0, 0.1]), [745, 960], BLUE)], zoom=1.0), -0.04),
    "extension": placed("extension", thumb_show(
        swings(EXT_FROM, EXT_TO, T_EXT), scalar_swings(0, 100, T_EXT), BACK, [EPL, EPB],
        [note("EXTENSOR\nPOLLICIS\nLONGUS", ["L3", "END"], on(EPL, [0.5, 0.5, 0.1]), [280, 760], CREAM),
         note("EXTENSOR\nPOLLICIS\nBREVIS", ["L3+0.3", "END"], on(EPB, [0.5, 0.5, 0.3]), [280, 960], BLUE)], zoom=1.0), 0.06),
    "abduction": placed("abduction", thumb_show(
        swings(REST, ABD, T_ABD), scalar_swings(0, 100, T_ABD), PALM_UP, [APB, APL],
        [note("ABDUCTOR\nPOLLICIS\nBREVIS", ["L3", "END"], on(APB, [0.5, 0.0, 0.5]), [745, 1110], CREAM),
         note("ABDUCTOR\nPOLLICIS\nLONGUS", ["L4", "END"], on(APL, [0.5, 0.5, 0.1]), [330, 1110], BLUE)],
        box=HAND_BOX, zoom=1.1), 0.015),
    "adduction": placed("adduction", thumb_show(
        swings(ABD, REST, T_ABD), scalar_swings(100, 0, T_ABD), PALM_UP_HIGH, ADP,
        [note("ADDUCTOR\nPOLLICIS", ["L3", "END"], on(ADP[1], [0.5, 0.0, 0.5]), [700, 1080], CREAM)],
        box=HAND_BOX, zoom=0.95), 0.015),
    "opposition": placed("opposition", thumb_show(
        swings(REST, OPP, T_OPP, out=1.2), scalar_swings(0, 100, T_OPP, out=1.2), OPP_VIEW, [OPP_M],
        [note("OPPONENS\nPOLLICIS", ["L3", "END"], on(OPP_M, [0.5, 0.0, 0.5]), [330, 900], CREAM)],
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
THUMB_PLACES = {k: [[540, 400], 1] for k in THUMB_CHART}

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
                                         "Ninth", "Tenth", "Eleventh", "Twelfth")]
              + ["Manubrium of sternum", "Body of sternum"])
# the skins' bones (body coordinates, read from the scapula_mm meshes): still ones on the spine, skull and ribs
SPINE = [0, xyz((0.0, 0.07, 1.1)), xyz((0.0, 0.06, 1.47))]
NECK_UP = [0, xyz((0.0, 0.05, 1.47)), xyz((0.0, 0.07, 1.6))]
CERV_TP = [0, xyz((-0.03, 0.02, 1.45)), xyz((-0.038, 0.016, 1.54))]  # the neck's side, where the levator starts
RIB_SIDE = [0, xyz((-0.14, 0.0, 1.17)), xyz((-0.1, -0.01, 1.4))]
RIB_BACK = [0, xyz((-0.12, 0.06, 1.17)), xyz((-0.08, 0.07, 1.38))]
RIB_FRONT = [0, xyz((-0.09, -0.075, 1.26)), xyz((-0.1, -0.07, 1.33))]
CLAV_B = [1, xyz((-0.0137, -0.0313, 1.3969)), xyz((-0.1516, 0.0339, 1.418))]
MEDIAL = [2, xyz((-0.0705, 0.0858, 1.3984)), xyz((-0.0948, 0.1012, 1.2561))]   # the blade's inner edge to its tip
SPINE_S = [2, xyz((-0.072, 0.09, 1.39)), xyz((-0.155, 0.04, 1.415))]           # its spine, out to the acromion
SUP_ANGLE = [2, xyz((-0.072, 0.086, 1.398)), xyz((-0.078, 0.09, 1.388))]
CORACOID = [2, xyz((-0.13, 0.0, 1.392)), xyz((-0.135, 0.004, 1.397))]
BLADE_SKIN = {UTRAP: [NECK_UP, SPINE, CLAV_B, SPINE_S], MTRAP: [SPINE, SPINE_S], LTRAP: [SPINE, SPINE_S],
              LEV: [CERV_TP, SUP_ANGLE], RMAJ: [SPINE, MEDIAL], RMIN: [SPINE, MEDIAL],
              SERR: [RIB_SIDE, RIB_BACK, MEDIAL], PECMIN: [RIB_FRONT, CORACOID]}


def blade_show(stops, scalar, peak, orient, muscles, notes, box, focus, zoom=0.85, chart_t=2.4, ghost=()):
    """One shoulder blade movement: the girdle moving (fmt-types-86's rig), its main movers lit and skinned."""
    s = {"model": "scapula_mm", "parts": [*BACK_BONES, *GIRDLE_BONES, *muscles], "orient": list(orient), "frame": box,
         "moves": girdle_moves(stops, arm_parts=("Humerus",)), "pin": pt("Scapula.r", [0.45, 1.0, 0.45]),
         "focus": xyz(focus), "zoom": zoom, "chart_t": chart_t, "clear_parts": GIRDLE_BONES,
         "skins": [{"part": m, "bones": BLADE_SKIN[m], "soft": 0.025} for m in muscles],
         "organ": {"tissue": tissue(muscles), "glow": [glow_keys(muscles, scalar, peak)], "notes": list(notes)}}
    if ghost:
        s["ghost"], s["ghost_alpha"] = list(ghost), 0.14
    return s


def girdle_swings(rest, peak, starts, out=1.1, back=1.0):
    """swings() for girdle poses, and the matching 0-100 strength for the glow."""
    return swings(rest, peak, starts, out, back), scalar_swings(0, 100, starts, out, back)


G_BOX = [[-0.22, -0.02, 1.12], [0.04, 0.14, 1.62]]
G_OVER = [[-0.3, -0.02, 1.12], [0.04, 0.14, 1.7]]
ELEV, DEPR, PROT, RETR, TIPPED = {"elev": 18}, {"elev": -9}, {"prot": 22}, {"prot": -15}, {"up": 40, "arm": 50}
ST_ELEV, SC_ELEV = girdle_swings(REST_G := {}, ELEV, (1.0, 4.2))
ST_DEPR, SC_DEPR = girdle_swings(REST_G, DEPR, (1.0, 4.0))
ST_PROT, SC_PROT = girdle_swings(REST_G, PROT, (1.0, 4.2))
ST_RETR, SC_RETR = girdle_swings(REST_G, RETR, (1.0, 4.0))
ST_UP, SC_UP = girdle_swings(REST_G, TIPPED, (1.0, 4.4), out=1.4)
ST_DOWN, _ = girdle_swings(TIPPED, REST_G, (1.0, 4.4), out=1.4)
SC_DOWN = scalar_swings(0, 100, (1.0, 4.4), 1.4)

BLADE_SHOWS = {
    "elevation": blade_show(ST_ELEV, SC_ELEV, 100, view(150, 10), [UTRAP, LEV],
                            [note("UPPER\nTRAPEZIUS", ["L3", "END"], on(UTRAP, [0.4, 1.0, 0.5]), [300, 760], CREAM),
                             note("LEVATOR\nSCAPULAE", ["L4", "END"], on(LEV, [0.5, 1.0, 0.4]), [300, 960], BLUE)],
                            G_BOX, (-0.08, 0.07, 1.42)),
    "depression": blade_show(ST_DEPR, SC_DEPR, 100, view(195, 12), [LTRAP],
                             [note("LOWER\nTRAPEZIUS", ["L3", "END"], on(LTRAP, [0.6, 1.0, 0.4]), [740, 960], CREAM)],
                             G_BOX, (-0.07, 0.08, 1.33)),
    "protraction": blade_show(ST_PROT, SC_PROT, 100, view(125, 40), [SERR],
                              [note("SERRATUS\nANTERIOR", ["L3", "END"], on(SERR, [0.2, 0.3, 0.5]), [300, 960], CREAM)],
                              G_BOX, (-0.1, 0.04, 1.33)),
    "retraction": blade_show(ST_RETR, SC_RETR, 100, view(180, 35), [*RHOMB, MTRAP],
                             [note("RHOMBOIDS", ["L3", "END"], on(RMAJ, [0.5, 1.0, 0.4]), [740, 960], CREAM),
                              note("MIDDLE\nTRAPEZIUS", ["L4", "END"], on(MTRAP, [0.5, 1.0, 0.5]), [740, 760], BLUE)],
                             G_BOX, (-0.06, 0.09, 1.36)),
    "upward": blade_show(ST_UP, SC_UP, 100, view(172, 5), [UTRAP, LTRAP, SERR],
                         [note("TRAPEZIUS", ["L3", "END"], on(LTRAP, [0.5, 1.0, 0.6]), [740, 960], CREAM),
                          note("SERRATUS\nANTERIOR", ["L4", "END"], on(SERR, [0.3, 1.0, 0.3]), [300, 1060], BLUE)],
                         G_OVER, (-0.12, 0.06, 1.4)),
    "downward": blade_show(ST_DOWN, SC_DOWN, 100, view(200, 10), [*RHOMB, LEV],
                           [note("RHOMBOIDS", ["L3", "END"], on(RMAJ, [0.5, 1.0, 0.4]), [740, 960], CREAM),
                            note("LEVATOR\nSCAPULAE", ["L3+0.4", "END"], on(LEV, [0.5, 1.0, 0.4]), [740, 760], BLUE)],
                           G_OVER, (-0.1, 0.07, 1.38)),
}


def blade_lines():
    return {
        "elevation": [f"{nth(1, 6)}, elevation.", "Your shoulder blade lifts up, like a shrug.",
                      f"Main movers are your upper {PH_TRAP}", f"and your {PH_LEV}."],
        "depression": [f"{nth(2, 6)}, depression.", "The opposite: your shoulder blade pulls down.",
                       f"A main mover is your lower {PH_TRAP}, and gravity helps."],
        "protraction": [f"{nth(3, 6)}, protraction.", "Your shoulder blade slides forward around your ribs, like a punch.",
                        f"A main mover is your {PH_SERR},", "on the side of your ribs."],
        "retraction": [f"{nth(4, 6)}, retraction.", "The opposite: your shoulder blades squeeze back together.",
                       f"Main movers are your {PH_RHOM}", f"and your middle {PH_TRAP}."],
        "upward": [f"{nth(5, 6)}, upward rotation.", "As your arm lifts out to the side, your shoulder blade turns its socket up.",
                   f"Main movers are your {PH_TRAP} and your {PH_SERR},", "working together."],
        "downward": [f"{nth(6, 6)}, downward rotation.", "The opposite: it turns back down as your arm lowers.",
                     f"Main movers include your {PH_RHOM} and your {PH_LEV}."],
    }


BLADE_CHART = {"elevation": ["1/6 ELEVATION", "Elevation", "upper trapezius,", "levator scapulae"],
               "depression": ["2/6 DEPRESSION", "Depression", "lower trapezius"],
               "protraction": ["3/6 PROTRACTION", "Protraction", "serratus anterior"],
               "retraction": ["4/6 RETRACTION", "Retraction", "rhomboids,", "middle trapezius"],
               "upward": ["5/6 UPWARD", "Upward rot.", "trapezius,", "serratus anterior"],
               "downward": ["6/6 DOWNWARD", "Downward rot.", "rhomboids,", "levator scapulae"]}
BLADE_PLACES = {k: [[540, 400], 1] for k in BLADE_CHART}
BLADE_WHY = ("The shoulder blade (scapula) glides on the back of the rib cage, carried by the collarbone. Elevation lifts "
             "it (a shrug): the upper trapezius and the levator scapulae. Depression lowers it: the lower trapezius, "
             "with gravity (the pectoralis minor helps). Protraction slides it forward around the ribs: the serratus "
             "anterior. Retraction pulls it back toward the spine: the rhomboids and the middle trapezius. Upward "
             "rotation turns the socket up as the arm lifts: the trapezius (upper and lower fibers) and the serratus "
             "anterior. Downward rotation turns it back down: the rhomboids and the levator scapulae (with the "
             "pectoralis minor). Which muscle leads depends on position and load.")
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
    "caption_second": "Three pairs of opposite movements. Which muscle leads depends on position: these are main movers.",
    "caption_extra": "Follow for the next one 👀", **TAIL}

ITEMS = [("thumb_muscle_moves", THUMB_ITEM)]  # 174 ships in its own PR

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
