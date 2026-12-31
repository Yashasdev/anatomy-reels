"""Writes the three full, immersive versions of the "Why does your body do that?" loop trials (Dec 21, 2026) into
banks/types/why_full.json. Every item carries "hold": true (rendered and queued with keep_hold on Dec 21, so they
wait for a trial hit). Nothing renders a bank item by itself (anatomy/studio.py renders only
queued jobs, `python -m anatomy.types release` only the ids it is given), so they sit until someone queues one.

    python scripts/why_full_bank.py

    fmt-types-150  Why are yawns contagious?        (from loop-why-yawns-contagious)
    fmt-types-151  Why does your stomach growl?     (from loop-why-stomach-growl)
    fmt-types-152  Why does brain freeze happen?    (from loop-why-brain-freeze)

Yashas (Dec 21): people like these "very immersive, like motion graphics with detailed 3D". So each is a one-shot story
as fmt-types-105/106 (scripts/exp_claim_bank.py) and 144 (scripts/body_why_bank.py): one long shot, a CONSTANT moving
camera ("cam" keys, anatomy/types.py STORY_KEYS) that follows the action, every move, glow, squeeze and flow timed to
the line that names it ("L3+0.5": line 3 starts, plus half a second; "E3": it ends), notes instead of step labels, ONE
call to action at the end ("end_on_shot"). The 3D is the loops' own (the loop motion block of render/types_scene.py:
squeezing rings, throbbing vessels, ice cream, gas and chyme particles), so the mechanism the trial showed in a loop is
told here step by step. The look is the loops' navy studio.

Honesty: the yawn's "contagious" half is told as unsolved science (the models can't show a brain catching a yawn, so
the camera pulls back and the jaw yawns again as the idea is named); brain freeze's vessel story is "scientists think".
Every spoken line, note and caption was blind fact-checked (~/.anatomy-studio/checks/<id>-facts.json).
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import body_why_bank as B  # noqa: E402
from body_why_bank import BLUE_N, GOLD_N, NAVY, RED_N, WHITE, item, note  # noqa: E402
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK  # noqa: E402

STAGE = {"exposure": -0.9}
LOOK = {"backdrop": {"light": NAVY["light"], "dark": NAVY["light"], "chart": NAVY["light"]}, "stage": STAGE}
DRAFT = {"hold": True}  # held until a trial hit (Dec 21: the "draft" flag is gone so the clearance record test applies)
SAY = {"speed": 1.05, "hook_speed": 1.1, "line_gap": 0.3}
END_1_5 = {"end_seconds": 1.5}  # the yawn plans at 45.8 s without it: the queue refuses under 45


def L(n, off=0.0):
    """Line n starts (plus off seconds): "L3+0.5"."""
    off = round(off, 3)
    return f"L{n}" if off == 0 else f"L{n}+{off:g}" if off > 0 else f"L{n}{off:g}"


def E(n, off=0.0):
    """Line n ends (plus off seconds)."""
    off = round(off, 3)
    return f"E{n}" if off == 0 else f"E{n}+{off:g}" if off > 0 else f"E{n}{off:g}"


def at(a, b):
    """Two time specs for a note's window."""
    return [a, b]


# =====================================================================================================================
# fmt-types-150: why are yawns contagious? The loop's airway model (tongue, soft palate, larynx, windpipe, jaw) with the
# skull's bones around it. The jaw drops (hinge at the condyles, measured Dec 19), the tongue pulls back and down, the
# soft palate lifts, air rushes in over the tongue and down the windpipe, then out. Then the camera pulls back and the
# jaw yawns again as the "contagious" lines are said (the science is unsolved: notes say so, nothing is drawn as a
# cause). Lines are fixed here; times in the keys are tied to them.
# =====================================================================================================================
YAWN_LINES = [
    "In a yawn, your jaw opens wide.",
    "Your tongue pulls back and down, and your soft palate lifts.",
    "Your throat opens up, and you take a long, deep breath in.",
    "Then you breathe out, and the yawn ends.",
    "Why we yawn at all is debated.",
    "One idea is that it helps cool the brain.",
    "The stranger part: seeing someone yawn can make you yawn.",
    "Scientists still don't know exactly why a yawn spreads.",
    "One popular idea is social bonding and empathy, but studies disagree.",
    "Some studies found yawns spread more among family and friends.",
    "Young children rarely catch yawns.",
    "It becomes more common from around age four.",
    "Chimpanzees catch yawns too.",
    "And some studies found dogs catch human yawns.",
]
OPEN = 34.0  # degrees the jaw drops (the loop's)
SLIDE = (-0.006, -0.003)  # the loop's slide of the jaw's hinge at full open
PALATE_PIVOT = {"xyz": [0.0, -0.040, 1.548]}
# the notes' pins (Dec 31: they sat on the cheekbone and the upper jaw bone): points on the near side of each part that
# the camera sees for the whole note, riding the part as it moves
JAW_PIN = {"part": "Mandible", "xyz": [-0.0297, -0.0581, 1.5177]}  # the body of the lower jaw
AIR_PIN = [0.0, -0.0085, 1.43]  # in the windpipe, in the stream of air (1.49 is behind the open jaw)
PALATE_PIN = {"part": "Soft palate", "xyz": [-0.0144, -0.0293, 1.5462]}  # its back edge, clear of the upper jaw bone


def jaw_pose(t, a, scale=1.0):
    return [t, round(a * scale, 3), 0, 0, 0, round(SLIDE[0] * scale * a / OPEN, 5), round(SLIDE[1] * scale * a / OPEN, 5)]


# the three yawns: (opens from, fully open at, starts closing, closed at)
Y1 = (L(1, 0.35), L(1, 2.0), L(4, 0.5), E(4, 0.2))
Y2 = (L(7, 0.35), L(7, 1.9), L(8, 0.3), L(8, 1.8))
Y3 = (L(13, 0.3), L(13, 1.7), E(14, 0.0), E(14, 1.6))
Y4 = (L(10, 0.2), L(10, 1.2), L(10, 1.9), L(10, 2.8))  # a smaller yawn that spreads (line 10: family and friends)
YAWNS = [(Y1, 1.0), (Y2, 1.0), (Y4, 0.8), (Y3, 1.0)]  # in time order


def yawn_keys(scale):
    k = [jaw_pose(0, 0, scale)]
    for (a, b, c, d), sc in YAWNS:
        k += [jaw_pose(a, 0, scale * sc), jaw_pose(b, OPEN, scale * sc), jaw_pose(c, OPEN, scale * sc), jaw_pose(d, 0, scale * sc)]
    return k


# the tongue and palate keep moving after the jaw has opened (line 2 names them), then follow the jaw in the later yawns
TONGUE = [[0, 0.0, 0, 0, 0, 0, 0], [L(1, 1.2), 0.0, 0, 0, 0, 0, 0], [L(2, 1.4), 18.7, 0, 0, 0, -0.003, -0.0015],
          [L(4, 0.5), 18.7, 0, 0, 0, -0.003, -0.0015], [E(4, 0.2), 0.0, 0, 0, 0, 0, 0]]
PALATE = [[0, 0.0, 0, 0, 0, 0, 0], [L(2, 0.8), 0.0, 0, 0, 0, 0, 0], [L(2, 2.4), 12.0, 0, 0, 0, 0, 0],
          [L(4, 0.5), 12.0, 0, 0, 0, 0, 0], [E(4, 0.2), 0.0, 0, 0, 0, 0, 0]]
for _y, _s in YAWNS[1:]:
    TONGUE += [[_y[0], 0.0, 0, 0, 0, 0, 0], [_y[1], round(18.7 * _s, 2), 0, 0, 0, -0.003 * _s, -0.0015 * _s],
               [_y[2], round(18.7 * _s, 2), 0, 0, 0, -0.003 * _s, -0.0015 * _s], [_y[3], 0.0, 0, 0, 0, 0, 0]]
    PALATE += [[_y[0], 0.0, 0, 0, 0, 0, 0], [_y[1], round(12.0 * _s, 2), 0, 0, 0, 0, 0], [_y[2], round(12.0 * _s, 2), 0, 0, 0, 0, 0],
               [_y[3], 0.0, 0, 0, 0, 0, 0]]

BREATH_IN = [[0, 0.0], [L(3, 0.0), 0.0], [L(3, 0.6), 1.0], [E(3, 0.0), 1.0], [E(3, 0.6), 0.0],
             [L(7, 1.1), 0.0], [L(7, 1.7), 1.0], [L(8, 0.1), 1.0], [L(8, 0.7), 0.0],
             [L(10, 0.8), 0.0], [L(10, 1.3), 1.0], [L(10, 1.9), 1.0], [L(10, 2.3), 0.0],
             [L(13, 1.0), 0.0], [L(13, 1.6), 1.0], [E(14, 0.0), 1.0], [E(14, 0.7), 0.0]]
BREATH_OUT = [[0, 0.0], [L(4, 0.0), 0.0], [L(4, 0.5), 1.0], [L(4, 1.9), 1.0], [E(4, 0.6), 0.0],
              [L(8, 0.8), 0.0], [L(8, 1.3), 1.0], [L(8, 2.3), 1.0], [L(8, 2.8), 0.0],
              [L(10, 2.0), 0.0], [L(10, 2.4), 1.0], [L(10, 3.0), 0.0],
              [E(14, 0.4), 0.0], [E(14, 0.9), 1.0], [E(14, 1.9), 0.0]]

F_MOUTH, F_JAW, F_PAL = [0.0, -0.05, 1.54], [0.0, -0.04, 1.55], [0.0, -0.035, 1.55]
F_THROAT, F_PIPE, F_HEAD = [0.0, -0.013, 1.49], [0.0, -0.012, 1.43], [0.0, -0.02, 1.57]
F_TOP, F_CHIN = [0.0, -0.015, 1.64], [0.0, -0.045, 1.53]
# the camera: always moving. In on the jaw as it drops, round to the soft palate, down the windpipe with the air, back out
# to the whole head, then a slow orbit while the science is told
YAWN_CAM = [
    [-0.45, 1.35, -16, F_MOUTH], [L(1, 0.9), 1.1, -8, F_MOUTH], [E(1, 0.0), 0.9, 0, F_JAW],
    [L(2, 1.2), 0.78, 8, F_PAL], [E(2, 0.0), 0.8, 12, F_PAL], [L(3, 1.0), 0.95, 16, F_THROAT],
    [E(3, 0.0), 1.1, 20, F_PIPE], [L(4, 1.2), 1.2, 14, F_PIPE], [E(4, 0.0), 1.25, 4, F_MOUTH],
    # the science half: every beat gets its own angle, distance and focus (wide front, the top of the skull, the jaw in
    # profile, a pull-back, the far side of the face, ...) so no two beats look alike, and a smaller yawn answers line 10
    [L(5, 0.1), 1.5, 0, F_HEAD], [L(6, 0.2), 1.2, 30, F_TOP], [E(6, 0.0), 1.15, 45, F_TOP],
    [L(7, 0.2), 1.0, -42, F_MOUTH], [E(7, 0.0), 0.95, -45, F_MOUTH],
    [L(8, 0.9), 1.5, -12, F_HEAD], [E(8, 0.0), 1.5, 4, F_HEAD],
    [L(9, 0.6), 1.3, 24, F_CHIN], [E(9, 0.0), 1.4, 36, F_CHIN],
    [L(10, 0.0), 0.98, 45, F_MOUTH], [E(10, 0.0), 1.0, 40, F_MOUTH],
    [L(11, 0.4), 1.5, -30, F_HEAD], [E(11, 0.0), 1.45, -44, F_HEAD],
    [L(12, 0.4), 1.2, -45, F_TOP], [E(12, 0.0), 1.3, -34, F_HEAD],
    [L(13, 0.0), 1.1, -20, F_MOUTH], [E(14, 0.0), 1.3, 18, F_MOUTH],
    ["END+4", 1.4, 10, F_HEAD],
]
YAWN_SHOW = {
    "model": "airway", "parts": B.AIR_PARTS, "orient": [0, 0, 55], "frame": [[-0.07, -0.11, 1.36], [0.07, 0.06, 1.70]],
    "smooth": ["Tongue"], "pin": {"xyz": B.CONDYLES}, "focus": {"xyz": F_MOUTH}, "zoom": 1.15, "chart_t": 1.0,
    "clear_parts": B.AIR_PARTS,  # the whole airway (Dec 21: was only the Mandible, so the windpipe ran behind the captions; the skull may leave the top in close-ups instead)
    "moves": [{"parts": ["Mandible"], "pivot": {"xyz": B.CONDYLES}, "keys": yawn_keys(1.0)},
              {"parts": ["Tongue"], "pivot": {"xyz": B.CONDYLES}, "keys": TONGUE},
              {"parts": ["Soft palate", "Uvula of palate"], "pivot": PALATE_PIVOT, "keys": PALATE}],
    "flares": [{"parts": ["Mandible"], "color": [1.0, 0.8, 0.2], "strength": 1.2,
                "keys": [[0, 0.0], [L(1, 0.3), 0.0], [L(1, 1.0), 0.8], [L(2, 0.0), 0.0],
                         [L(7, 0.3), 0.0], [L(7, 1.0), 1.0], [L(8, 1.8), 0.0],
                         [L(10, 0.1), 0.0], [L(10, 0.9), 0.8], [L(10, 2.6), 0.0],
                         [L(13, 0.2), 0.0], [L(13, 0.9), 1.0], [E(14, 1.6), 0.0]]}],
    "cam": YAWN_CAM,
    "flash_window": [L(1, 0.2), L(3, 0.9)],
    "organ": {
        "tissue": B.AIR_TISSUE, "alpha": B.AIR_ALPHA, "clip": {"Oesophagus": 1.36},
        "also": [{"model": "head", "parts": B.SKULL, "kind": "bone"}],
        "flows": [{"name": "Air in", "kind": "air", "path": B.AIRWAY, "n": 60, "size": 0.0015, "spread": 0.003,
                   "open_end": True, "v": [[0, 0.09]], "show": BREATH_IN},
                  {"name": "Air out", "kind": "air", "path": B.AIRWAY_OUT, "n": 40, "size": 0.0012, "spread": 0.003,
                   "v": [[0, 0.12]], "strength": 3.0, "show": BREATH_OUT}],
        "glow": [{"parts": ["Trachea"], "color": [0.4, 0.8, 1.0],
                  "keys": [[0, 0.0], [L(3, 0.0), 0.0], [L(3, 0.8), 1.0], [E(3, 0.0), 1.0], [L(4, 1.5), 0.0]]}],
        "notes": [
            note("Jaw opens wide", [L(1, 0.7), E(1, 0.5)], JAW_PIN, [560, 1110]),
            note("Soft palate lifts", [L(2, 1.4), E(2, 0.5)], PALATE_PIN, [430, 1130]),
            note("Air pulled in", [L(3, 0.9), E(3, 0.4)], {"xyz": AIR_PIN}, [620, 1120], BLUE_N),
            note("One idea:\nit cools the brain", [L(6, 0.3), E(6, 0.4)], [], [540, 1110]),
            note("Yawns can spread", [L(7, 0.8), E(7, 0.4)], [], [540, 1120], WHITE),
            note("Why it spreads:\nstill debated", [L(8, 0.5), E(8, 0.4)], [], [540, 1110], RED_N),
            note("Popular idea:\nbonding + empathy", [L(9, 0.7), E(9, 0.4)], [], [540, 1110]),
            note("Some studies: family and\nfriends catch more", [L(10, 0.5), E(10, 0.4)], [], [540, 1110], WHITE),
            note("Young kids rarely catch them\n(more common from about age 4)", [L(11, 0.3), E(12, 0.4)], [], [540, 1110], WHITE),
            note("Chimps catch them too;\ndogs, in some studies", [L(13, 0.3), E(14, 0.4)], [], [540, 1110], BLUE_N),
        ]},
}
YAWN = item(
    "fmt-types-150", "why_full", "Why are yawns contagious?", "Yawns",
    "Why are yawns contagious? Watch one from the inside.", "WHY ARE YAWNS CONTAGIOUS?",
    YAWN_LINES, YAWN_SHOW, "Send this to the friend who always yawns when you do.",
    "Send this to the friend who always yawns when you do 🥱",
    "A yawn is a wide opening of the jaw with a long, deep breath in, then a shorter breath out (Cleveland Clinic; "
    "Walusinski 2012, PMC3534187); the tongue retracts downward, the soft palate rises and the pharynx widens. Why we "
    "yawn is debated: brain cooling is one hypothesis. Seeing someone yawn can trigger one; why is not settled "
    "(Massen and Gallup 2017: 'inconsistent and inconclusive'; Gallup 2021, PMC8664845: familiarity effects 'mixed'). "
    "Social bonding and empathy is a popular idea; some studies found more contagion between kin and friends than "
    "strangers (Norscia and Palagi 2011, PMC3233580); chimpanzees catch yawns (PMC2821339) and one study found dogs "
    "catch human yawns (PMC2610100), though later work is mixed.",
    ["https://my.clevelandclinic.org/health/body/yawning",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC3534187/",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC3233580",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC8664845",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC2821339",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC2610100"],
    ["#yawn", "#anatomy", "#brain", "#science", "#psychology"],
    "Everyone (watching a yawn makes people yawn, and they say so in the comments): they send it to the friend who always "
    "catches their yawns. Psych and A&P students get the inside of a yawn plus the contagion ideas, honestly hedged as "
    "unsolved.",
    "Why are yawns contagious? Scientists still don't know for sure, but here's the inside of a yawn and the best-known "
    "ideas 🥱",
    **LOOK, **SAY, **END_1_5, **DRAFT, loop_of="loop-why-yawns-contagious")


# =====================================================================================================================
# fmt-types-151: why does your stomach growl? The loop's stomach and duodenum (abdomen@world, see-through), squeezed by
# rings of muscle travelling from the stomach's body to the pylorus and round the duodenum (peristalsis). The camera
# rides the front of each wave. Beats: the muscle wall squeezing, the wave carrying food, fluid and gas, the rumble,
# the stomach emptying, the sweep between meals (the migrating motor complex: a longer, slower pass).
# Notes 2 and 3 carry no pins: the camera rides the wave, so a fixed pin would leave the frame (Dec 21 stills).
# Centre line measured Dec 20 (see scripts/body_why_bank.py).
# =====================================================================================================================
STOMACH_LINES = [
    "The walls of your stomach and intestines contain muscle.",
    "It squeezes in waves, pushing food, fluid and gas along.",
    "That's called peristalsis.",
    "Moving gas and fluid are thought to make the rumble.",
    "Doctors call the rumble [borborygmi](bˌɔːɹbəɹˈɪɡmaɪ).",
    "It happens hungry or full, but it's usually louder when empty.",
    "Food in the way can dull the sound.",
    "Between meals, a wave sweeps through your gut.",
    "It comes about every hour and a half to two hours.",
    "It's thought to help clear out leftovers.",
    "It's called the migrating motor complex.",
    "The hormone [motilin](moʊtˈɪlɪn) is thought to help start it.",
    "Eating a meal pauses it.",
    "A growl doesn't always mean you're hungry.",
    "It's usually normal. See a doctor if you also have belly pain or vomiting.",
]
RINGS = [(c, "Stomach", 0.050, 0.022, 0.5) for c in B.STOMACH_C[2:]] + \
        [(c, "Duodenum", 0.016, 0.008, 0.45) for c in B.DUODENUM_C[1:-1]]
PTS = B.STOMACH_C[1:] + B.DUODENUM_C
W_HALF = 0.45  # seconds a ring takes to close and to open
# waves: (line, offset of the first ring's peak, seconds the front takes to cross all 15 rings)
WAVES = [(2, 0.5, 2.8), (4, 0.2, 2.6), (6, 0.8, 2.6), (8, 0.8, 5.4)]


def ring_axis(c):
    j = PTS.index(c)
    return [round(PTS[j + 1][k] - PTS[j - 1][k], 4) for k in range(3)]


def ring_peak(n, o0, dur, i):
    return n, o0 + dur * i / (len(RINGS) - 1)


def squeezes():
    out = []
    for i, (c, part, radius, half, sq) in enumerate(RINGS):
        keys = [[0, 0.0]]
        for n, o0, dur in WAVES:
            _, o = ring_peak(n, o0, dur, i)
            keys += [[L(n, o - W_HALF), 0.0], [L(n, o), 1.0], [L(n, o + W_HALF), 0.0]]
        out.append({"part": part, "near": c, "axis": ring_axis(c), "radius": radius, "half": half, "squeeze": sq,
                    "keys": keys})
    return out


def surge_v(rest=0.012, fast=0.10):
    """A flow's speed: slow, and fast while a wave's front passes (the gut path is about 0.3 m, the wave crosses in
    2.8 s)."""
    k = [[0, rest]]
    for n, o0, dur in WAVES:
        k += [[L(n, o0 - 0.3), rest], [L(n, o0 + 0.1), fast], [L(n, o0 + dur), fast], [L(n, o0 + dur + 0.5), rest]]
    return k


GUT = [{"xyz": c} for c in B.STOMACH_C + B.DUODENUM_C]
EMPTY = [[0, 1.0], [L(7, 0.1), 1.0], [L(7, 1.2), 0.0], [L(13, 0.2), 0.0], [L(13, 1.4), 1.0]]  # emptied (line 7), refilled by a meal (line 13)


def front(n, o0, dur, i, zoom, turn, rise=0.0):
    """A cam key at ring i of wave (n, o0, dur): the camera looks at that ring as the front reaches it."""
    c = RINGS[i][0]
    _, o = ring_peak(n, o0, dur, i)
    return [L(n, o), zoom, turn, [c[0], c[1], round(c[2] + rise, 4)]]


C_ALL, C_STOM = [0.02, -0.04, 1.14], [0.058, -0.04, 1.165]
C_NEAR = [0.0, -0.06, 1.12]
STOMACH_CAM = (
    [[-0.45, 1.25, -16, C_ALL], [L(1, 1.3), 0.95, -8, C_STOM], [E(1, 0.0), 0.85, 0, C_STOM]]
    + [front(2, 0.5, 2.8, i, z, t) for i, z, t in ((0, 0.82, 6), (4, 0.74, 12), (7, 0.72, 16), (10, 0.72, 10), (14, 0.76, 2))]
    + [[L(3, 0.9), 0.9, -6, [-0.03, -0.03, 1.09]]]
    + [front(4, 0.2, 2.6, i, z, t) for i, z, t in ((0, 0.85, -10), (5, 0.72, -4), (9, 0.7, 6), (14, 0.74, 14))]
    + [[L(5, 0.6), 1.05, 18, C_ALL], [E(5, 0.0), 1.1, 8, C_ALL], [L(6, 0.3), 0.95, -4, C_STOM]]
    + [front(6, 0.8, 2.6, i, z, t) for i, z, t in ((4, 0.8, 0), (8, 0.76, 6), (13, 0.8, 10))]
    + [[L(7, 1.4), 1.0, 8, C_ALL], [L(8, 0.3), 1.2, 12, C_ALL]]
    + [front(8, 0.8, 5.4, i, z, t) for i, z, t in ((0, 0.9, 10), (4, 0.78, 4), (8, 0.74, -4), (11, 0.78, -10), (14, 0.84, -14))]
    + [[L(11, 0.8), 1.15, -8, C_ALL], [L(12, 1.0), 1.25, 6, C_ALL], [L(13, 0.6), 1.0, 12, C_STOM], [L(14, 0.6), 1.2, 16, C_ALL],
       [L(15, 1.5), 1.3, 14, C_ALL], ["END+4", 1.35, 18, C_ALL]])
STOMACH_SHOW = {
    "model": "abdomen@world", "parts": ["Stomach", "Duodenum"], "orient": [0, 0, 0], "smooth": ["Stomach", "Duodenum"],
    "frame": [[-0.07, -0.09, 1.04], [0.11, 0.02, 1.235]],
    "pin": {"xyz": [0.03, -0.05, 1.14]}, "focus": {"xyz": C_ALL}, "zoom": 1.0, "chart_t": 1.0, "clear_parts": ["Stomach", "Duodenum"],
    "cam": STOMACH_CAM,
    "flash_window": [L(2, 0.3), L(2, 3.3)],
    "organ": {
        "tissue": {"Stomach": "mucosa", "Duodenum": "mucosa"}, "alpha": {"Stomach": 0.64, "Duodenum": 0.7},
        "swell": squeezes(),
        "flows": [{"name": "Gas", "kind": "air", "path": GUT, "n": 9, "size": 0.0034, "spread": 0.004, "seed": 11,
                   "v": surge_v(0.01, 0.10)},
                  {"name": "Contents", "kind": "chyme", "path": [{"xyz": c} for c in B.STOMACH_C], "n": 40,
                   "size": 0.0021, "spread": 0.012, "v": surge_v(0.012, 0.07), "show": EMPTY},
                  {"name": "Contents on", "kind": "chyme", "path": [{"xyz": c} for c in B.DUODENUM_C], "n": 26,
                   "size": 0.0015, "spread": 0.0035, "seed": 7, "v": surge_v(0.012, 0.07), "show": EMPTY},
                  {"name": "Leftovers", "kind": "chyme", "path": GUT, "n": 9, "size": 0.0017, "spread": 0.004, "seed": 3,
                   "v": surge_v(0.004, 0.11),
                   "show": [[0, 0.0], [L(7, 1.0), 0.0], [L(7, 1.8), 1.0], [L(11, 0.5), 1.0], [L(11, 1.3), 0.0]]}],
        "notes": [
            note("Stomach and\nintestines", [L(1, 0.8), E(1, 0.3)], {"xyz": [0.07, -0.035, 1.165]}, [560, 1110]),
            note("Peristalsis:\nwaves of squeezing", [L(2, 0.9), E(3, 0.3)], [], [500, 1120], WHITE),
            note("Gas and fluid\nmoving along", [L(4, 0.4), E(4, 0.4)], [], [580, 1120], BLUE_N),
            note("Borborygmi\n(the rumble)", [L(5, 0.4), E(5, 0.4)], [], [540, 1110]),
            note("Usually louder\nwhen empty", [L(6, 0.8), E(6, 0.4)], [], [540, 1110], WHITE),
            note("Food can dull\nthe sound", [L(7, 0.2), E(7, 0.5)], [], [540, 1110], BLUE_N),
            note("Between meals:\na sweeping wave", [L(8, 0.3), E(8, 0.5)], [], [540, 1110], WHITE),
            note("About every 1.5\nto 2 hours", [L(9, 0.3), E(9, 0.4)], [], [540, 1110], WHITE),
            note("Thought to clear\nout leftovers", [L(10, 0.2), E(10, 0.4)], [], [540, 1110], BLUE_N),
            note("Migrating\nmotor complex", [L(11, 0.3), E(11, 0.4)], [], [540, 1110]),
            note("Hormone motilin:\nthought to help start it", [L(12, 0.2), E(12, 0.4)], [], [540, 1110], WHITE),
            note("Eating pauses\nthe sweep", [L(13, 0.2), E(13, 0.4)], [], [540, 1110], BLUE_N),
            note("Growling doesn't\nalways mean hunger", [L(14, 0.3), E(14, 0.4)], [], [540, 1110], WHITE),
            note("Pain or other symptoms\nwith it? See a doctor", [L(15, 0.8), "END"], [], [540, 1110], WHITE),
        ]},
}
STOMACH = item(
    "fmt-types-151", "why_full", "Why does your stomach growl?", "Stomach growl",
    "Why does your stomach growl? Follow a wave through your gut.", "WHY DOES YOUR STOMACH GROWL?",
    STOMACH_LINES, STOMACH_SHOW, "Send this to the friend whose stomach growls in every quiet class.",
    "Send this to the friend whose stomach growls in every quiet class 🤫",
    "The muscular walls of the stomach and small intestine squeeze in waves (peristalsis) that push food, fluid and gas "
    "along; the rumble (borborygmi) is thought to come from gas and fluid moving through the gut (Harvard Health). It "
    "happens whether you are hungry or full but is typically louder when the stomach and intestines are empty "
    "(Scientific American); food in the stomach lowers the volume (Medical News Today). Between meals the migrating motor "
    "complex sweeps through at about 80 to 120 minutes (PMC3174087), thought to clear undigested material; motilin is "
    "thought to initiate it. See a doctor if growling comes with abdominal pain or persists.",
    ["https://www.harvardhealth.org/digestive-health/stomach-growling-and-other-digestive-noise",
     "https://www.scientificamerican.com/article/why-does-your-stomach-gro/",
     "https://www.niddk.nih.gov/health-information/digestive-diseases/digestive-system-how-it-works",
     "https://openstax.org/books/anatomy-and-physiology-2e/pages/23-1-overview-of-the-digestive-system",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC3174087/"],
    ["#anatomy", "#digestion", "#guthealth", "#anatomyandphysiology", "#science"],
    "Everyone (a stomach growling in a quiet room is universal): they send it to the friend whose stomach always growls "
    "in class, and A&P students keep it for peristalsis and the migrating motor complex.",
    "Why does your stomach growl? Squeezing waves push gas and fluid along, and it's usually louder when you're empty 🤫",
    **LOOK, **SAY, **DRAFT, loop_of="loop-why-stomach-growl")


# =====================================================================================================================
# fmt-types-152: why does brain freeze happen? The loop's head (skull bones, no jaw, tipped back so the roof of the mouth
# shows): a scoop of ice cream rides in and presses on the palate, the palate glows cold, the palatine arteries tighten
# and then widen and throb (one idea: "scientists think"), the signal runs up the maxillary branch of the trigeminal
# nerve (V2) to its ganglion, and the forehead lights up where the pain is felt (referred pain: nothing is sent to the
# forehead, its own branch V1 is drawn but stays dark). Then the scoop leaves and everything calms. The camera follows
# the story from the palate, up the nerve, to the forehead.
# =====================================================================================================================
FREEZE_LINES = [
    "It starts when something cold touches the roof of your mouth.",
    "Scientists aren't sure of the exact cause.",
    "One idea is that the blood vessels there tighten, then quickly widen.",
    "Nearby nerves notice the change.",
    "The signal likely travels along the trigeminal nerve.",
    "It carries feeling from your face and mouth.",
    "Your brain misplaces the pain, so you feel it in your forehead.",
    "That's called referred pain.",
    "Your brain isn't freezing.",
    "The pain usually fades in seconds to a couple of minutes.",
    "It's also called an ice cream headache.",
    "Stop eating and press your tongue to the roof of your mouth.",
    "Some sources also suggest a warm or room-temperature drink.",
    "No fix is proven, but these are common tips.",
]
# line lengths in seconds (measured with `python -m anatomy.types say` at speed 1.05, Dec 21); only used to space the
# throb keys, so a small error just changes the beat of the throb
LEN = {3: 3.7, 4: 1.7, 5: 2.9, 6: 1.9, 7: 3.2, 8: 1.3, 9: 1.3}


def throb(n0, o0, n1, o1, period=0.6, hi=1.0, lo=0.55):
    """Keys for a throb from line n0 (+o0) to line n1 (+o1): up, down, up, ... one beat every `period` seconds, using
    the measured line lengths to walk across lines."""
    keys, n, o, up = [], n0, o0, True
    while (n, o) < (n1, o1):
        keys.append([L(n, o), hi if up else lo])
        up = not up
        o += period / 2
        while o >= LEN.get(n, 5.0) and n < n1:
            o -= LEN.get(n, 5.0)
            n += 1
    return keys


ART = B.PALATE_ART
V2, V1 = B.V2, B.V1
ROOF_PIN = [0.0178, -0.0577, 1.5421]  # the palate beside the ice cream, once the scoop has passed it (Dec 31: it sat on the scoop)
V2_PIN = [-0.0106, -0.0515, 1.5437]  # on V2 where it shows between the artery and the ice cream (Dec 31: V2[4] is behind bone)
THROBS = throb(3, 3.7, 9, 0.8)
# the cold tightens the vessels, then they widen and throb; both come back to rest when the scoop leaves (line 12)
TIGHT = [[0, 0.0], [L(3, 0.3), 0.0], [L(3, 1.7), 1.0], [L(3, 3.0), 1.0], [L(3, 3.6), 0.0]]  # pinched thin as "tighten" is said
WIDEN = [[0, 0.0], [L(3, 3.0), 0.0], [L(3, 3.7), 1.0]] + THROBS[1:] + [[L(10, 0.5), 0.7], [L(12, 0.8), 0.0]]
PAIN = [[0, 0.0], [L(7, 1.0), 0.0], [L(7, 1.8), 1.0]] + throb(7, 2.2, 9, 0.8, 0.7, 1.0, 0.65) + [[L(10, 0.4), 0.5], [E(10, 0.0), 0.0]]
SIGNAL_ON = [[0, 0.0], [L(4, 0.3), 0.0], [L(4, 0.9), 1.0], [E(6, 0.0), 1.0], [E(6, 0.6), 0.0]]
F_HEAD2, F_PALATE, F_ART = [0.0, -0.05, 1.585], [0.0, -0.058, 1.545], [0.0, -0.057, 1.545]
FREEZE_CAM = [
    [-0.45, 0.95, -18, F_HEAD2], [L(1, 1.0), 0.72, -8, [0.0, -0.06, 1.55]], [E(1, 0.0), 0.62, 0, F_PALATE],
    [L(2, 0.6), 0.78, 8, [-0.005, -0.05, 1.56]], [E(2, 0.0), 0.7, 10, [-0.003, -0.054, 1.55]],
    [L(3, 0.4), 0.56, 12, F_ART], [L(3, 3.3), 0.5, 14, F_ART], [E(3, 0.0), 0.6, 8, [-0.008, -0.05, 1.55]],
    [L(4, 0.2), 0.6, 4, V2[1]], [L(5, 0.6), 0.6, 0, V2[3]], [L(5, 2.0), 0.6, -6, V2[5]], [L(6, 0.6), 0.62, -8, V2[7]],
    [E(6, 0.0), 0.66, -10, V2[8]],
    [L(7, 0.5), 0.82, -14, [-0.02, -0.06, 1.60]], [L(7, 2.2), 0.9, -10, [-0.021, -0.087, 1.635]],
    [E(8, 0.0), 1.0, -4, [-0.01, -0.05, 1.6]],
    [L(9, 0.5), 1.1, 6, [0.0, -0.04, 1.6]], [E(10, 0.0), 1.1, 10, [0.0, -0.04, 1.6]],
    [L(12, 0.8), 0.9, 14, [0.0, -0.055, 1.56]], [L(14, 0.5), 1.0, 18, [0.0, -0.05, 1.58]], ["END+4", 1.05, 22, [0.0, -0.05, 1.58]],
]
FREEZE_SHOW = {
    "model": "head", "parts": B.FREEZE_PARTS, "orient": [-40, 0, 25], "frame": [[-0.075, -0.105, 1.50], [0.075, 0.105, 1.71]],
    "pin": {"xyz": [0.0, -0.06, 1.545]}, "focus": {"xyz": [0.0, -0.05, 1.575]}, "zoom": 0.7, "chart_t": 1.0,
    "clear_parts": B.FREEZE_PARTS,
    "flares": [{"parts": ["Palatine bone.r", "Palatine bone.l", "Maxilla.r", "Maxilla.l"], "color": [0.3, 0.7, 1.0],
                "strength": 1.6, "keys": [[0, 0.0], [L(1, 0.9), 0.0], [L(1, 2.0), 1.0], [L(3, 0.0), 0.7], [L(7, 0.0), 0.5],
                                          [L(12, 0.4), 0.5], [L(12, 1.6), 0.0]]},
               {"parts": ["Frontal bone"], "color": [1.0, 0.04, 0.02], "strength": 3.0,
                "keys": [[t, v * 1.0] for t, v in PAIN]}],
    "cam": FREEZE_CAM,
    "flash_window": [L(7, 1.0), L(8, 2.8)],
    "organ": {
        "vessels": [{"name": f"Palatine artery {'lr'[s < 0]}", "pts": ART[s], "r": [0.0016, 0.0012], "kind": "artery"}
                    for s in (1, -1)] +
                   [{"name": "Trigeminal V2", "pts": V2, "r": [0.0012, 0.0014], "kind": "nerve"},
                    {"name": "Trigeminal V1", "pts": V1, "r": [0.0013, 0.0009], "kind": "nerve"}],
        "swell": [{"part": f"Palatine artery {x}", "by": -0.0012, "keys": TIGHT} for x in "lr"] +
                 [{"part": f"Palatine artery {x}", "by": 0.0012, "keys": WIDEN} for x in "lr"],
        "glow": [{"parts": ["Palatine artery l", "Palatine artery r"], "color": [1.0, 0.12, 0.08],
                  "keys": [[0, 0.0], [L(3, 3.1), 0.0]] + [[t, v] for t, v in WIDEN[2:]]},
                 {"parts": ["Trigeminal V2"], "color": [1.0, 0.8, 0.2],
                  "keys": [[t, 1.4 * v] for t, v in SIGNAL_ON]}],
        "flows": [{"name": "Signal", "kind": "epi", "path": [{"xyz": p} for p in V2], "n": 7, "size": 0.0016,
                   "v": [[0, 0.025]], "show": SIGNAL_ON}],
        "lumps": [{"name": "Ice cream", "kind": "ice", "size": [0.013, 0.013, 0.0092], "path": B.ICE_PATH, "frac": True,
                   "at": [[-1, 0.0], [L(1, 0.5), 0.0], [L(1, 2.0), 1.0], [L(12, 0.4), 1.0], [L(12, 1.5), 0.0]],
                   "grow": [[-1, 0.0], [L(1, 0.3), 1.0], [L(12, 1.5), 1.0], [L(12, 1.9), 0.0]],
                   "spin": 0.5, "glow": [0.55, 0.85, 1.0],
                   "glow_keys": [[0, 1.0], [L(1, 2.0), 0.35], [L(12, 0.4), 0.35], [L(12, 1.5), 0.0]]}],
        "notes": [
            note("Cold on the roof\nof your mouth", [L(1, 1.75), E(1, 0.4)], {"xyz": ROOF_PIN}, [540, 1120], BLUE_N),
            note("Exact cause\nisn't certain", [L(2, 0.2), E(2, 0.4)], [], [540, 1110], WHITE),
            note("Blood vessels tighten,\nthen widen (one idea)", [L(3, 0.9), E(3, 0.4)], {"xyz": ART[-1][1]}, [480, 1130], RED_N),
            note("Trigeminal nerve\n(feeling from face + mouth)", [L(5, 0.3), E(6, 0.4)], {"xyz": V2_PIN}, [560, 1130]),
            note("Pain felt in the forehead:\nreferred pain", [L(7, 1.0), E(8, 0.4)], {"xyz": V1[-1]}, [540, 1130], RED_N),
            note("Fades on its own", [L(10, 0.2), E(10, 0.4)], [], [540, 1110], WHITE),
            note("Tongue to roof of mouth,\nor a warm drink:\ncommon tips, not proven", [L(12, 0.6), "END"], [], [540, 1110], BLUE_N),
        ]},
}
FREEZE = item(
    "fmt-types-152", "why_full", "Why does brain freeze happen?", "Brain freeze",
    "Why does ice cream make your forehead hurt? Follow the pain.", "WHY DOES BRAIN FREEZE HAPPEN?",
    FREEZE_LINES, FREEZE_SHOW, "Send this to the friend who eats ice cream way too fast.",
    "Send this to the friend who eats ice cream way too fast 🍦",
    "Brain freeze (cold-stimulus headache; also called ice cream headache or sphenopalatine ganglioneuralgia) is a "
    "brief pain triggered by something cold touching the roof of the mouth. The cause is debated: one idea is "
    "that small vessels in the palate tighten and then rapidly widen (Harvard Health), with signals carried by the "
    "trigeminal nerve (its maxillary branch serves the palate) and felt in the forehead or temples as referred pain. It "
    "typically lasts a few seconds to about two minutes (Harvard: under five). Cleveland Clinic suggests stopping the cold item, pressing the tongue or a "
    "thumb to the roof of the mouth, or a warm or room-temperature drink; no remedy is proven.",
    ["https://my.clevelandclinic.org/health/diseases/21478-brain-freeze",
     "https://www.harvardhealth.org/pain/what-happens-during-a-brain-freeze-and-is-it-harmful",
     "https://my.clevelandclinic.org/health/body/21581-trigeminal-nerve",
     "https://www.houstonmethodist.org/blog/articles/2020/jun/what-causes-brain-freeze/",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC10144624/"],
    ["#anatomy", "#brainfreeze", "#icecream", "#science", "#nervoussystem"],
    "Everyone who has had brain freeze: they send it to the friend who eats ice cream too fast, and save the tongue "
    "trick. A&P students get referred pain and the trigeminal nerve in one example.",
    "Why does brain freeze happen? Scientists aren't sure, but one idea starts with cold on the roof of your mouth, "
    "and your brain misplaces the pain 🍦",
    **LOOK, **{**SAY, "line_gap": 0.35}, **END_1_5, **DRAFT, loop_of="loop-why-brain-freeze")

ITEMS = [YAWN[1], STOMACH[1], FREEZE[1]]

if __name__ == "__main__":
    path = BANK / "why_full.json"
    path.write_text(compact(json.dumps(ITEMS, indent=1, ensure_ascii=False)) + "\n")
    for q in ITEMS:
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
