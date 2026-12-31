"""Writes the "Why does your body do that?" series (Dec 19, 2026): everyday body mysteries asked as a question and
answered with real anatomy, in the studio 3D look.

    python scripts/body_why_bank.py

Evidence (~/virality-research/outlier-scout/instagram-outliers-2026-12-19.md): zhscience "Why does your leg bounce when
you sit?" (26x its followers), yesyouexplain (563K sends), "secret hole in your eyelid" (241K likes), "white spots on
your lips" (128K). We copy the FORMAT only: a relatable question at 0 s (spoken and the big title), the mechanism shown
in 3D, the payoff, one closing line.

Regular slots (banks/types/why_*.json): fmt-types-144 tears (why your nose runs when you cry), 145 a foot falling asleep
(the common fibular nerve pressed against the fibula), 146 goosebumps (arrector pili muscles). Each is a one-shot story
(anatomy/types.py STORY_KEYS, as fmt-types-105/106 in scripts/exp_claim_bank.py): one long shot, the camera following
"cam" keys, every move and glow timed to the line that names it, notes instead of step labels, "end_on_shot".

Loop trials (banks/loops/loop-why-*.json, anatomy/loop.py): stomach growls, brain freeze, contagious yawns. The whole
answer is a numbered list in the caption.

Every spoken line, note and caption line was blind fact-checked (~/.anatomy-studio/checks/<id>-facts.json).
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK, CREDIT, pt, ty  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LOOPS_DIR = ROOT / "banks" / "loops"
SERIES = {"series_name": "Why does your body do that?", "experiment": "body mystery", "goal": "study", "value": True}
WHITE, GOLD_N, BLUE_N, RED_N = (255, 255, 255), (255, 220, 120), (150, 205, 255), (255, 140, 120)


def plus(t, dt):
    """A line time moved on by dt seconds: plus("L5+0.1", 0.5) == "L5+0.6"."""
    base, _, off = t.partition("+")
    v = round(float(off or 0) + dt, 3)
    return f"{base}+{v:g}" if v > 0 else f"{base}{v:g}" if v < 0 else base


def note(text, when, pin, place, color=GOLD_N):
    """A note (anatomy/types.py draws it at place, 1080 x 1920) with a leader to its pin; pin None: no leader."""
    return {"text": text, "when": when, "pins": [pin] if pin else [], "place": list(place), "color": list(color)}


def item(id_, file, title, chart, hook, hook_title, lines, show, outro, send, why, sources, tags, who, caption_first, **kw):
    """A one-shot story in the series: one type with no yellow name, opening straight on the question."""
    q = {
        "id": id_, "scene": "parts", "for": who, "title": title, "question": outro,
        "hook": hook, "hook_title": hook_title, "intro": "Here's what's happening inside.",  # not said (skip_intro)
        "flash": ["why"], "flash_single": True, "flash_close": True, "flash_mystery": ["why"],
        "types": [ty("why", "", [chart], "none", lines, show)],
        "outro": [outro], "end_on_shot": True, "grid_title": hook_title,
        "why": why, "hashtags": tags, "sources": sources, "credit": CREDIT, "send": send, "music": "ambient-1",
        "caption_first": caption_first, "caption_extra": "Follow for the next one",
        "line_gap": 0.3, "caption_clear": True, "skip_intro": True, **SERIES, **kw,
    }
    return file, q


# =====================================================================================================================
# fmt-types-146: goosebumps. Model "skin" (render/types_scene.py skin_library: a block of skin, z up, 0 at the surface,
# front cut face at y -0.03; epidermis to about z -0.0035, dermis to -0.0165). Its own 26 random hairs are one joined
# mesh that can't move hair by hair, so they are left out and drawn here: each hair (a "hair" band), its follicle (a
# "follicle" band around the root and a bulb blob) and its arrector pili (a "muscle" band from the follicle's side up
# to the dermis) ride a move of their own that turns the hair upright about the point where it leaves the skin; the
# muscle's top end stays in the dermis, so the band shortens as it pulls. A flat blob under each exit point rises
# 0.9 mm when the hair stands: the goosebump.
# =====================================================================================================================
SKIN_D = 0.03
LEAN = 50.0  # degrees from vertical at rest (hairs lie at a slant)
UP = 40.0  # how far the arrector pili turns each one (to 10 degrees from vertical)
ROOT_DEPTH = 0.0105  # the bulb's depth below the surface, at rest
SHAFT = 0.011  # how far the hair sticks out of the skin


def hair_rig(i, x, y, t_on, cut_face):
    """One hair at surface point (x, y): bands, blobs and its move (group i + 1). t_on: when its muscle pulls (a line
    time); cut_face: on the block's front face, with its follicle and muscle showing (else only the shaft and bump)."""
    g = i + 1
    s, c = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))
    exit_ = [x, y, 0.0]
    root_len = ROOT_DEPTH / c
    bulb = [round(x - s * root_len, 5), y, -ROOT_DEPTH]
    tip = [round(x + s * SHAFT, 5), y, round(c * SHAFT, 5)]
    name = f"Hair {i + 1}"
    bands = [{"name": name, "from": {"xyz": bulb, "group": g}, "to": {"xyz": tip, "group": g}, "width": 0.00048,
              "thick": 0.00048, "kind": "hair"}]
    blobs = [{"name": f"Goosebump {i + 1}", "at": {"xyz": [x + 0.0004, y + (0.0032 if cut_face else 0.0), -0.0019],
                                                    "group": g + 100},  # under the surface at rest
              "size": [0.0032, 0.0028, 0.0011], "kind": "epidermis"}]
    if cut_face:
        mid = [round(x - s * root_len * 0.55, 5), y, round(-ROOT_DEPTH * 0.55, 5)]
        anchor = [round(x + 0.0055, 5), y, -0.0042]  # the muscle's top: the upper dermis, on the side the hair leans to
        bands += [{"name": f"Follicle {i + 1}", "from": {"xyz": bulb, "group": g}, "to": {"xyz": exit_, "group": g},
                   "width": 0.0008, "thick": 0.0008, "kind": "follicle"},
                  {"name": f"Arrector pili {i + 1}", "from": {"xyz": mid, "group": g}, "to": {"xyz": anchor},
                   "width": 0.0012, "thick": 0.0007, "kind": "muscle"}]
        blobs.append({"name": f"Bulb {i + 1}", "at": {"xyz": bulb, "group": g}, "size": [0.0008, 0.0008, 0.0009],
                      "kind": "follicle"})
    return bands, blobs, None


FACE_Y = -SKIN_D + 0.0001
# (x, delay): the cut-face hairs stand on line 5 ("Each muscle contracts"), the ones further back on line 6 (the
# bumps), each a little after the last; all relax at the end of line 6 and stand again on line 7 (music)
CUT = [(-0.024, 0.1), (-0.010, 0.35), (0.004, 0.2), (0.018, 0.5)]
BACK = [(-0.030, -0.012, 0.1), (-0.015, -0.004, 0.3), (0.000, -0.016, 0.2), (0.012, -0.002, 0.45),
        (0.026, -0.013, 0.15), (-0.004, 0.008, 0.55), (0.020, 0.010, 0.35), (-0.022, 0.012, 0.5)]


def stand(first, d, up):
    """Keys for a hair (rotation up) or a bump (lift up, in metres): rest, rise on its line, relax after line 6, rise
    again with the music (line 7)."""
    def k(t, f):
        return [t, 0, f * up[0], 0, 0, 0, f * up[1]]
    return [k(0, 0), k(plus(first, d), 0), k(plus(first, d + 0.5), 1), k("E6+0.3", 1), k("L7+0.3", 0),
            k(plus("L7+0.9", d), 0), k(plus("L7+0.9", d + 0.5), 1)]


def goose_parts():
    bands, blobs, moves = [], [], []
    rigs = [(x, FACE_Y, "L5", d, True) for x, d in CUT] + [(x, y, "L6", d, False) for x, y, d in BACK]
    for i, (x, y, first, d, face) in enumerate(rigs):
        b, bl, _ = hair_rig(i, x, y, "L5", face)
        bands += b
        blobs += bl
        moves.append({"parts": [], "pivot": {"xyz": [x, y, 0.0]}, "keys": stand(first, d, (-UP, 0))})
    for i, (x, y, first, d, face) in enumerate(rigs):  # the bumps: each its own group, lifting 0.9 mm
        bump = next(b for b in blobs if b["name"] == f"Goosebump {i + 1}")
        bump["at"]["group"] = len(rigs) + i + 1
        moves.append({"parts": [], "pivot": {"xyz": bump["at"]["xyz"]}, "keys": stand(first, d + 0.1, (0, 0.0012))})
    return bands, blobs, moves


GOOSE_BANDS, GOOSE_BLOBS, GOOSE_MOVES = goose_parts()
SKIN_PARTS = ["Epidermis", "Epidermis burn", "Dermis", "Dermis burn", "Fat", "Fat burn", "Nerve", "Gland", "Artery",
              "Artery burn", "Vein", "Vein burn"]
H2 = [-0.010, FACE_Y, -0.0055]  # hair 2's follicle, mid-depth: the story's first focus
MUSCLES = [b["name"] for b in GOOSE_BANDS if b["name"].startswith("Arrector")]
FOLLICLES = [b["name"] for b in GOOSE_BANDS if b["name"].startswith("Follicle")]
SIGNAL, CONTRACT, CHILL = (1.0, 0.85, 0.3), (1.0, 0.25, 0.1), (0.35, 0.7, 1.0)
GOOSE_SHOW = {
    "model": "skin", "parts": SKIN_PARTS, "orient": [12, 0, 16],
    "frame": [[-0.042, -0.03, -0.02], [0.042, 0.03, 0.012]],
    "bands": GOOSE_BANDS, "blobs": GOOSE_BLOBS, "moves": GOOSE_MOVES,
    "pin": {"xyz": H2}, "focus": {"xyz": H2}, "zoom": 0.4, "chart_t": 1.0,
    "clear_parts": FOLLICLES,
    "flares": [
        {"parts": FOLLICLES + ["Hair 2"], "color": [1.0, 0.8, 0.35], "strength": 1.2,
         "keys": [[0, 0], ["L1+0.3", 0], ["L1+0.9", 1], ["E1", 1], ["E1+0.5", 0]]},
        {"parts": MUSCLES, "color": list(CONTRACT), "strength": 1.4,
         "keys": [[0, 0], ["L2+0.4", 0], ["L2+1.0", 0.8], ["E2", 0.8], ["E2+0.4", 0], ["L5", 0], ["L5+0.4", 1],
                  ["E6+0.3", 1], ["L7+0.3", 0], ["L7+0.9", 1], ["E7+0.5", 1], ["E8", 0.25]]},
        {"parts": ["Nerve"], "color": list(SIGNAL), "strength": 2.0,
         "keys": [[0, 0], ["L4+0.3", 0], ["L4+0.6", 1], ["L4+1.0", 0.3], ["L4+1.3", 1], ["L4+1.7", 0.3],
                  ["L4+2.0", 1], ["E4+0.3", 0], ["L7+0.4", 0], ["L7+0.7", 1], ["L7+1.2", 0]]},
        {"parts": ["Epidermis", "Epidermis burn"], "color": list(CHILL), "strength": 0.25,
         "keys": [[0, 0], ["L4", 0], ["L4+0.8", 0.35], ["E6", 0.35], ["E6+0.8", 0]]},
    ],
    "cam": [[-0.45, 0.62, -8, [0.0, -0.01, -0.004]], ["L1+1.0", 0.36, -4, H2], ["E2", 0.34, 4, H2],
            ["E4", 0.5, 2, [0.0, -0.018, -0.006]], ["L5+1.2", 0.46, -2, [0.0, -0.018, -0.004]],
            ["E6", 0.62, -10, [0.0, -0.008, 0.0]], ["E8", 0.7, -16, [0.0, -0.006, 0.0]],
            ["E10", 0.66, -8, [0.0, -0.01, -0.002]], ["END+4", 0.6, 4, [0.0, -0.01, -0.002]]],
    "flash_window": ["L5", "L6+1.5"],
    "organ": {"notes": [
        note("Hair follicle", ["L1+0.5", "E1+0.3"], {"xyz": [-0.0183, FACE_Y, -0.007]}, [330, 1080]),  # on hair 2's follicle, 7 mm down its 50-degree slant (Dec 31: at -0.0132 it ended on bare dermis)
        note("Arrector pili\n(a tiny muscle)", ["L2+0.6", "E2+0.3"], {"xyz": [-0.0068, FACE_Y, -0.0045]}, [660, 1110],
             RED_N),
        note("Smooth muscle:\nworks automatically", ["L3+0.4", "E3+0.2"], [], [540, 1120], WHITE),
        note("Fight-or-flight\nnerve signal", ["L4+0.5", "E4+0.3"], [], [540, 1120], GOLD_N),
        note("Muscle contracts:\nhair stands up", ["L5+0.6", "E5+0.4"], [], [540, 1120], RED_N),
        note("Goosebumps", ["L6+0.8", "E6+0.3"], {"xyz": [0.0044, FACE_Y + 0.002, 0.0006]}, [600, 1120], WHITE),
        note("Music can do it too", ["L7+0.6", "E7+0.2"], [], [540, 1120], GOLD_N),
        note("Furry animals:\nraised fur keeps them warm", ["L8+0.3", "E8"], [], [540, 1120], BLUE_N),
        note("And looks bigger\nto a threat", ["L9+0.3", "E9"], [], [540, 1120], WHITE),
        note("Same reflex as\na cat's raised fur", ["L11+0.3", "END"], [], [540, 1120], GOLD_N),
    ]},
}

GOOSE = item(
    "fmt-types-146", "why_goosebumps", "Why do you get goosebumps?", "Goosebumps",
    "Why do you get goosebumps?", "WHY DO YOU GET GOOSEBUMPS?",
    ["Every hair grows out of a tiny pocket in your skin, called a hair follicle.",
     "Tiny muscles, the arrector pili, are attached to these follicles.",
     "You can't tighten them on purpose: they work automatically.",
     "Cold or fear makes your fight-or-flight nerves signal these muscles.",
     "Each muscle contracts, and pulls its hair upright.",
     "Each hair stands up, and your skin shows it as goosebumps.",
     "Music and strong emotions can trigger the same reflex.",
     "In furry animals, raised fur helps keep them warm.",
     "It also makes them look bigger to a threat, like a cat puffing up.",
     "Humans have little fur, so this reflex does little for us.",
     "So goosebumps are the same reflex that puffs up a cat's fur."],
    GOOSE_SHOW, "What gives you goosebumps?", "Send this to the friend who gets goosebumps at every song 🎶",
    "Each hair grows from a hair follicle in the skin. Tiny smooth muscles, the arrector pili, attach to the follicles. "
    "You can't contract them on purpose: cold, fear and other strong emotions (some people get them from music) "
    "activate the sympathetic, fight-or-flight, nervous system, which makes the arrector pili contract and the hairs "
    "stand up, seen in humans as goosebumps (OpenStax). In furry animals, raised fur helps keep them warm and makes "
    "them look bigger to a threat, like a frightened cat raising its fur. Humans have little fur, so the reflex does "
    "little for us (Cleveland Clinic; Harvard Gazette).",
    ["https://openstax.org/books/anatomy-and-physiology-2e/pages/5-2-accessory-structures-of-the-skin",
     "https://health.clevelandclinic.org/why-do-you-get-goosebumps", "https://news.harvard.edu/gazette/?p=309236"],
    ["#anatomy", "#goosebumps", "#skin", "#anatomyandphysiology", "#science"],
    "Everyone: everybody gets goosebumps and almost nobody knows there's a muscle on every hair. They send it to the "
    "friend who gets chills at every song (\"this is you\"); A&P and nursing students keep it for the integumentary "
    "system (arrector pili, sympathetic control, piloerection).",
    "Why do you get goosebumps? There's a tiny muscle on your hairs, and it's an old reflex 🥶",
    youtube_title="Why do you get goosebumps?", credit="3D skin layers: made in Blender for Anatomy Ace")

# =====================================================================================================================
# fmt-types-144: why your nose runs when you cry. REBUILT Dec 21 after Yashas's review of the PR #191 cut ("the modeling
# is very subpar... you can barely tell it's an eye... as detailed and as visually stimulating as possible"): model
# "tears" (scripts/extract_organ.py: the atlas's face skin, eyelids, lacrimal apparatus, nasal lining, inferior concha
# and the bones around them, body coordinates: z up, front -y, the right eye at x < 0) drawn by render/types_scene.py's
# opt-in "macro" block: a procedural eye (wet sclera with vessels, a refracting cornea, a fibred iris, the lens), the
# atlas's eyelid skin turned into real lids that blink, the drain as hollow wet tubes the camera rides inside behind one
# tear drop ("flycam": punctum, canaliculus, sac, nasolacrimal duct, out under the inferior turbinate), x-ray windows
# through the skin for the gland and the crying overview. The lines and note texts are the fact-checked ones of PR #191.
# Landmarks from the atlas (measured Dec 21 under the studio lock): the eye's centre about (-0.0305, -0.065, 1.591),
# radius 13 mm, looking along -y; the eyelid opening's medial end x -0.0166; the canaliculus at z 1.586-1.590 running
# medially to the sac (x -0.011, y -0.070, z 1.574-1.592); the duct down and back to its opening at about (-0.0089,
# -0.061, 1.556), under the inferior concha (its lower edge about z 1.560 there); the gland at (-0.043, -0.065, 1.604).
# =====================================================================================================================
EYE_C, EYE_R = [-0.0305, -0.0650, 1.5910], 0.0130
WARM = {"light": [[246, 206, 172], [196, 128, 98]], "dark": [[246, 206, 172], [196, 128, 98]]}  # PR #191's warm studio
WARM_STAGE = {"key": 150, "fill": 40, "rim": 200, "world": 0.35, "exposure": -0.55, "key_rgb": [1.0, 0.86, 0.72],
              "fill_rgb": [1.0, 0.9, 0.82], "rim_rgb": [1.0, 0.8, 0.62], "world_rgb": [0.42, 0.33, 0.28]}


def eye_dir(az, el):
    """A direction from the eye: az degrees toward the nose (+x) from straight ahead (-y), el degrees up."""
    a, e = math.radians(az), math.radians(el)
    return [math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]


def eye_pt(az, el, r=EYE_R):
    return [round(c + r * d, 5) for c, d in zip(EYE_C, eye_dir(az, el))]


def onto(p, r):
    """The point on the sphere of radius r about the eye's centre in p's direction."""
    d = [a - c for a, c in zip(p, EYE_C)]
    n = math.sqrt(sum(x * x for x in d))
    return [round(c + r * x / n, 5) for c, x in zip(EYE_C, d)]


def off(p, d, r):
    """p moved r metres in direction d."""
    return [round(a + r * b, 5) for a, b in zip(p, d)]


LID_SHELL, LID_THICK = EYE_R + 0.0022, 0.0018
# the lid margins as measured on the atlas's eyelid opening ([az, el] degrees about the eye's centre), where the lashes
# grow: the upper lid from the outer corner to just short of its punctum, the lower lid likewise
UPPER_MARGIN = [[-64, 3], [-54, 7], [-43, 12], [-25, 17], [-9, 19], [3, 19], [19, 16], [31, 10], [38, 6]]
LOWER_MARGIN = [[-64, -6], [-59, -11], [-46, -20], [-32, -24], [-17, -28], [6, -26], [23, -22], [32, -18], [38, -14]]


def margin(m, az):
    """A lid margin's elevation at az (straight lines between the measured points)."""
    for (a0, e0), (a1, e1) in zip(m, m[1:]):
        if a0 <= az <= a1:
            return e0 + (e1 - e0) * (az - a0) / (a1 - a0)
    return m[0][1] if az < m[0][0] else m[-1][1]
P_LO = eye_pt(35, margin(LOWER_MARGIN, 35) + 0.4, EYE_R + 0.0013)  # the puncta, on the margins near the inner corner
P_UP = eye_pt(35, margin(UPPER_MARGIN, 35) - 0.4, EYE_R + 0.0013)
GLAND = [-0.0420, -0.0655, 1.6050]
CARUNCLE = eye_pt(45, -4, EYE_R + 0.0007)
ACROSS = [eye_pt(-40, 30, EYE_R + 0.0009), eye_pt(-30, 18, EYE_R + 0.0008), eye_pt(-16, 4, EYE_R + 0.0007),
          eye_pt(0, -10, EYE_R + 0.0007), eye_pt(16, -19, EYE_R + 0.0008), eye_pt(30, -21, EYE_R + 0.0010)]
SAC_IN = [-0.0116, -0.0704, 1.5874]
CANAL_LO = [P_LO, off(P_LO, [0.1, 0.15, -1.0], 0.0016), [-0.0176, -0.0748, 1.5846], [-0.0152, -0.0730, 1.5858],
            [-0.0130, -0.0714, 1.5869], SAC_IN]
CANAL_UP = [P_UP, off(P_UP, [0.1, 0.15, 1.0], 0.0016), [-0.0176, -0.0750, 1.5946], [-0.0152, -0.0732, 1.5916],
            [-0.0130, -0.0714, 1.5886], SAC_IN]
# The atlas's nasal lining is open where the duct ends, so the inferior meatus (the passage along the nose's floor,
# under the inferior turbinate) is drawn: a hollow passage (MEATUS, radius 5 mm, its floor at z ~1.555 like the atlas
# lining's) with the turbinate's rounded edge hanging along its upper outer side (TURBINATE), and the duct's last
# millimetres turn in through the passage's outer wall just under it (OPENING; a hole is cut there).
SAC_DUCT = [[-0.0115, -0.0698, 1.5845], [-0.0116, -0.0693, 1.5800], [-0.0118, -0.0690, 1.5752],
            [-0.0120, -0.0686, 1.5700], [-0.0123, -0.0676, 1.5650], [-0.0126, -0.0660, 1.5612],
            [-0.0127, -0.0640, 1.5590], [-0.0120, -0.0626, 1.5583], [-0.0110, -0.0620, 1.5579]]
OPENING = SAC_DUCT[-1]
TUBE = CANAL_LO + SAC_DUCT
TUBE_R = [0.00034, 0.00055, 0.00045, 0.00045, 0.0005, 0.0012, 0.0021, 0.0023, 0.0019, 0.0014, 0.0013, 0.0013,
          0.0012, 0.0013, 0.0018]  # the duct's mouth flares out inside the passage's wall, wider than the hole
HOLE = [-0.0106, -0.0620, 1.5581]  # where the duct's mouth opens in the passage's wall
FALL = [[-0.0099, -0.0618, 1.5579], [-0.0090, -0.0615, 1.5570], [-0.0082, -0.0613, 1.5561],
        [-0.0078, -0.0613, 1.5558]]
P_LO_AXIS = [-0.1, -0.15, 1.0]  # the lower punctum opens upward, in line with its ampulla (the ride drops straight in)
DRAIN = [off(P_LO, [x / math.sqrt(sum(a * a for a in P_LO_AXIS)) for x in P_LO_AXIS], 0.0015)] + TUBE + FALL  # the ride drops into the hole
MEATUS = [[-0.0062, -0.0420, 1.5605], [-0.0061, -0.0520, 1.5600], [-0.0061, -0.0620, 1.5600],
          [-0.0060, -0.0730, 1.5600], [-0.0057, -0.0850, 1.5603], [-0.0052, -0.0980, 1.5610]]
MEATUS_R = [0.0030, 0.0048, 0.0050, 0.0050, 0.0047, 0.0034]
TURBINATE = [[-0.0090, -0.0400, 1.5640], [-0.0089, -0.0500, 1.5644], [-0.0088, -0.0620, 1.5648],
             [-0.0085, -0.0740, 1.5646], [-0.0080, -0.0850, 1.5640], [-0.0076, -0.0900, 1.5636]]
TURBINATE_R = [0.0009, 0.0024, 0.0026, 0.0025, 0.0020, 0.0008]
NOSE_OUT = [HOLE, [-0.0086, -0.0630, 1.5560], [-0.0078, -0.0700, 1.5557], [-0.0072, -0.0820, 1.5555],
            [-0.0072, -0.0950, 1.5545], [-0.0075, -0.1040, 1.5520], [-0.0078, -0.1075, 1.5480],
            [-0.0080, -0.1080, 1.5420]]  # along the nose's floor, out of the nostril, a drip
CHEEK = [eye_pt(-8, -30, EYE_R + 0.0028), [-0.0318, -0.0838, 1.5775], [-0.0323, -0.0866, 1.5705],
         [-0.0326, -0.0880, 1.5630], [-0.0328, -0.0886, 1.5545]]
SKIN = ["Nasal region.r", "Nasal region.l"]  # the atlas's nose; around the eye, the procedural "Face skin"
TEAR_PARTS = SKIN + ["Lacrimal gland.r"]


def plen(pts):
    """Cumulative polyline lengths (the renderer's smooth path is a hair longer; positions use fractions of it)."""
    out = [0.0]
    for a, b in zip(pts, pts[1:]):
        out.append(out[-1] + math.dist(a, b))
    return out


DL = plen(DRAIN)
FR = {n: round(DL[i] / DL[-1], 4) for n, i in (("punctum", 1), ("canal", 3), ("sac", len(CANAL_LO)),
                                               ("sac_low", len(CANAL_LO) + 3), ("duct", len(CANAL_LO) + 6),
                                               ("opening", len(TUBE)), ("floor", len(DRAIN) - 1))}
LEAD = round(0.0026 / DL[-1], 4)  # the drop rides this far ahead of the camera
# the ride inside the drain: (time, where the camera is, as a fraction of the drain's length)
RIDE_S = [["L5+0.5", 0.0], ["L5+1.0", FR["punctum"]], ["L5+2.6", FR["canal"]], ["E5", round(FR["sac"] - 0.02, 4)], ["L6+1.8", FR["sac"]],
          ["E6", FR["sac_low"]], ["L7+1.6", FR["duct"]], ["E7", round(FR["opening"] - LEAD - 0.012, 4)],
          ["L8+0.3", round(FR["opening"] - 0.004, 4)]]
DROP_S = [[t, round(min(1.0, s + LEAD), 4)] for t, s in RIDE_S] + [["L8+1.6", FR["floor"]]]
XRAY = [["L1-0.3", 1], ["L1+0.1", 1], ["L1+0.8", 0.2], ["E1", 0.2], ["L2+0.3", 1], ["L9+1.4", 1], ["L9+2.2", 1],
        ["L10+1.6", 1], ["L10+2.4", 0.45], ["L11+0.4", 0.45], ["L11+1.2", 1], ["END", 1]]
HOOK_LOOK = eye_pt(4, -2, 0.0)  # the eye's centre (r 0: eye_pt returns the centre)
TEAR_CAM = [
    [-0.45, eye_pt(-10, 6, 0.135), EYE_C, 70],
    ["L1+0.2", eye_pt(-20, 14, 0.16), [-0.035, -0.068, 1.597], 70],
    ["L1+1.6", off([-0.037, -0.067, 1.598], eye_dir(-28, 18), 0.15), [-0.037, -0.067, 1.598], 70],
    ["E1", off([-0.036, -0.067, 1.597], eye_dir(-20, 14), 0.145), [-0.036, -0.067, 1.597], 70],
    ["L2+0.5", eye_pt(-10, 8, 0.15), EYE_C, 70],
    ["E2", eye_pt(6, 5, 0.13), [-0.029, -0.066, 1.5905], 70],
    ["L3+1.2", off(CARUNCLE, eye_dir(10, 22), 0.075), [-0.0215, -0.0760, 1.5890], 70],
    ["E3", off(P_LO, eye_dir(12, 36), 0.05), P_LO, 70],
    ["L4+0.6", off(P_UP, eye_dir(14, -26), 0.046), P_UP, 70],
    ["E4", off(P_LO, eye_dir(10, 44), 0.036), P_LO, 70],
    ["L5+0.2", off(P_LO, [x / math.sqrt(sum(a * a for a in P_LO_AXIS)) for x in P_LO_AXIS], 0.008), P_LO, 40],
    ["L8+0.4", [-0.0092, -0.0617, 1.5576], [-0.0070, -0.0640, 1.5570], 18],
    ["L8+1.1", [-0.0048, -0.0680, 1.5566], [-0.0088, -0.0615, 1.5569], 18],
    ["E8", [-0.0042, -0.0708, 1.5568], [-0.0082, -0.0613, 1.5562], 20],
    ["L9+0.4", [-0.0062, -0.0900, 1.5590], [-0.0072, -0.1100, 1.5520], 20],
    ["L9+1.0", [-0.0260, -0.1500, 1.5560], [-0.0290, -0.0700, 1.5850], 30],
    ["L9+2.6", eye_pt(-6, 4, 0.15), EYE_C, 70],
    ["E9", eye_pt(-12, -2, 0.14), [-0.0305, -0.0700, 1.5880], 70],
    ["L10+1.0", eye_pt(-14, -12, 0.15), [-0.0300, -0.0760, 1.5780], 70],
    ["E10", off([-0.020, -0.084, 1.570], eye_dir(30, 6), 0.17), [-0.020, -0.084, 1.570], 70],
    ["E11", off([-0.018, -0.086, 1.566], eye_dir(38, 2), 0.165), [-0.018, -0.086, 1.566], 70],
    ["END+1", off([-0.017, -0.087, 1.565], eye_dir(46, 0), 0.16), [-0.017, -0.087, 1.565], 70]]
HOOK_CAM = [[0.0, eye_pt(-14, 8, 0.16), EYE_C, 70], [4.5, eye_pt(-10, 6, 0.135), EYE_C, 70]]
TEAR_SHOW = {
    "model": "tears", "parts": TEAR_PARTS, "orient": [0, 0, 32], "smooth": [n for n in SKIN if n != "Orbital region.r"] +
    ["Lacrimal gland.r"],
    "frame": [[-0.052, -0.095, 1.545], [0.004, -0.04, 1.612]],
    "pin": {"xyz": EYE_C}, "focus": {"xyz": EYE_C}, "zoom": 0.86, "chart_t": 1.0,
    "clear_parts": ["Tear", "Tear drop"],  # the drop the story follows stays above the captions
    "cam": [[0, 0.86, 0, EYE_C]],  # a story (one long shot); the flown camera ("macro" "cam") replaces it
    "flash_window": ["L9+0.5", "L10+2.5"],
    "macro": {
        "eye": {"centre": EYE_C, "r": EYE_R, "gaze": [0.0, -1.0, 0.0], "up": [0, 0, 1], "pupil": 0.0017,
                "iris": [[0.80, 0.46, 0.13], [0.20, 0.52, 0.55]]},
        "face": {"centre": EYE_C, "lid": LID_SHELL, "upper": UPPER_MARGIN, "lower": LOWER_MARGIN, "face_y": -0.0845,
                 "brow": 0.006, "crease": 0.0016, "cheek": -0.002, "nose": 0.005, "nose_x": -0.0135, "temple": 0.014},
        "skin": {"parts": ["Face skin"] + SKIN, "lids": {"part": "Face skin", "thick": LID_THICK, "levels": 0}},
        "menisci": [{"name": "Tear meniscus", "path": "meniscus", "r": [0.0001] + [0.00022] * 5 + [0.0001]}],
        "lashes": {"centre": EYE_C, "r": LID_SHELL, "n": [95, 45], "len": [0.0095, 0.0060],
                   "upper": UPPER_MARGIN[:-1], "lower": LOWER_MARGIN[:-1]},
        "blink": {"parts": ["Face skin", "Lashes"], "times": ["L2+0.5", "L2+1.6", "L9+1.4"], "centre": EYE_C,
                  "split": 1.5895, "upper": 20, "lower": -26, "angle": 40, "reach": 30,
                  "upper_margin": UPPER_MARGIN, "lower_margin": LOWER_MARGIN},
        "tissue": {"Lacrimal gland.r": "gland"},
        "bumps": [{"name": "Deep tissue", "at": [-0.0100, -0.0700, 1.5660], "size": [0.0125, 0.0360, 0.0290],
                   "kind": "mucosa", "inside": True, "axis": [0, 0, 1], "show": [[0, 0], ["L5+0.5", 0], ["L5+0.5", 1], ["L9+0.6", 1],
                                                            ["L9+0.6", 0]]},  # what a ride sees through any gap
                  {"name": "Caruncle", "at": CARUNCLE, "size": [0.0012, 0.0009, 0.0008], "axis": eye_dir(52, 0)},
                  {"name": "Lower papilla", "at": P_LO, "size": [0.00048, 0.00048, 0.0003], "axis": P_LO_AXIS,
                   "kind": "caruncle", "hole": 0.00024},
                  {"name": "Upper papilla", "at": P_UP, "size": [0.00048, 0.00048, 0.0003], "axis": [0.1, -0.5, -1.0],
                   "kind": "caruncle", "hole": 0.00024}],
        "paths": {"drain": DRAIN, "tube": TUBE, "upper": CANAL_UP, "across": [GLAND] + ACROSS + [P_LO],
                  "cheek": CHEEK, "nose": NOSE_OUT, "meatus": MEATUS, "turbinate": TURBINATE,
                  "meniscus": [eye_pt(az, el + 0.9, EYE_R + 0.0004) for az, el in LOWER_MARGIN[1:-1]]},
        "lumens": [{"name": "Tear drain", "path": "tube", "r": TUBE_R, "wall": 0.00028, "kind": "mucosa", "folds": 7,
                    "glow": [[0, 0], ["L10+1.6", 0], ["L10+2.4", 0.8], ["END", 0.8]]},
                   {"name": "Upper canaliculus", "path": "upper", "r": [0.00034, 0.00055, 0.00045, 0.00045, 0.0005,
                                                                         0.0011], "wall": 0.00025, "kind": "mucosa",
                    "glow": [[0, 0], ["L10+1.6", 0], ["L10+2.4", 0.8], ["END", 0.8]]},
                   {"name": "Inferior meatus", "path": "meatus", "r": MEATUS_R, "wall": 0.0006, "kind": "mucosa",
                    "outside": "mucosa", "folds": 5, "holes": [HOLE + [0.0014]], "wobble": 0.5,
                    "show": [[0, 0], ["L7", 0], ["L7", 1], ["L9+1.6", 1], ["L9+1.6", 0]]},
                   {"name": "Inferior turbinate", "path": "turbinate", "r": TURBINATE_R, "wall": 0.0004,
                    "kind": "concha", "outside": "concha", "folds": 3, "wobble": 0.35}],
        "fades": [{"parts": SKIN, "keys": XRAY[:5] + [["L9", 1], ["L9+0.3", 0.25], ["L9+1.3", 0.25], ["L9+1.8", 1]]
                   + XRAY[7:]},  # the nose's skin, see-through as the camera leaves by the nostril
                  {"parts": ["Face skin", "Lashes", "Caruncle", "Upper papilla", "Upper papilla hole",
                             "Tear meniscus"],  # (the canaliculus runs through the lid: gone while the camera is inside)
                   "keys": XRAY[:5] + [["L5+0.85", 1], ["L5+0.9", 0], ["L9+0.2", 0], ["L9+0.25", 1]] + XRAY[5:]},
                  {"parts": ["Lower papilla", "Lower papilla hole"],  # gone as the camera dives into it
                   "keys": [["L1-0.3", 1], ["L1+0.1", 1], ["L1+0.8", 0.2], ["E1", 0.2], ["L2+0.3", 1], ["L5+0.45", 1],
                            ["L5+0.5", 0], ["END", 0]]},
                  {"parts": ["Tear drain", "Upper canaliculus"],  # see the tears flowing inside in the overview
                   "keys": [["L1-0.3", 1], ["L10+1.6", 1], ["L10+2.4", 0.55], ["L11+0.4", 0.55], ["L11+1.2", 1],
                            ["END", 1]]}],
        "glows": [{"parts": ["Lacrimal gland.r"], "keys": [[0, 0], ["L1+0.6", 0], ["L1+1.2", 0.35], ["E1", 0.15],
                                                           ["L9", 0.15], ["L9+0.6", 0.4], ["END", 0.4]]}],
        "drops": [{"name": "Tear", "path": "across", "frac": True, "size": 0.0009,
                   "at": [["L1+0.9", 0.0], ["L2+0.2", 0.06], ["E2", 0.5], ["L3+2.6", 0.93], ["L5+0.2", 0.95],
                          ["L5+0.7", 1.0]],
                   "grow": [[0, 0], ["L1+0.9", 0], ["L1+1.5", 1], ["L5+0.4", 1], ["L5+0.8", 0]]},
                  {"name": "Tear drop", "path": "drain", "frac": True, "size": 0.00042,
                   "at": DROP_S, "grow": [[0, 0], ["L5+0.5", 0], ["L5+0.8", 1], ["L8+2.6", 1], ["L8+3.0", 0]]}],
        "trains": [{"name": "Tear film", "path": "across", "n": 10, "v": 0.006, "size": 0.00055, "rim": 4.0,
                    "show": [[0, 0], ["L9", 0], ["L9+0.8", 1], ["END", 1]]},
                   {"name": "Tears down", "path": "drain", "n": 26, "v": 0.010, "size": 0.0004, "rim": 4.0,
                    "show": [[0, 0], ["L8+2.6", 0], ["L9+0.8", 1], ["END", 1]]},
                   {"name": "Tears up", "path": "upper", "n": 6, "v": 0.006, "size": 0.0004, "rim": 4.0,
                    "show": [[0, 0], ["L9+0.4", 0], ["L9+1.2", 1], ["END", 1]]},
                   {"name": "Tears over", "path": "cheek", "n": 7, "v": 0.012, "size": 0.0009, "open_end": True, "rim": 4.0,
                    "show": [[0, 0], ["L10", 0], ["L10+0.4", 1], ["END", 1]]},
                   {"name": "Runny nose", "path": "nose", "n": 12, "v": 0.012, "size": 0.0006, "open_end": True, "rim": 4.0,
                    "show": [[0, 0], ["L10+1.0", 0], ["L10+1.6", 1], ["END", 1]]}],
        "lights": [{"type": "AREA", "at": eye_pt(-28, 24, 0.07), "aim": EYE_C,
                    "diffuse": 0.0, "rgb": [1.0, 0.97, 0.93], "size": 0.02, "power": 0.4},  # a crisp window catchlight in the wet eye, nothing else
                   {"at": [-0.0050, -0.0700, 1.5585], "power": 0.0025, "rgb": [1.0, 0.80, 0.66], "size": 0.002,
                    "keys": [[0, 0], ["L7+2.0", 0], ["L8+0.3", 1], ["L9+0.8", 1], ["L9+1.4", 0]]},
                   {"at": [-0.0055, -0.0560, 1.5590], "power": 0.0012, "rgb": [0.75, 0.85, 1.0], "size": 0.002,
                    "keys": [[0, 0], ["L7+2.0", 0], ["L8+0.3", 1], ["L9+0.8", 1], ["L9+1.4", 0]]}],
        "cam": TEAR_CAM, "hook_cam": HOOK_CAM,
        "rides": [{"path": "drain", "frac": True, "t": ["L5+0.5", "L8+0.3"], "s": RIDE_S, "lead": 0.003, "lens": 18,
                   "up": [0, -1, 0.2], "blend": 0.6}],
        "cam_light": {"power": 0.0008, "rgb": [1.0, 0.86, 0.74], "keys": [[0, 0], ["L5+0.4", 0], ["L5+1.0", 1],
                                                                          ["L8+0.6", 1], ["L8+1.2", 0]]}},
    "organ": {
        "notes": [
            note("Tear gland\n(makes your tears)", ["L1+0.8", "E1+0.3"], {"xyz": GLAND}, [560, 1080]),
            note("Tears spread\nacross your eye", ["L2+0.6", "E2+0.3"], {"xyz": eye_pt(2, -6, EYE_R + 0.0008)},
                 [420, 1130], BLUE_N),
            note("Tiny drain holes\n(one in each eyelid)", ["L3+1.6", "E4+0.3"], {"xyz": P_LO}, [600, 1110]),
            note("Tiny drain channels", ["L5+0.8", "E5+0.3"], None, [540, 1130], WHITE),
            note("Tear sac\n(lacrimal sac)", ["L6+1.0", "E6+0.4"], None, [540, 1110]),
            note("Tear duct\n(nasolacrimal duct)", ["L7+0.8", "L8+0.1"], None, [540, 1120], BLUE_N),
            note("Into your nose", ["L8+0.6", "E8+0.3"], {"obj": "Tear drop"}, [420, 1150], WHITE),
            note("More tears than\nthe drain can handle", ["L9+0.5", "E9+0.3"], None, [540, 1120], GOLD_N),
            note("Down your cheeks", ["L10+0.2", "L10+2.0"], {"xyz": CHEEK[2]}, [380, 1110], WHITE),
            note("Into your nose", ["L10+2.0", "END"], {"xyz": NOSE_OUT[2]}, [600, 1120], BLUE_N),
        ]},
}

def crying(lines):
    """Kokoro says "tears" the crying way here, but the bank marks every tear (tests: it means a rip elsewhere)."""
    import re
    return [re.sub(r"\b([Tt]ears)\b", r"[\1](tˈɪɹz)", x) for x in lines]


TEARS = item(
    "fmt-types-144", "why_tears", "Why does your nose run when you cry?", "Tear drainage",
    "Ever wondered why your nose runs when you cry? Let's follow one teardrop.", "WHY DOES YOUR NOSE RUN WHEN YOU CRY?",
    crying(["Your tears are made by a gland above the outer corner of each eye.",
     "Each blink helps spread the tears across your eye.",
     "Tears drain away through tiny holes at the inner corner of your eyelids.",
     "There's one in your upper eyelid, and one in your lower eyelid.",
     "Each hole opens into a tiny channel that carries tears toward your nose.",
     "The two channels empty into a small sac by your nose, the lacrimal sac.",
     "From there, a duct runs down through the bone, into your nose.",
     "So even on a normal day, your tears drain into your nose.",
     "When you cry, you make far more tears than these tiny holes can drain.",
     "Some spill down your cheeks, and the extra also drains into your nose.",
     "That's why your nose runs when you cry: your extra tears drain into it."]),
    TEAR_SHOW, "Send this to the friend who cries at every movie.", "Send this to the friend who cries at every movie 🎬",
    "Tears are made mainly by the lacrimal gland, behind the upper outer corner of each eye, and blinking spreads them "
    "across the eye. They drain through two tiny openings, the lacrimal puncta, one in the upper and one in the lower "
    "eyelid near the inner corner of the eye. Each opens into a small channel (a canaliculus); the canaliculi empty into "
    "the lacrimal sac, which sits in a groove formed by the lacrimal bone and the maxilla, beside the nose. From the sac, "
    "the nasolacrimal duct runs down through a bony canal and opens into the nose, under the inferior nasal concha. When "
    "you cry, you make more tears than the puncta can drain: some spill onto your cheeks, and the extra drains down the "
    "duct into your nose, which is why your nose runs.",
    ["https://my.clevelandclinic.org/health/body/24415-lacrimal-apparatus",
     "https://my.clevelandclinic.org/health/diseases/17540-tear-system",
     "https://openstax.org/books/anatomy-and-physiology-2e/pages/14-1-sensory-perception",
     "https://www.kenhub.com/en/library/anatomy/lacrimal-apparatus",
     "https://www.elsevier.com/resources/anatomy/eye-accessory-visual-structures/lacrimal-apparatus/nasolacrimal-duct/15206"],
    ["#anatomy", "#tears", "#eyes", "#anatomyandphysiology", "#nursingstudent"],
    "Everyone who has cried (the whole audience): 'your eyelids have drain holes that empty into your nose' is a "
    "surprise people send to the friend who cries at every movie (teasing, 'this is you'), and A&P, nursing and "
    "optometry students keep it for the lacrimal apparatus in order: gland, puncta, canaliculi, sac, nasolacrimal duct.",
    "Why does your nose run when you cry? Your eyelids have tiny drain holes, and they empty into your nose 😢",
    backdrop=WARM, stage=WARM_STAGE, speed=1.05, hook_speed=1.1)

# =====================================================================================================================
# fmt-types-145: why your foot falls asleep. Model "leg" (the right leg in body coordinates: lateral is -x, the back +y,
# z up). The atlas has no nerves, so the sciatic nerve and its two branches are thick, glowing tubes (render/types_scene.py
# "nerves"), their paths measured against the bones: the sciatic a little behind the femur, the common fibular wrapping
# the neck of the fibula. Fibula sections measured Dec 19 from the .blend: the head at z 0.405 (centre -0.113, 0.043;
# lateral edge x -0.124), the neck at z 0.385 (centre -0.109, 0.042; lateral -0.119, front y 0.034, back 0.050).
# The other knee is a see-through "capsule" sac that swells against the nerve there, and the nerve is flattened.
# =====================================================================================================================
SPLIT = [-0.090, 0.070, 0.53]
SCIATIC = [[-0.100, 0.046, 0.88], [-0.098, 0.050, 0.78], [-0.095, 0.054, 0.68], [-0.092, 0.062, 0.60], SPLIT]
TIBIAL = [SPLIT, [-0.086, 0.076, 0.44], [-0.082, 0.070, 0.34], [-0.076, 0.066, 0.22],
          [-0.066, 0.074, 0.12], [-0.060, 0.070, 0.07], [-0.066, 0.046, 0.03]]
FIBULAR = [SPLIT, [-0.106, 0.070, 0.47], [-0.120, 0.062, 0.425], [-0.1275, 0.050, 0.394],
           [-0.1265, 0.039, 0.384], [-0.1225, 0.029, 0.377], [-0.124, 0.026, 0.30], [-0.118, 0.032, 0.20],
           [-0.112, 0.026, 0.12], [-0.104, 0.006, 0.086], [-0.098, -0.028, 0.068], [-0.096, -0.058, 0.048]]


def share(path, i):
    """How far along the path (0-1, by length) its point i is; the renderer measures the smoothed curve, which agrees
    to within a couple of percent."""
    d = [0.0]
    for a, b in zip(path, path[1:]):
        d.append(d[-1] + math.dist(a, b))
    return d[i] / d[-1]


LEN = lambda p: sum(math.dist(a, b) for a, b in zip(p, p[1:]))  # noqa: E731
SIG, ZAPC, DARK, PINS = (0.80, 0.96, 1.0), (0.85, 0.02, 0.01), (0.04, 0.06, 0.16), (1.0, 0.97, 0.6)
NUMB = (0.25, 0.35, 0.75)
SQ0, SQ1 = share(FIBULAR, 2) - 0.01, share(FIBULAR, 5) + 0.01  # the stretch round the neck of the fibula


def at(line, secs):
    return f"{line}+{secs:.2f}" if secs >= 0 else f"{line}{secs:.2f}"


def pulse(path, line, t0, speed=0.30, stop=None, colour=SIG, strength=7.0, width=0.09):
    """A pulse starting `t0` s after line `line` begins: its centre and amount keys, and when it ends (line, secs)."""
    length = LEN(path)
    hi = 1.12 if stop is None else stop
    dur = length * (hi + 0.12) / speed
    return {
        "centre": [[at(line, t0), -0.12], [at(line, t0 + dur), hi]],
        "keys": [[at(line, t0 - 0.02), 0], [at(line, t0), 1], [at(line, t0 + dur), 1], [at(line, t0 + dur + 0.1), 0]],
        "width": width, "soft": width, "color": list(colour), "strength": strength}, t0 + dur


def train(line, t0, t1, u0, u1, period, dur, colour=PINS, strength=8.0, width=0.05, phase=0.0):
    """Sparks (pins and needles) running from u0 to u1, each taking `dur` s, one every `period` s, from t0 to t1 (s after
    line `line`)."""
    centre, keys, t = [], [[at(line, t0 - 0.02), 0]], t0 + phase
    while t + dur < t1:
        centre += [[at(line, t), u0], [at(line, t + dur), u1]]
        keys += [[at(line, t), 0], [at(line, t + 0.04), 1], [at(line, t + dur - 0.05), 1], [at(line, t + dur), 0]]
        t += period
    return {"centre": centre, "keys": keys, "width": width, "soft": width, "color": list(colour), "strength": strength}


def nerve_glows():
    sci, ra = pulse(SCIATIC, "L2", 0.4)[0], pulse(SCIATIC, "L3", 0.3)
    sci2, t_sci = ra
    fib_a, t_fa = pulse(FIBULAR, "L3", t_sci)
    tib_a, _ = pulse(TIBIAL, "L3", t_sci)
    fib_c, _ = pulse(FIBULAR, "L5", 0.3, speed=0.34)
    sci_d, t_d = pulse(SCIATIC, "L9", 0.0, speed=0.38)
    fib_d, _ = pulse(FIBULAR, "L9", t_d, speed=0.38, stop=SQ0 - 0.01, colour=SIG)
    stop_flash = {"u": [SQ0 - 0.06, SQ0 + 0.02], "soft": 0.03, "color": [1.0, 0.25, 0.1], "strength": 6.0,
                  "keys": [["L9+0.0", 0], [at("L9", t_d + 0.8), 0], [at("L9", t_d + 0.95), 1], [at("L9", t_d + 1.4), 0]]}
    squeezed = {"u": [SQ0, SQ1], "soft": 0.03, "color": list(ZAPC), "strength": 1.0,
                "keys": [[0, 0], ["L7+1.2", 0], ["L7+1.6", 1], ["E9", 1], ["L10+0.6", 0]]}
    # numb: the stretch below the squeeze dims (then flickers back, the dimmer failing as the sparks run)
    numb = {"u": [SQ1 + 0.02, 1.0], "soft": 0.06, "color": list(DARK), "strength": 0.0,
            "keys": [[0, 0], ["L9+1.0", 0], ["L9+1.9", 1], ["L10+0.6", 1], ["L10+0.9", 0.45], ["L10+1.1", 0.9],
                     ["L10+1.4", 0.3], ["L10+1.6", 0.7], ["L10+2.0", 0.15], ["L10+2.3", 0.5], ["L10+3.0", 0]]}
    sparks = [train("L10", 0.8, 8.0, SQ1 + 0.02, 1.05, 0.62, 0.5, phase=ph) for ph in (0.0, 0.15, 0.31, 0.46)]
    return ({"sci": [sci, sci2], "tib": [tib_a], "fib": [fib_a, fib_c, fib_d, stop_flash, squeezed, numb] + sparks},
            {"sci": [sci_d]})


def thick_nerves():
    g, extra = nerve_glows()
    return [
        {"name": "Sciatic nerve", "path": SCIATIC, "radius": [[0, 0.0120], [1, 0.0098]], "glow": 0.55,
         "glows": g["sci"] + extra["sci"]},
        {"name": "Tibial nerve", "path": TIBIAL, "radius": [[0, 0.0082], [0.6, 0.0072], [1, 0.0046]], "glow": 0.55,
         "glows": g["tib"]},
        {"name": "Common fibular nerve", "path": FIBULAR, "radius": [[0, 0.0080], [0.35, 0.0072], [1, 0.0046]],
         "glow": 0.55, "glows": g["fib"],
         "squeeze": {"u": [SQ0, SQ1], "dir": [1.0, 0.1, 0.0], "to": 0.28, "wide": 1.7, "push": 0.0025,
                     "keys": [[0, 0], ["L7+0.5", 0], ["L7+1.3", 1], ["E9", 1], ["L10+0.5", 1], ["L10+1.0", 0]]}},
    ]


NERVES = thick_nerves()
SCI, TIB, FIB = "Sciatic nerve", "Tibial nerve", "Common fibular nerve"
FOOT_TOP = ["First metatarsal bone.r", "Second metatarsal bone.r", "Third metatarsal bone.r", "Fourth metatarsal bone.r",
            "Fifth metatarsal bone.r", "Medial cuneiform bone.r", "Intermediate cuneiform bone.r",
            "Lateral cuneiform bone.r", "Cuboid bone.r", "Navicular bone.r"]
LEG_PARTS = ["Femur.r", "Patella.r", "Tibia.r", "Fibula.r", "Talus.r", "Calcaneus.r"] + FOOT_TOP + \
    [f"{k} phalanx of {f} finger of foot.r" for f in ("first", "second", "third", "fourth", "fifth")
     for k in ("Proximal", "Middle", "Distal") if not (k == "Middle" and f in ("first", "fifth"))]
NECK = [-0.1265, 0.040, 0.385]


def flicker(parts, line, seed):
    """Pins and needles in the foot's bones: each sparks at its own odd moments for about 3 s."""
    out = []
    for i, n in enumerate(parts):
        ks, t = [[0, 0], [f"L{line}", 0]], 0.1 + ((seed + i * 7) % 5) * 0.07
        while t < 3.0:
            ks += [[f"L{line}+{t:.2f}", 0], [f"L{line}+{t + 0.06:.2f}", 1], [f"L{line}+{t + 0.2:.2f}", 0]]
            t += 0.35 + ((seed + i * 3 + int(t * 10)) % 4) * 0.12
        out.append({"parts": [n], "color": list(PINS), "strength": 2.6, "keys": ks})
    return out


LEG_SHOW = {
    "model": "leg", "parts": LEG_PARTS, "orient": [0, 0, 118],
    "frame": [[-0.15, -0.14, 0.0], [-0.03, 0.09, 0.89]],
    "nerves": NERVES,
    "tint": [{"parts": LEG_PARTS, "to": [0.60, 0.63, 0.70], "at": [-1, 0]}],  # muted bones, so the nerve is what glows
    "sacs": [{"name": "Other knee", "at": {"xyz": [-0.153, 0.040, 0.388]}, "axis": [{"xyz": [-0.153, 0.04, 0.36]}, {"xyz": [-0.153, 0.04, 0.42]}],
              "size": [0.026, 0.024, 0.03], "kind": "capsule",
              "keys": [[0, 0], ["L7+0.2", 0], ["L7+0.9", 1.0], ["L7+1.4", 1.07], ["E9", 1.07], ["L10+0.3", 1.07],
                       ["L10+1.0", 0]], "wobble": [["L7+1.3", 0.04]]}],
    "flares": [
        {"parts": FOOT_TOP, "color": list(NUMB), "strength": 0.4,
         "keys": [[0, 0], ["L9+0.6", 0], ["L9+1.4", 1], ["L10+0.6", 1], ["L11", 0]]},
        {"parts": ["Fibula.r"], "color": [0.95, 0.62, 0.05], "strength": 0.4,
         "keys": [[0, 0], ["L5+0.6", 0], ["L5+1.2", 1], ["E6", 1], ["E6+0.6", 0]]},
    ] + flicker(FOOT_TOP, 11, 1),
    "pin": {"xyz": NECK}, "focus": {"xyz": NECK}, "zoom": 0.3, "chart_t": 1.0,
    "clear_parts": ["Patella.r"],
    "cam": [[-0.45, 1.0, -10, [-0.09, 0.0, 0.45]], ["E1", 0.95, -4, [-0.09, 0.0, 0.45]],
            ["E2", 0.62, 6, [-0.095, 0.06, 0.66]], ["E3", 0.5, 12, [-0.095, 0.07, 0.56]],
            ["E4", 0.4, 16, [-0.105, 0.06, 0.48]], ["E5", 0.3, 8, NECK], ["E6", 0.26, 2, NECK],
            ["E7", 0.3, -4, NECK], ["E8", 0.28, -8, NECK], ["E9", 0.62, -12, [-0.11, 0.02, 0.25]],
            ["E10", 0.42, -6, [-0.115, 0.03, 0.32]], ["E11", 0.6, 0, [-0.11, 0.02, 0.25]],
            ["END+4", 0.66, 8, [-0.11, 0.02, 0.28]]],
    "flash_window": ["L7+0.6", "L9+1.5"],
    "organ": {"notes": [
        note("Sciatic nerve", ["L2+0.5", "E3"], {"xyz": SCIATIC[1]}, [560, 1080]),
        note("Splits in two", ["L4+0.5", "E4+0.3"], {"xyz": SCIATIC[-1]}, [560, 1080], WHITE),
        note("Common fibular nerve", ["L5+0.4", "E5"], {"xyz": FIBULAR[2]}, [560, 1100]),
        note("Fibula", ["L5+1.4", "E5+0.3"], pt("Fibula.r", [0.5, 0.5, 0.6]), [400, 1150], WHITE),
        note("Close to the surface", ["L6+0.4", "E6+0.3"], {"xyz": NECK}, [600, 1120], GOLD_N),
        note("Pressure from\ncrossing your legs", ["L7+1.0", "E8"], [], [540, 1110], RED_N),
        note("Squeezed:\nnerve + blood supply", ["L8+0.3", "E8+0.3"], {"xyz": NECK}, [560, 1110], RED_N),
        note("Numb: top of foot,\noutside of shin", ["L9+0.8", "E9+0.5"], pt("Second metatarsal bone.r", [0.5, 0.5, 0.5]),
             [520, 1110], BLUE_N),
        note("Blood flows back", ["L10+0.5", "E10+0.3"], [], [540, 1120], WHITE),
        note("Pins and needles", ["L11+0.2", "E11+0.5"], [], [540, 1120], GOLD_N),
        note("Keeps happening?\nSee a doctor", ["L12+0.3", "END"], [], [540, 1110], WHITE),
    ]},
}

FOOT = item(
    "fmt-types-145", "why_foot_asleep", "Why does your foot fall asleep?", "Foot falls asleep",
    "Why does your foot fall asleep?", "WHY DOES YOUR FOOT FALL ASLEEP?",
    ["Your foot doesn't really fall asleep. A nerve is being squeezed.",
     "This is your [sciatic](saɪˈætɪk) nerve, the biggest nerve in your body.",
     "It runs down the back of your thigh, carrying signals for your leg.",
     "In the lower back of your thigh, it usually splits in two.",
     "One branch, the common fibular nerve, wraps around the fibula.",
     "There, it runs close to the surface, with little padding over the bone.",
     "Cross your legs, and your other knee can press it against the bone.",
     "The pressure squeezes the nerve, and the tiny blood vessels that feed it.",
     "Its signals stop getting through, so part of your leg and foot goes numb.",
     "Uncross your legs, and blood flows back. The nerve wakes up again.",
     "As the nerve recovers, it tingles: that's the pins and needles.",
     "If it passes in minutes, it's harmless. If it keeps happening, see a doctor."],
    LEG_SHOW, "Send this to the friend who always sits cross-legged.",
    "Send this to the friend who always sits cross-legged 🦵",
    "A foot 'falls asleep' when pressure on a nerve interferes with it and with its blood supply (Merck Manual). The "
    "sciatic nerve, the largest nerve in the body, runs down the back of the thigh and usually splits into the tibial "
    "and common fibular (peroneal) nerves in the lower thigh. The common fibular nerve wraps around the neck of the "
    "fibula just below the knee, where it lies close to the surface, so habitual leg crossing can compress it "
    "(MedlinePlus); it carries feeling from the top of the foot and the outer lower leg. When the pressure comes off, "
    "blood flow returns and the nerve fires again, felt as pins and needles, which usually fade within minutes. See a "
    "doctor if it keeps happening, lasts, or comes with weakness or trouble walking (Cleveland Clinic).",
    ["https://www.merckmanuals.com/home/multimedia/table/when-the-foot-is-asleep",
     "https://my.clevelandclinic.org/health/body/21618-sciatic-nerve",
     "https://medlineplus.gov/ency/article/000791.htm",
     "https://health.clevelandclinic.org/worry-pins-needles",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC8567814"],
    ["#anatomy", "#nerves", "#sciatica", "#anatomyandphysiology", "#physicaltherapy"],
    "Everyone whose foot has fallen asleep (everyone): they send it to the friend who always sits cross-legged (teasing "
    "plus a calm 'see a doctor if it keeps happening' line), and A&P, PT and nursing students keep it for the sciatic "
    "nerve's split and the common fibular nerve at the fibular neck, a classic exam injury site.",
    "Why does your foot fall asleep? It's a nerve squeezed against bone, and here's the exact spot 🦵")


# =====================================================================================================================
# Loop trials (anatomy/loop.py): 6.4 s seamless loops, no voice, the hook question with its arrow, the whole answer as a
# numbered list in the caption. Hand-posted Instagram trial reels, never the studio queue.
# =====================================================================================================================
ZA = CREDIT
SAVE = "Save this for your exam 📌"
NAVY = {"light": [[96, 116, 156], [36, 48, 80]]}  # the navy studio of fmt-types-135's look test (Dec 18), as loop_bank
GUT = ["Stomach", "Duodenum", "Ascending colon", "Transverse colon", "Descending colon", "Sigmoid colon"]
GUT_TISSUE = {"Stomach": "mucosa", "Duodenum": "mucosa", "Ascending colon": "esophagus", "Transverse colon": "esophagus",
              "Descending colon": "esophagus", "Sigmoid colon": "esophagus"}


def loop(slug, hook, show, cam, caption, who, sources, shift=(0, 250), **kw):
    return {"id": f"loop-why-{slug}", "for": who, "hook": hook, "music": "lofi-12", "beats": 8, "scene": "parts",
            "show": show, "cam": cam, "shift": list(shift), "backdrop": NAVY, "stage": {"exposure": -0.9},
            "caption": {**caption, "save": SAVE}, "credit": ZA, "sources": sources,
            "series_name": "Why does your body do that?", **kw}


L = 6.4  # every loop: 8 beats of lofi-12 (75 bpm)


def cyc(keys):
    """Keys in seconds over one loop, checked cyclic: they start at 0 and end at L on the same value."""
    assert keys[0][0] == 0 and keys[-1][0] == L and keys[0][1:] == keys[-1][1:], keys
    assert all(x[0] < y[0] for x, y in zip(keys, keys[1:])), keys
    return keys


def phase(keys):
    """Move keys in seconds -> anatomy/loop.py's phase keys (0-1)."""
    return [[round(k[0] / L, 6)] + k[1:] for k in cyc(keys)]


# --- stomach growl (rebuilt Dec 20 with the mechanism moving): the stomach and duodenum, see-through, squeezed by
# rings of muscle that travel from the stomach's body to the pylorus and on round the duodenum, twice a loop
# (peristalsis), pushing gas bubbles and the stomach's contents along in surges; the camera drifts along the gut.
# Centre line measured Dec 20 (abdomen@world, slices of the atlas meshes): fundus top x 0.06 z 1.22, body down the
# left (x 0.065-0.09), antrum across at z 1.13 (y -0.06), pylorus x -0.025; duodenum bulb x -0.035 z 1.13, down at
# x -0.053 to z 1.09, across at z 1.056, up to x 0.026 z 1.091. Stomach about 0.035 m across the middle, duodenum 0.011.
STOMACH_C = [[0.060, -0.028, 1.215], [0.070, -0.030, 1.190], [0.072, -0.035, 1.163], [0.065, -0.045, 1.143],
             [0.045, -0.058, 1.133], [0.020, -0.065, 1.130], [0.000, -0.068, 1.131], [-0.015, -0.062, 1.129],
             [-0.025, -0.057, 1.131]]
DUODENUM_C = [[-0.033, -0.040, 1.132], [-0.042, -0.030, 1.128], [-0.050, -0.020, 1.112], [-0.053, -0.018, 1.092],
              [-0.045, -0.025, 1.068], [-0.030, -0.032, 1.056], [-0.012, -0.039, 1.058], [0.003, -0.041, 1.072],
              [0.014, -0.041, 1.088], [0.026, -0.040, 1.091]]
SQUEEZE_FIRST, SQUEEZE_LAST, SQUEEZE_W = 0.45, 2.75, 0.45  # the wave crosses in 2.3 s, twice a loop, all rest at frame 0


def squeezes():
    """Rings along the gut from the stomach's body (no squeeze in the fundus) to the end of the duodenum, each
    squeezing in turn as the wave passes, twice a loop."""
    line = [(c, "Stomach", 0.050, 0.022, 0.5) for c in STOMACH_C[2:]] + \
           [(c, "Duodenum", 0.016, 0.008, 0.45) for c in DUODENUM_C[1:-1]]
    pts = STOMACH_C[1:] + DUODENUM_C
    out = []
    for i, (c, part, radius, half, sq) in enumerate(line):
        j = pts.index(c)
        ax = [round(pts[j + 1][k] - pts[j - 1][k], 4) for k in range(3)]
        t = round(SQUEEZE_FIRST + (SQUEEZE_LAST - SQUEEZE_FIRST) * i / (len(line) - 1), 3)
        keys = [[0, 0.0]] + [[round(t + d + h, 3), v] for d in (0, L / 2) for h, v in
                             ((-SQUEEZE_W, 0.0), (0, 1.0), (SQUEEZE_W, 0.0))] + [[L, 0.0]]
        keys = [k for n, k in enumerate(keys) if n == 0 or k[0] > keys[n - 1][0]]
        out.append({"part": part, "near": c, "axis": ax, "radius": radius, "half": half, "squeeze": sq, "keys": cyc(keys)})
    return out


STOMACH = loop(
    "stomach-growl", "Stomach growling in a quiet class? Here's why ↓",
    {"model": "abdomen@world", "parts": ["Stomach", "Duodenum"], "orient": [0, 0, 0], "smooth": ["Stomach", "Duodenum"],
     "frame": [[-0.07, -0.09, 1.04], [0.11, 0.02, 1.235]],
     "organ": {"tissue": {"Stomach": "mucosa", "Duodenum": "mucosa"}, "alpha": {"Stomach": 0.64, "Duodenum": 0.7},
               "swell": squeezes(),
               "flows": [{"name": "Gas", "kind": "air", "path": [{"xyz": c} for c in STOMACH_C + DUODENUM_C], "n": 9,
                          "size": 0.0034, "spread": 0.004, "v": [[0, 0.06]], "osc": [[0, 0.05]], "hz": round(2 / L, 6),
                          "period": L, "seed": 11},
                         {"name": "Contents", "kind": "chyme", "path": [{"xyz": c} for c in STOMACH_C], "n": 40,
                          "size": 0.0021, "spread": 0.012, "v": [[0, 0.03]], "osc": [[0, 0.025]], "hz": round(2 / L, 6),
                          "period": L},
                         {"name": "Contents on", "kind": "chyme", "path": [{"xyz": c} for c in DUODENUM_C], "n": 26,
                          "size": 0.0015, "spread": 0.0035, "v": [[0, 0.035]], "osc": [[0, 0.03]], "hz": round(2 / L, 6),
                          "period": L, "seed": 7}]},
     "pin": {"xyz": [0.03, -0.05, 1.14]}, "zoom": 1.0},
    {"zoom": 1.08, "turn": [0, 18, 2], "push": 0.2, "push_cycles": 1, "track": [[0, 0.03, -0.04, 1.145], [0.5, 0.01, -0.04, 1.132], [1, 0.03, -0.04, 1.145]]},
    {"lists": [{"items": [
         "The sound's name: borborygmi",
         "Stomach and intestines squeeze food, fluid, gas along: peristalsis",
         "Gas and fluid moving through those tubes make the rumble",
         "It happens hungry or full, but usually louder when empty",
         "Empty means no food to muffle the sound",
         "Between meals, roughly every couple of hours, a wave sweeps leftovers through",
         "It's called the migrating motor complex",
         "The hormone motilin is thought to help start those waves",
         "Usually normal; see a doctor for belly pain or lasting digestive symptoms"]}],
     "send": "Send this to the friend whose stomach growls in every quiet class",
     "hashtags": ["#anatomy", "#digestion", "#guthealth", "#anatomyandphysiology", "#science"]},
    "Everyone (a stomach growling in a quiet room is universal); they send it to the friend whose stomach always growls "
    "in class, and A&P students save the peristalsis and migrating motor complex lines.",
    ["https://www.harvardhealth.org/digestive-health/stomach-growling-and-other-digestive-noise",
     "https://www.scientificamerican.com/article/why-does-your-stomach-gro/"],
    shift=(60, 530), pointer="Answer in caption")

FREEZE_PARTS = ["Frontal bone", "Parietal bone.r", "Parietal bone.l", "Temporal bone.r", "Temporal bone.l",
                "Occipital bone", "Sphenoid bone", "Ethmoid bone", "Zygomatic bone.r", "Zygomatic bone.l", "Maxilla.r",
                "Maxilla.l", "Nasal bone.r", "Nasal bone.l", "Palatine bone.r", "Palatine bone.l", "Vomer",
                "Lacrimal bone.r", "Lacrimal bone.l"]  # no jaw, the head tipped back: the roof of the mouth shows
# --- brain freeze (rebuilt Dec 20 with the mechanism moving): a scoop of ice cream rides in and presses on the roof
# of the mouth (frame 0 is the touch), the palate glows cold, the palatine arteries on it widen and throb (one idea:
# vessels reacting to cold), signals run up the maxillary branch of the trigeminal nerve to its ganglion, and the
# forehead lights up, throbbing, where the pain is felt (referred pain: no signal goes out to the forehead, so the
# forehead's own branch, V1, is drawn but stays dark). Then the scoop melts away and the next one comes in.
# Palate measured Dec 20 (head model, body coordinates): the vault's oral surface is z 1.546-1.549 at x 0 from y
# -0.07 to -0.035, the tooth sockets z 1.538 at x +-0.02-0.03; the head is turned so its right side (x < 0) faces us.
PALATE_ART = {s: [[s * 0.013, -0.043, 1.5445], [s * 0.014, -0.052, 1.5442], [s * 0.0125, -0.062, 1.5445],
                  [s * 0.009, -0.071, 1.5432], [s * 0.004, -0.078, 1.5395]] for s in (1, -1)}
V2 = [[-0.006, -0.071, 1.5428], [-0.0095, -0.062, 1.5438], [-0.011, -0.052, 1.5437], [-0.012, -0.045, 1.5442],
      [-0.016, -0.040, 1.553], [-0.021, -0.036, 1.562], [-0.024, -0.030, 1.572],
      [-0.022, -0.020, 1.578], [-0.020, -0.012, 1.582]]  # along the palate (greater palatine nerve, beside the artery), up its canal, fossa, foramen rotundum, ganglion
V1 = [[-0.020, -0.012, 1.582], [-0.017, -0.030, 1.585], [-0.019, -0.055, 1.592], [-0.022, -0.080, 1.600],
      [-0.023, -0.089, 1.607], [-0.022, -0.091, 1.625], [-0.020, -0.089, 1.645]]  # orbit roof, supraorbital, forehead
ICE_PATH = [{"xyz": [0, -0.16, 1.505]}, {"xyz": [0, -0.12, 1.518]}, {"xyz": [0, -0.085, 1.531]}, {"xyz": [0, -0.06, 1.537]}]
THROB = [[0, 0.0], [0.6, 0.0], [1.0, 1.0], [1.3, 0.55], [1.6, 1.0], [1.9, 0.55], [2.2, 1.0], [2.5, 0.55], [2.8, 1.0],
         [3.8, 0.0], [L, 0.0]]
SIGNAL = [[0, 0.0], [1.4, 0.0], [1.8, 1.0], [3.6, 1.0], [4.0, 0.0], [L, 0.0]]
FREEZE = loop(
    "brain-freeze", "Brain freeze isn't your brain freezing. Here's why ↓",
    {"model": "head", "parts": FREEZE_PARTS, "orient": [-40, 0, 25],
     "frame": [[-0.075, -0.105, 1.50], [0.075, 0.105, 1.71]], "pin": {"xyz": [0.0, -0.06, 1.545]}, "zoom": 0.9,
     "organ": {
         "vessels": [{"name": f"Palatine artery {'lr'[s < 0]}", "pts": PALATE_ART[s], "r": [0.0016, 0.0012],
                      "kind": "artery"} for s in (1, -1)] +
                    [{"name": "Trigeminal V2", "pts": V2, "r": [0.0012, 0.0014], "kind": "nerve"},
                     {"name": "Trigeminal V1", "pts": V1, "r": [0.0013, 0.0009], "kind": "nerve"}],
         "swell": [{"part": f"Palatine artery {x}", "by": 0.0012, "keys": cyc(THROB)} for x in "lr"],
         "glow": [{"parts": ["Palatine artery l", "Palatine artery r"], "color": [1.0, 0.12, 0.08], "keys": cyc(THROB)},
                  {"parts": ["Trigeminal V2"], "color": [1.0, 0.8, 0.2], "keys": cyc([[t, 1.4 * v] for t, v in SIGNAL])}],
         "flows": [{"name": "Signal", "kind": "epi", "path": [{"xyz": p} for p in V2], "n": 7, "size": 0.0016,
                    "v": [[0, 0.025]], "period": L, "show": cyc(SIGNAL)}],
         "lumps": [{"name": "Ice cream", "kind": "ice", "size": [0.013, 0.013, 0.0092], "path": ICE_PATH, "frac": True,
                    "at": cyc([[0, 1.0], [3.0, 1.0], [4.2, 0.85], [4.3, 0.0], [5.4, 0.0], [L, 1.0]]),
                    "grow": cyc([[0, 1.0], [2.6, 1.0], [4.2, 0.0], [4.9, 0.0], [5.3, 1.0], [L, 1.0]]),
                    "spin": round(2 * math.pi / L, 6), "glow": [0.55, 0.85, 1.0],
                    "glow_keys": cyc([[0, 1.0], [1.2, 0.35], [4.0, 0.35], [4.2, 0.0], [5.3, 0.35], [L, 1.0]])}]},
     "flares": [{"parts": ["Palatine bone.r", "Palatine bone.l", "Maxilla.r", "Maxilla.l"], "color": [0.3, 0.7, 1.0],
                 "strength": 1.6, "keys": cyc([[0, 0.3], [0.5, 1.0], [2.4, 0.6], [3.4, 0.0], [5.9, 0.0], [L, 0.3]])},
                {"parts": ["Frontal bone"], "color": [1.0, 0.04, 0.02], "strength": 3.0,
                 "keys": cyc([[0, 0.0], [2.6, 0.0], [3.1, 1.0], [3.5, 0.65], [3.9, 1.0], [4.3, 0.65], [4.7, 0.95],
                              [5.6, 0.0], [L, 0.0]])}]},
    {"zoom": 0.62, "turn": [0, 15, 1], "push": 0.12, "track": [[0, 0.0, -0.05, 1.565], [0.3, -0.006, -0.045, 1.575], [0.6, -0.003, -0.055, 1.592],
                             [0.82, -0.003, -0.055, 1.59], [1, 0.0, -0.05, 1.565]]},
    {"lists": [{"items": [
         "A brief, sharp front-of-head pain after something cold",
         "Medical name: sphenopalatine ganglioneuralgia (ice cream headache)",
         "It starts when cold touches the roof of your mouth",
         "Scientists aren't sure of the exact cause",
         "One idea: blood vessels react to cold, nearby nerves notice",
         "The signals likely travel the trigeminal nerve (face feeling)",
         "Your brain misplaces the pain: forehead or temples (referred pain)",
         "Your brain isn't freezing, and the pain goes away on its own",
         "To ease it: stop, press tongue to roof of mouth, or sip something warm",
         "It usually lasts a few seconds to two minutes"]}],
     "send": "Send this to the friend who eats ice cream way too fast",
     "hashtags": ["#anatomy", "#brainfreeze", "#icecream", "#science", "#nervoussystem"]},
    "Everyone who has had brain freeze; they send it to the friend who eats ice cream too fast, and save the tongue "
    "trick. A&P students get referred pain and the trigeminal nerve in one example.",
    ["https://my.clevelandclinic.org/health/symptoms/21478-brain-freeze",
     "https://www.uclahealth.org/news/article/physiology-ice-cream-headache"],
    shift=(110, 520), pointer="Answer in caption")

# --- why yawns spread (rebuilt Dec 20): the yawn itself, on the airway model (tongue, soft palate, larynx, windpipe)
# with the skull from the head model around it: frame 0 is the widest point, the jaw closing with a breath out, a
# beat shut, then the long, slow opening with air rushing in over the tongue and down the windpipe, the soft palate
# lifting and the tongue dropping with the jaw. The hook is a dare, not a claim.
CONDYLES = [0.0, -0.0071, 1.5736]  # the mandible's two condyles (x +-0.0434), measured Dec 19: the jaw hinges here
AIR_PARTS = ["Trachea", "Thyroid cartilage", "Cricoid cartilage", "Epiglottis", "Hyoid bone", "Tongue",
             "Arytenoid cartilage.l", "Arytenoid cartilage.r", "Median thyrohyoid ligament", "Soft palate",
             "Uvula of palate", "Oesophagus", "Mandible"]  # as scripts/emergency_bank.py, without the neck bones
AIR_TISSUE = {"Trachea": "trachea", "Thyroid cartilage": "cartilage", "Cricoid cartilage": "cartilage",
              "Epiglottis": "mucosa", "Hyoid bone": "bone", "Tongue": "tongue", "Arytenoid cartilage.l": "cartilage",
              "Arytenoid cartilage.r": "cartilage", "Median thyrohyoid ligament": "cartilage", "Soft palate": "mucosa",
              "Uvula of palate": "mucosa", "Oesophagus": "esophagus", "Mandible": "bone"}
AIR_ALPHA = {"Trachea": 0.5, "Thyroid cartilage": 0.45, "Cricoid cartilage": 0.5, "Median thyrohyoid ligament": 0.4,
             "Hyoid bone": 0.5}
AIRWAY = [{"xyz": [0, -0.074, 1.549]}, {"xyz": [0, -0.05, 1.551]}, {"xyz": [0, -0.026, 1.546]},
          {"xyz": [0, -0.012, 1.533]}, {"xyz": [0, -0.011, 1.514]}, {"xyz": [0, -0.013, 1.496]},
          {"xyz": [0, -0.016, 1.479]}, {"xyz": [0, -0.012, 1.466]}, {"centre": "Trachea", "z": [1.455, 1.37], "n": 8}]
AIRWAY_OUT = [{"centre": "Trachea", "z": [1.37, 1.455], "n": 8}] + AIRWAY[-2::-1]
SKULL = [n for n in FREEZE_PARTS]  # the head model's bones but the jaw (the airway model's mandible moves)
JAW = [[0, 34.0], [1.6, 5.0], [2.2, 0.0], [2.8, 6.0], [L, 34.0]]  # degrees open: widest at frame 0


def jaw(scale, slide=(0.0, 0.0)):
    return phase([[t, round(a * scale, 3), 0, 0, 0, round(slide[0] * a / 34, 5), round(slide[1] * a / 34, 5)]
                  for t, a in JAW])


YAWN = loop(
    "yawns-contagious", "Try not to yawn. Why are yawns contagious? ↓",
    {"model": "airway", "parts": AIR_PARTS, "orient": [0, 0, 55], "frame": [[-0.07, -0.11, 1.36], [0.07, 0.06, 1.70]],
     "smooth": ["Tongue"], "pin": {"xyz": CONDYLES}, "zoom": 0.9,
     "organ": {
         "tissue": AIR_TISSUE, "alpha": AIR_ALPHA, "clip": {"Oesophagus": 1.36},
         "also": [{"model": "head", "parts": SKULL, "kind": "bone"}],
         "flows": [{"name": "Air in", "kind": "air", "path": AIRWAY, "n": 60, "size": 0.0015, "spread": 0.003,
                    "open_end": True, "v": [[0, 0.09]], "period": L,
                    "show": cyc([[0, 1.0], [0.9, 1.0], [1.5, 0.0], [2.6, 0.0], [3.2, 1.0], [L, 1.0]])},
                   {"name": "Air out", "kind": "air", "path": AIRWAY_OUT, "n": 40, "size": 0.0012, "spread": 0.003,
                    "v": [[0, 0.12]], "period": L, "strength": 3.0,
                    "show": cyc([[0, 0.0], [0.8, 0.0], [1.2, 1.0], [2.2, 1.0], [2.8, 0.0], [L, 0.0]])}],
         "glow": [{"parts": ["Trachea"], "color": [0.4, 0.8, 1.0],
                   "keys": cyc([[0, 0.6], [1.2, 0.15], [2.8, 0.0], [L, 0.6]])}]},
     "flares": [{"parts": ["Mandible"], "color": [1.0, 0.8, 0.2], "strength": 1.2,
                 "keys": cyc([[0, 0.8], [1.6, 0.1], [3.0, 0.0], [L, 0.8]])}]},
    {"zoom": 1.42, "turn": [0, 22, 2], "push": 0.25, "track": [[0, 0.0, -0.05, 1.54], [0.5, 0.0, -0.042, 1.53], [1, 0.0, -0.05, 1.54]]},
    {"lists": [{"items": [
         "Seeing someone yawn can make you yawn",
         "Scientists still don't know exactly why it spreads",
         "One leading idea: social bonding and empathy (studies disagree)",
         "Some studies: more between family, close friends than strangers",
         "Young kids rarely catch them; more common from around age 4",
         "Chimpanzees catch yawns too; some studies found dogs catch human ones",
         "Why we yawn at all is debated; one idea is that it cools the brain"]}],
     "send": "Send this to the friend who always yawns when you do",
     "hashtags": ["#yawn", "#anatomy", "#brain", "#science", "#psychology"]},
    "Everyone (watching a yawn makes people yawn, which they comment); they send it to the friend who always catches "
    "their yawns. Psych and A&P students get the social-bonding and brain-cooling ideas, honestly hedged.",
    ["https://pmc.ncbi.nlm.nih.gov/articles/PMC3233580", "https://today.uconn.edu/2010/09/when-yawning-isnt-contagious",
     "https://www.scientificamerican.com/blog/thoughtful-animal/searching-for-the-social-in-contagious-yawning/"],
    shift=(60, 620), pointer="Answer in caption",
    moves=[{"parts": ["Mandible"], "pivot": {"xyz": CONDYLES}, "cycles": 1, "keys": jaw(1.0, (-0.006, -0.003))},
           {"parts": ["Tongue"], "pivot": {"xyz": CONDYLES}, "cycles": 1, "keys": jaw(0.55, (-0.003, -0.0015))},
           {"parts": ["Soft palate", "Uvula of palate"], "pivot": {"xyz": [0.0, -0.040, 1.548]}, "cycles": 1,
            "keys": jaw(12 / 34)}])

LOOPS = [STOMACH, FREEZE, YAWN]


ITEMS = [TEARS, FOOT, GOOSE]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
    for q in LOOPS:
        (LOOPS_DIR / f"{q['id']}.json").write_text(json.dumps(q, indent=1, ensure_ascii=False) + "\n")
        print(q["id"])
