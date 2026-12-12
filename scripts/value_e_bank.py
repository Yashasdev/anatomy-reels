"""Writes "Never Mix Them Up Again" #36 (fmt-types-91) into banks/types/cranial_nerves.json: the 12 cranial nerves in
order, part 1 (the names and where each group leaves the brain). A Dec 11 value video (a whole exam list, shown
changing on the 3D body, the closing chart as the study sheet).

    python scripts/value_e_bank.py

Model "brain": the atlas has no nerve meshes, so no nerve is drawn. Each beat lights the part of the brain a group of
nerves is taught with (the underside of the frontal lobes and the optic chiasm; then the midbrain, pons and medulla),
each level in its own colour that the rule-of-four beat and the mnemonic beat repeat, and a note per nerve pins the
level. Brain tissue ignores "lit", so the lit parts get the organ "glow" block (study_c_bank.glow(), Dec 7 note).
The first beat looks at the underside of the whole brain; the stem beats look at the cut (medial) face of the left half,
where midbrain, pons and medulla sit one under the other.

The "rule of four" is a teaching simplification (six, seven and eight emerge at the pons-medulla junction; the
accessory nerve's spinal root comes from the upper spinal cord): the lines say "go with", never "leave exactly at".
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from study_b_bank import PH, study as _study  # noqa: E402
from study_c_bank import BRAIN, BRAIN_FRAME, LEFT_HALF  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from anatomy.types import BOLD  # noqa: E402
from writer_bank import BANK, pt, ty  # noqa: E402

PH.update({36: "θˈɜːɾi sˈɪks", 37: "θˈɜːɾi sˈɛvən"})

FRONT = ["Straight gyrus (Gyrus rectus).l", "Straight gyrus (Gyrus rectus).r", "Optic chiasm.l", "Optic chiasm.r"]
MID, PONS, MED = ["Midbrain.l", "Midbrain.r"], ["Pons.l", "Pons.r"], ["Medulla oblongata.l", "Medulla oblongata.r"]
COLORS = {"front": [0.1, 0.8, 1.0], "mid": [1.0, 0.85, 0.1], "pons": [1.0, 0.35, 0.05], "med": [1.0, 0.15, 0.6]}
GLOW = 3.0  # brain tissue is pale: the washes of Dec 7 (1.4) read too faint on the brainstem
NOTE = {"front": [110, 215, 255], "mid": [255, 200, 70], "pons": [255, 130, 70], "med": [255, 120, 175]}
GROUPS = {"front": FRONT, "mid": MID, "pons": PONS, "med": MED}


def study(*args, **kw):
    file, q = _study(*args, **kw)
    return file, {**q, "goal": "study", "value": True}


def later(t, d):
    """A time spec d seconds later ("L1+0.9" becomes "L1+1.4")."""
    if not isinstance(t, str):
        return t + d
    base, _, off = t.partition("+")
    return f"{base}+{float(off or 0) + d:g}"


def glow(levels, t0=None):
    """One emission wash per level, in the level's own colour; t0[level] is when it comes on (seconds or "L2+0.5")."""
    t0 = t0 or {}
    return [{"parts": GROUPS[k], "color": COLORS[k], "keys": [[t0.get(k, 0), 0.0], [later(t0.get(k, 0), 0.5), GLOW]]}
            for k in levels]


def show(levels, pin, at, orient, zoom, focus, parts=None, notes=(), t0=None, chart_t=1.5):
    shown = parts or BRAIN
    return {"model": "brain", "parts": shown, "orient": list(orient), "frame": BRAIN_FRAME,
            "organ": {"tissue": {p: "brain" for p in shown}, "glow": glow(levels, t0), "notes": list(notes)},
            "pin": pt(pin, list(at)), "focus": pt(*focus), "zoom": zoom, "chart_t": chart_t}


_D = ImageDraw.Draw(Image.new("RGB", (10, 10)))


def nerve(num, name, level, when, part, at=(0.5, 0.5, 0.5)):
    """A nerve's number (in the level's colour) over its name, bottom right, right-aligned to x 892 (the safe area's
    edge, with a little slack: CI's font is wider than the Mac's); the leader runs to the level."""
    w = max(_D.textlength(num, font=BOLD(40)), _D.textlength(name, font=BOLD(34))) + 44
    return {"text": f"{num}\n{name}", "when": when, "pins": [pt(part, list(at))], "place": [round(892 - w / 2), 1000],
            "color": NOTE[level]}


def banner(top, bottom, level, when, part, at=(0.5, 0.5, 0.5), y=330):
    """A two-row note across the top (the rule of four and the mnemonic): `top` in the level's colour."""
    return {"text": f"{top}\n{bottom}", "when": when, "pins": [pt(part, list(at))], "place": [480, y],
            "color": NOTE[level]}


# the left half's cut face, front on the left or right as the stills show (set below)
SIDE = (0, 0, 90)
UNDER = (-90, 0, 0)

RULE_T = {"front": "L1+0.9", "mid": "L1+2.1", "pons": "L2", "med": "L2+1.2"}
MNEM_T = {"front": "L1+0.9", "mid": "L1+1.6", "pons": "L1+2.4", "med": "L1+3.5"}
CHIASM, GYRUS = "Optic chiasm.l", "Straight gyrus (Gyrus rectus).l"
MIDL, PONSL, MEDL = "Midbrain.l", "Pons.l", "Medulla oblongata.l"


def sequence(rows, t0, parts):
    """Notes that follow each other: each level's note shows from its own time until the next level's starts."""
    order = ["front", "mid", "pons", "med"]
    return [banner(*rows[k], k, [t0[k], t0[order[i + 1]] if i < 3 else "END"], parts[k])
            for i, k in enumerate(order)]


PIN = {"front": GYRUS, "mid": MIDL, "pons": PONSL, "med": MEDL}
S_FRONT = show(["front"], CHIASM, (0.5, 0.5, 0.5), UNDER, 0.6, (CHIASM, (0.5, 0.5, 0.5)),
               notes=[nerve("I", "OLFACTORY", "front", ["L1", "E1"], GYRUS),
                      nerve("II", "OPTIC", "front", ["L2", "E2"], CHIASM)])
S_MID = show(["mid"], MIDL, (0.5, 0.5, 0.5), SIDE, 0.5, (MIDL, (0.5, 0.5, 0.5)), parts=LEFT_HALF,
             notes=[nerve("III", "OCULOMOTOR", "mid", ["L1", "E1"], MIDL),
                    nerve("IV", "TROCHLEAR", "mid", ["L1+1.7", "END"], MIDL)])
S_PONS = show(["pons"], PONSL, (0.5, 0.5, 0.5), SIDE, 0.5, (PONSL, (0.5, 0.5, 0.5)), parts=LEFT_HALF,
              notes=[nerve("V", "TRIGEMINAL", "pons", ["L1", "E1"], PONSL),
                     nerve("VI", "ABDUCENS", "pons", ["L2", "E2"], PONSL),
                     nerve("VII", "FACIAL", "pons", ["L3", "E3"], PONSL),
                     nerve("VIII", "VESTIBULOCOCHLEAR", "pons", ["L4", "END"], PONSL)])
S_MED = show(["med"], MEDL, (0.5, 0.5, 0.5), SIDE, 0.5, (MEDL, (0.5, 0.5, 0.5)), parts=LEFT_HALF,
             notes=[nerve("IX", "GLOSSOPHARYNGEAL", "med", ["L1", "E1"], MEDL),
                    nerve("X", "VAGUS", "med", ["L2", "E2"], MEDL),
                    nerve("XI", "ACCESSORY", "med", ["L3", "E3"], MEDL),
                    nerve("XII", "HYPOGLOSSAL", "med", ["L4", "END"], MEDL)])
S_RULE = show(["front", "mid", "pons", "med"], PONSL, (0.5, 0.5, 0.5), SIDE, 0.8, (PONSL, (0.5, 0.5, 0.5)),
              parts=LEFT_HALF, t0=RULE_T,
              notes=sequence({"front": ("2 ABOVE THE STEM", "I, II"), "mid": ("2 AT THE MIDBRAIN", "III, IV"),
                              "pons": ("4 AT THE PONS", "V, VI, VII, VIII"),
                              "med": ("4 AT THE MEDULLA", "IX, X, XI, XII")}, RULE_T, PIN))
S_MNEM = show(["front", "mid", "pons", "med"], PONSL, (0.5, 0.5, 0.5), SIDE, 0.8, (PONSL, (0.5, 0.5, 0.5)),
              parts=LEFT_HALF, t0=MNEM_T,
              notes=sequence({"front": ("OH, OH", "I, II"), "mid": ("OH, TO", "III, IV"),
                              "pons": ("TOUCH AND FEEL VERY", "V, VI, VII, VIII"),
                              "med": ("GOOD VELVET SUCH HEAVEN", "IX, X, XI, XII")}, MNEM_T, PIN))

OLF, OCM = "[olfactory](ɑːlfˈæktɚɹi)", "[oculomotor](ˌɑːkjuːloʊmˈoʊɾɚ)"
TRO, TRI = "[trochlear](tɹˈɑːklɪɚ)", "[trigeminal](tɹaɪdʒˈɛmɪnəl)"
ABD, VES = "[abducens](æbdˈuːsənz)", "[vestibulocochlear](vɛstˌɪbjuːloʊkˈɑːklɪɚ)"
GLO, HYP = "[glossopharyngeal](ɡlˌɑːsoʊfɚɹˈɪndʒiəl)", "[hypoglossal](haɪpoʊɡlˈɑːsəl)"
PON, MEDN, MNE = "[pons](pˈɑːnz)", "[medulla](mɪdˈʌlə)", "[Mnemonic](nɪmˈɑːnɪk)"
VAG = "[vagus](vˈeɪɡəs)"
TITLE = "12 CRANIAL NERVES"

ITEMS = [
    study(
        "fmt-types-91", "cranial_nerves", 36, "Cranial", "Nerves",
        "The twelve cranial nerves, in order. You'll never mix them up again.",
        "The 12 cranial nerves, in order: 6 steps you'll never mix up again",
        "12 nerves, 4 levels, 1 mnemonic, in 6 parts.", [
            ty("one", "ONE AND TWO", ["I · II", "I Olfactory", "II Optic"], "none",
               [f"One, {OLF}: smell.", "Two, optic: sight.",
                "These two come off the front of the brain, above the brainstem."], S_FRONT),
            ty("three", "THREE AND FOUR", ["III · IV", "III Oculomotor", "IV Trochlear"], "none",
               [f"Three, {OCM}, and four, {TRO}.", "Both move your eyes, and both leave the midbrain."], S_MID),
            ty("five", "FIVE TO EIGHT", ["V · VIII", "V Trigeminal", "VI Abducens", "VII Facial", "VIII Vestibulocochlear"],
               "none",
               [f"Five, {TRI}: feeling in your face, and chewing.", f"Six, {ABD}: turns your eye outward.",
                "Seven, facial: mainly your expressions.", f"Eight, {VES}: hearing and balance.",
                f"These four go with the {PON}."], S_PONS),
            ty("nine", "NINE TO TWELVE", ["IX · XII", "IX Glossopharyngeal", "X Vagus", "XI Accessory", "XII Hypoglossal"],
               "none",
               [f"Nine, {GLO}: swallowing, and taste at the back of the tongue.", f"Ten, {VAG}, the wanderer: down to your heart and gut.",
                "Eleven, accessory: shrug your shoulders.", f"Twelve, {HYP}: moves your tongue.",
                f"These four go with the {MEDN}."], S_MED),
            ty("rule", "RULE OF FOUR", ["Rule of four", "2 above the stem", "2 midbrain", "4 pons", "4 medulla"], "none",
               ["Rule of four: two above the brainstem, two at the midbrain,", f"four at the {PON}, four at the {MEDN}."],
               S_RULE),
            ty("mnemonic", "MNEMONIC", ["Mnemonic", "Oh Oh Oh To Touch", "And Feel Very Good", "Velvet Such Heaven"],
               "none",
               [f"{MNE}. Oh, Oh, Oh, To Touch And Feel Very Good Velvet. Such Heaven."], S_MNEM),
        ], ["one", "three", "five", "nine"], "Which nerve did you forget?",
        "There are twelve pairs of cranial nerves, numbered with Roman numerals I to XII in the order they attach to the "
        "brain from front to back. I olfactory (smell); II optic (vision); III oculomotor and IV trochlear (both move "
        "the eyes); V trigeminal (sensation of the face, and the muscles of chewing); VI abducens (turns the eye "
        "outward); VII facial (mainly the muscles of facial expression); VIII vestibulocochlear (hearing and balance); IX "
        "glossopharyngeal (swallowing, and taste from the back third of the tongue, among other jobs); X vagus (the 'wanderer': parasympathetic fibers "
        "to the heart and the gut); XI accessory (shrugging the shoulders: trapezius and sternocleidomastoid); XII "
        "hypoglossal (moves the tongue). A teaching grouping, the 'rule of four', pairs them with levels of the brain: "
        "I and II attach above the brainstem (the olfactory bulb under the frontal lobe, the optic nerve at the optic "
        "chiasm); III and IV at the midbrain; V to VIII are taught with the pons; IX to XII with the medulla. It is a "
        "simplification: VI, VII and VIII emerge near where the pons meets the medulla, and the accessory nerve's "
        "spinal root comes from the upper spinal cord. Mnemonic for the names in order: 'Oh, Oh, Oh, To Touch And "
        "Feel Very Good Velvet. Such Heaven.' (olfactory, optic, oculomotor, trochlear, trigeminal, abducens, facial, "
        "vestibulocochlear, glossopharyngeal, vagus, spinal accessory, hypoglossal). In the video the 3D brain has no "
        "nerves (the model has none): each colour lights the part of the brain the group is taught with.",
        ["https://openstax.org/books/anatomy-and-physiology-2e/pages/13-1-the-embryologic-perspective",
         "https://openstax.org/books/anatomy-and-physiology-2e/pages/13-6-testing-the-cranial-nerves",
         "https://www.ncbi.nlm.nih.gov/books/NBK538243/",
         "https://teachmeanatomy.info/neuroanatomy/cranial-nerves/"],
        "lofi-3",
        "A&P, nursing, pre-med, PT and dental students: every one of them has to recite the twelve cranial nerves in "
        "order. They send it to their study group before the nervous-system exam (help: the names, the four levels "
        "they go with and the mnemonic on one chart), and the closing chart is a study sheet worth saving.",
        send="Send this to your study group before the nervous system exam 📚",
        hook_title=TITLE, grid_title=TITLE, question="The 12 cranial nerves, in order. Which one did you forget?",
        outro=["Which nerve did *you* forget?",
               f"Save this for your exam, and follow for [#37](nˈʌmbɚ {PH[37]}): sensory or motor.",
               "Send this to your study group before the nervous system exam."],
        # this chart's rows list up to four names each, so it ends higher: with the default bottom (1390) the
        # closing caption was drawn over the last two lines of the bottom row (seen in the Dec 11 render)
        chart_bottom=1320),
]

# --- fmt-types-92: part 2, sensory, motor or both (#37) ---------------------------------------------------------------
# Same brain framing as part 1's rule-of-four beats (the cut face of the left half, every level in view), same glow and
# same level pins. Colour now means the GROUP: blue sensory, yellow motor, pink both (the three colours part 1 used for
# its front, midbrain and medulla levels). A level glows when its nerve is named; a level that holds nerves of two
# groups (the pons) glows only in the group of the beat, so no part ever has two colours at once.
PH.update({38: "θˈɜːɾi ˈeɪt"})
G2 = GLOW  # part 1's strength (3.0); 1.8 with these colours read too faint
GCOL = {"front": [0.0, 0.45, 1.0], "mid": [1.0, 0.72, 0.0], "med": [1.0, 0.0, 0.45]}  # deeper than part 1: the washes read pale
GRP = {"S": "front", "M": "mid", "B": "med"}  # group letter -> the colour key above
WORD = ["SOME", "SAY", "MARRY", "MONEY", "BUT", "MY", "BROTHER", "SAYS", "BIG", "BRAINS", "MATTER", "MOST"]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
NAME = ["OLFACTORY", "OPTIC", "OCULOMOTOR", "TROCHLEAR", "TRIGEMINAL", "ABDUCENS", "FACIAL", "VESTIBULOCOCHLEAR",
        "GLOSSOPHARYNGEAL", "VAGUS", "ACCESSORY", "HYPOGLOSSAL"]
LETTER = "SSMMBMBSBBMM"
PIN12 = [GYRUS, CHIASM, MIDL, MIDL, PONSL, PONSL, PONSL, PONSL, MEDL, MEDL, MEDL, MEDL]
LEVEL12 = ["front", "front", "mid", "mid", "pons", "pons", "pons", "pons", "med", "med", "med", "med"]
VIEW = dict(orient=SIDE, zoom=0.8, focus=(PONSL, (0.5, 0.5, 0.5)), parts=LEFT_HALF)


def gshow(group, glows, notes, chart_t="END-0.3"):
    """A beat on the cut face: `glows` are (level, when) pairs in the group's colour."""
    c = GRP[group]
    sh = show([], PONSL, (0.5, 0.5, 0.5), chart_t=chart_t, notes=notes, **VIEW)
    sh["organ"]["glow"] = [{"parts": GROUPS[lv], "color": GCOL[c], "keys": [[w, 0.0], [later(w, 0.5), G2]]}
                           for lv, w in glows]
    return sh


def gnote(i, group, when, y=1000):
    return nerve(ROMAN[i], NAME[i], GRP[group], when, PIN12[i]) | {"place": [nerve(ROMAN[i], NAME[i], GRP[group], when,
                                                                                 PIN12[i])["place"][0], y]}


def gbanner(top, bottom, group, when):
    return banner(top, bottom, GRP[group], when, PONSL, y=330) | {"when": when}


def one_line(text, when, color, part, y, wide=None):
    w = (wide or _D.textlength(text, font=BOLD(40))) + 44
    return {"text": text, "when": when, "pins": [pt(part, [0.5, 0.5, 0.5])], "place": [round(892 - w / 2), y],
            "color": color}


# the mnemonic: twelve rows down the right, white while the words are said, then in the group's colour
WHITE = [255, 255, 255]
LINE_OF = [1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3]
REC = {"S": "L4+0.5", "M": "L5+0.5", "B": "L6+0.5"}
mnem_notes = []
for i in range(12):
    k = i % 4
    start = f"L{LINE_OF[i]}+{(0.95 if LINE_OF[i] == 1 else 0.05) + 0.27 * k:g}"
    wc = _D.textlength(f"{ROMAN[i]}  {WORD[i]}  {LETTER[i]}", font=BOLD(40))
    y = 340 + 62 * i
    base = f"{ROMAN[i]}  {WORD[i]}"
    mnem_notes.append(one_line(base, [start, REC[LETTER[i]]], WHITE, PIN12[i], y, wc))
    mnem_notes.append(one_line(f"{base}  {LETTER[i]}", [REC[LETTER[i]], "END"], NOTE[GRP[LETTER[i]]], PIN12[i], y, wc))
S_SMNEM = show([], PONSL, (0.5, 0.5, 0.5), chart_t=0.0, notes=mnem_notes, **VIEW)
S_SENS = gshow("S", [("front", "L2"), ("pons", "L2+1.7")],
               [gbanner("SENSORY ONLY", "I · II · VIII", "S", ["L1", "END"]),
                gnote(0, "S", ["L2", "L2+0.9"]), gnote(1, "S", ["L2+0.9", "L2+1.7"]), gnote(7, "S", ["L2+1.7", "END"])])
S_MOTOR = gshow("M", [("mid", "L1+1"), ("pons", "L1+2.05"), ("med", "L2")],
                [gbanner("MOTOR ONLY", "III · IV · VI · XI · XII", "M", ["L1", "END"]),
                 gnote(2, "M", ["L1+1", "L1+1.55"]), gnote(3, "M", ["L1+1.55", "L1+2.05"]),
                 gnote(5, "M", ["L1+2.05", "L2"]), gnote(10, "M", ["L2", "L2+1.6"]), gnote(11, "M", ["L2+1.6", "END"])])
S_BOTH = gshow("B", [("pons", "L2"), ("med", "L4")],
               [gbanner("BOTH", "V · VII · IX · X", "B", ["L1", "END"]),
                gnote(4, "B", ["L2", "L3"]), gnote(6, "B", ["L3", "L4"]), gnote(8, "B", ["L4", "L5"]),
                gnote(9, "B", ["L5", "END"])])
S_TRAP = show([], PONSL, (0.5, 0.5, 0.5), chart_t="END-0.3", **VIEW,
              notes=[gbanner("MOVE THE EYE", "III · IV · VI", "M", ["L1", "L2"]),
                     gbanner("THE ONE THAT SEES", "II  OPTIC", "S", ["L2", "END"])])
S_TRAP["organ"]["glow"] = (
    [{"parts": GROUPS[lv], "color": GCOL["mid"], "keys": [[w, 0.0], [later(w, 0.5), G2]]}
     for lv, w in (("mid", "L1+1.1"), ("pons", "L1+2.0"))] +
    [{"parts": GROUPS["front"], "color": GCOL["front"], "keys": [["L2", 0.0], ["L2+0.5", G2]]}])
S_TRAP["organ"]["notes"][1]["pins"] = [pt(CHIASM, [0.5, 0.5, 0.5])]

EYE = ["Sclera.r", "Lateral rectus muscle.r", "Superior oblique muscle.r", "Superior rectus muscle.r",
       "Inferior rectus muscle.r", "Medial rectus muscle.r", "Inferior oblique muscle.r"]
REST = ["Superior rectus muscle.r", "Inferior rectus muscle.r", "Medial rectus muscle.r", "Inferior oblique muscle.r"]
EYE_FRAME = [[-0.046, -0.08, 1.575], [-0.016, -0.05, 1.607]]
EYE_ORIENT = (-35, 0, 25)


def eye_glow(parts, when):
    return {"parts": parts, "color": GCOL["mid"], "keys": [[when, 0.0], [later(when, 0.5), G2]]}


def eye_note(num, text, when, part, y):
    w = max(_D.textlength(num, font=BOLD(40)), _D.textlength(text, font=BOLD(34))) + 44
    return {"text": f"{num}\n{text}", "when": when, "pins": [pt(part, [0.5, 0.5, 0.5])],
            "place": [round(892 - w / 2), y], "color": NOTE["mid"]}


S_EYE = {"model": "eye", "parts": EYE, "orient": list(EYE_ORIENT), "frame": EYE_FRAME,
         "organ": {"tissue": {**{p: "myocardium" for p in EYE[1:]}, "Sclera.r": "bone"},
                   "glow": [eye_glow(["Lateral rectus muscle.r"], "L1+1.0"), eye_glow(["Superior oblique muscle.r"], "L1+1.9"),
                            eye_glow(REST, "L1+2.7")],
                   "notes": [eye_note("VI", "LATERAL RECTUS", ["L1+1.0", "END"], "Lateral rectus muscle.r", 700),
                             eye_note("IV", "SUPERIOR OBLIQUE", ["L1+1.9", "END"], "Superior oblique muscle.r", 830),
                             eye_note("III", "THE OTHER FOUR", ["L1+2.7", "END"], "Medial rectus muscle.r", 960)]},
         "pin": pt("Lateral rectus muscle.r", [0.5, 0.5, 0.5]), "focus": pt("Lateral rectus muscle.r", [0.5, 0.5, 0.5]),
         "zoom": 1.25, "chart_t": "END-0.3"}

LR, SO = "[L R](ˈɛl ˈɑːɹ)", "[S O](ˈɛs ˈoʊ)"
ITEMS2 = [
    study(
        "fmt-types-92", "cranial_nerves_2", 37, "Cranial", "Nerves",
        "Cranial nerves: sensory, motor, or both? You'll never mix them up again.",
        "Cranial nerves: sensory, motor or both? 6 steps you'll never mix up again",
        "12 nerves, 3 groups, 1 mnemonic, in 6 parts.", [
            ty("mnemonic", "MNEMONIC", ["Mnemonic", "SSMM BMBS BBMM"], "none",
               [f"{MNE}. Some Say Marry Money,", "But My Brother Says,", "Big Brains Matter Most.", "S is sensory: blue.",
                "M is motor: yellow.", "B is both: pink.", "One letter per nerve, in order."], S_SMNEM),
            ty("sensory", "SENSORY ONLY", ["Sensory only", "I · II · VIII"], "none",
               ["Sensory only: one, two and eight.", "Smell, sight, and hearing with balance."], S_SENS),
            ty("motor", "MOTOR ONLY", ["Motor only", "III · IV · VI · XI · XII"], "none",
               ["Motor only: three, four and six move your eyes.", "Eleven shrugs your shoulders. Twelve moves your tongue."],
               S_MOTOR),
            ty("both", "BOTH", ["Both", "V · VII · IX · X"], "none",
               ["Both: five, seven, nine and ten.", "Five feels your face and chews.",
                "Seven: expressions, and taste at the front of the tongue.", "Nine: swallowing, and taste at the back.",
                f"Ten, the {VAG}: your voice, your heart and your gut."], S_BOTH),
            ty("trap", "EXAM TRAP", ["Exam trap", "II sees; III IV VI move"], "none",
               ["Exam trap: three, four and six move the eye.", "Two is the one that sees."], S_TRAP),
            ty("eye", "EYE TRICK", ["Eye trick", "LR6 · SO4 · rest 3"], "none",
               [f"Eye trick: {LR} six, {SO} four, all the rest three.",
                "Lateral rectus by nerve six,", "superior oblique by four,", "every other eye muscle by three."], S_EYE),
        ], ["sensory", "motor", "both", "eye"], "Which nerve do you mix up?",
        "Each cranial nerve is classified as sensory, motor or both (mixed). Sensory only: I olfactory (smell), II optic (vision) and VIII vestibulocochlear (hearing and balance). Motor only (the standard classroom classification; for example, the hypoglossal nerve also carries some proprioceptive fibers): III oculomotor, IV trochlear and VI abducens (eye movement), XI accessory (shrugging the shoulders) and XII hypoglossal (the tongue). Both: V trigeminal (face sensation and chewing), VII facial (expression, and taste from the front two thirds of the tongue), IX glossopharyngeal (swallowing, and taste from the back third) and X vagus (voice, heart and gut). Mnemonic: Some Say Marry Money, But My Brother Says Big Brains Matter Most (S sensory, M motor, B both, one letter per nerve in order). Exam trap: III, IV and VI move the eye, II is the one that sees. Eye-muscle trick, LR6 SO4 and the rest 3: the lateral rectus is supplied by VI, the superior oblique by IV and the other four extraocular muscles (superior, inferior and medial rectus, inferior oblique) by III. In the video the 3D brain has no nerves (the model has none): each colour lights the level of the brain the nerve is taught with.",
        ["https://openstax.org/books/anatomy-and-physiology-2e/pages/13-1-the-embryologic-perspective",
         "https://www.ncbi.nlm.nih.gov/books/NBK538243/",
         "https://teachmeanatomy.info/neuroanatomy/cranial-nerves/"],
        "lofi-3",
        "A&P, nursing, pre-med, PT and dental students: after memorising the twelve cranial nerves, the next exam "
        "question is which are sensory, motor or both. They send it to their study group before the nervous-system exam "
        "(help: one mnemonic, three colours, the eye-muscle trick and the exam trap), and the closing chart is a study sheet.",
        send="Send this to your study group before the nervous system exam 📚",
        flash_mystery=["both"], hook_title="SENSORY, MOTOR OR BOTH", grid_title="SENSORY, MOTOR OR BOTH",
        question="Cranial nerves: sensory, motor or both? Which one do you mix up?"),
]

# Dec 12: the subject ends 50 px above the caption band (anatomy/types.py clear_spec)
ITEMS = [(f, {**q, "caption_clear": True}) for f, q in ITEMS]
ITEMS2 = [(f, {**q, "caption_clear": True}) for f, q in ITEMS2]

if __name__ == "__main__":
    for file, q in ITEMS + ITEMS2:
        path = BANK / f"{file}.json"
        path.write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
