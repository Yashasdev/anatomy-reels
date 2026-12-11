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
               "Send this to your study group before the nervous system exam."]),
]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
