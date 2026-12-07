"""Writes the second Dec 7 batch of the "Never Mix Them Up Again" study series (#15-#19, fmt-types-63 to 67) into
banks/types/. Same mold as scripts/study_bank.py (fmt-types-43..49, 57: the confusing pair as the big title from
frame 0, "<X> versus <Y>. You'll never mix them up again.", each term on the 3D body with a memory trick and the exam
trap, the closing chart as a study sheet), plus a spoken save line and the series follow reason before the send line.

    python scripts/study_b_bank.py

fmt-types-63 (#15): the 8 carpal bones (trapezium vs trapezoid, "She Looks Too Pretty, Try To Catch Her").
fmt-types-64 (#16): 8 skull bones (sphenoid vs ethmoid, PEST OF 6, maxilla vs mandible).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import BANK, CREDIT, pt, ty  # noqa: E402

SEND = "Send this to your lab partner before the practical 📚"
TAGS = ["#anatomy", "#anatomyandphysiology", "#nursingstudent", "#premed", "#physicaltherapy"]
PH = {16: "sˌɪkstˈiːn", 17: "sˌɛvəntˈiːn", 18: "ˌeɪtˈiːn", 19: "nˌaɪntˈiːn", 20: "twˈɛnti"}


def study(id_, file, n, a, b, hook, title, intro, types, flash, ask, why, sources, music, who, send=SEND, **extra):
    """One "Never Mix Them Up Again" video. The outro asks, gives the save line and the series follow reason, then
    names who to send it to."""
    return file, {
        "id": id_, "scene": "parts", "for": who,
        "title": title, "question": f"{a} vs {b}. {ask}",
        "hook": hook, "hook_title": f"{a.upper()} VS {b.upper()}",
        "intro": intro, "flash": flash, "types": types,
        "outro": [ask.replace("you", "*you*", 1),
                  f"Save this for your practical, and follow for [#{n + 1}](nˈʌmbɚ {PH[n + 1]}).",
                  send.rsplit(" ", 1)[0] + "."],
        "grid_title": f"{a.upper()} VS {b.upper()}",
        "why": why, "hashtags": TAGS, "sources": sources, "credit": CREDIT, "send": send, "music": music,
        "caption_extra": f"Never Mix Them Up Again #{n}. Follow for #{n + 1} 👀",
        "goal": "study", **extra}


def two(t, label2, line=1):
    """A pair: the label switches to the second term on its line (and the pin slides, when it rides a group)."""
    return {**t, "label2": label2, **({"switch_line": line} if line != 1 else {})}


def centre(box):
    return [round((a + b) / 2, 4) for a, b in zip(*box)]


# --- fmt-types-63: the 8 carpal bones (model "forearm": radius, ulna and the hand; palm toward the camera) ----------
CARPALS = {  # body-coordinate boxes from assets/models/forearm.blend (palm faces -y, thumb at -x, fingers down -z)
    "Scaphoid bone.r": [[-0.2821, -0.026, 0.8465], [-0.2575, -0.0101, 0.8627]],
    "Lunate bone.r": [[-0.2612, -0.0264, 0.8476], [-0.2439, -0.0092, 0.8608]],
    "Triquetrum bone.r": [[-0.2508, -0.0294, 0.8389], [-0.2397, -0.0134, 0.8532]],
    "Pisiform bone.r": [[-0.2481, -0.0373, 0.8397], [-0.2394, -0.0265, 0.852]],
    "Trapezium bone.r": [[-0.2911, -0.0342, 0.8357], [-0.2734, -0.0167, 0.8565]],
    "Trapezoid bone.r": [[-0.2824, -0.0278, 0.8326], [-0.2707, -0.0123, 0.8457]],
    "Capitate bone.r": [[-0.2732, -0.0269, 0.8319], [-0.2565, -0.009, 0.8553]],
    "Hamate bone.r": [[-0.2603, -0.0335, 0.8309], [-0.2442, -0.0101, 0.8511]],
}
PROXIMAL = ["Scaphoid bone.r", "Lunate bone.r", "Triquetrum bone.r", "Pisiform bone.r"]
DISTAL = ["Trapezium bone.r", "Trapezoid bone.r", "Capitate bone.r", "Hamate bone.r"]
HAND = ["Radius.r", "Ulna.r"] + list(CARPALS) + [
    f"{w} metacarpal bone.r" for w in ("First", "Second", "Third", "Fourth", "Fifth")] + [
    f"{p} phalanx of {f} finger of hand.r" for f in ("first", "second", "third", "fourth", "fifth")
    for p in ("Proximal", "Middle", "Distal") if not (f == "first" and p == "Middle")]
WRIST = [[-0.305, -0.05, 0.80], [-0.225, 0.0, 0.905]]  # the carpals, the metacarpal bases and the forearm's end


def wrist(lit, pin_part, at=(0.5, 0.0, 0.5), orient=(0, 180, 0), zoom=0.6, focus=None):
    """The right wrist with the fingers up and the palm toward the camera (thumb on the right, as you see your own
    right palm), one bone or a row lit, the camera closing in."""
    return {"model": "forearm", "parts": HAND, "orient": list(orient), "frame": WRIST, "lit": lit,
            "pin": pt(pin_part, list(at)), "focus": pt(focus or pin_part, [0.5, 0.5, 0.5]), "zoom": zoom,
            "chart_t": 0.0, "chart_frame": [[-0.3, -0.04, 0.815], [-0.235, 0.0, 0.875]]}


SCAPHOID = wrist(["Scaphoid bone.r"], "Scaphoid bone.r", zoom=0.5)
LUNATE = wrist(["Lunate bone.r"], "Lunate bone.r", zoom=0.5)
TRIQUETRUM = wrist(["Triquetrum bone.r"], "Triquetrum bone.r", (0.0, 0.3, 0.8), (0, 180, -60), 0.45)
PISIFORM = wrist(["Pisiform bone.r"], "Pisiform bone.r", (0.5, 0.0, 0.5), (0, 180, -35), 0.5)
TRAPEZIUM = wrist(["Trapezium bone.r"], "Trapezium bone.r", (0.2, 0.0, 0.5), (0, 180, 25), 0.5)
TRAPEZOID = wrist(["Trapezoid bone.r"], "Trapezoid bone.r", zoom=0.5)
CAPITATE = wrist(["Capitate bone.r"], "Capitate bone.r", zoom=0.5)
HAMATE = wrist(["Hamate bone.r"], "Hamate bone.r", (0.5, 0.0, 0.6), (0, 180, -20), 0.5)

SC, LU = "[Scaphoid](skˈæfɔɪd)", "[Lunate](lˈuːneɪt)"
TQ, PI = "[Triquetrum](tɹaɪkwˈiːtɹəm)", "[Pisiform](pˈɪsɪfɔːɹm)"
TM, TD = "[Trapezium](tɹəpˈiːziəm)", "[Trapezoid](tɹˈæpəzɔɪd)"
CA, HA = "[Capitate](kˈæpɪteɪt)", "Hamate"


def low(w):
    return w.replace("[" + w[1], "[" + w[1].lower(), 1)


# --- fmt-types-64: 8 skull bones (model "head": the skull's bones in body coordinates; face toward -y) ---------------
FACE = ["Frontal bone", "Nasal bone.l", "Nasal bone.r", "Maxilla.l", "Maxilla.r", "Zygomatic bone.l", "Zygomatic bone.r",
        "Lacrimal bone.l", "Lacrimal bone.r"]
SKULL = [[-0.075, -0.101, 1.496], [0.075, 0.104, 1.706]]


def skull(lit, pin_part, at, orient, zoom=0.75, ghost=(), focus=None, **extra):
    return {"model": "head", "orient": list(orient), "frame": SKULL, "lit": list(lit), "ghost": list(ghost),
            "pin": pt(pin_part, list(at)), "focus": pt(focus or pin_part, [0.5, 0.5, 0.5]), "zoom": zoom,
            "chart_t": 0.0, **extra}


VAULT = ["Frontal bone", "Parietal bone.l", "Parietal bone.r"]  # see-through, so the floor shows from above
SPHENOID = skull(["Sphenoid bone"], "Sphenoid bone", [0.2, 0.5, 1.0], (62, 0, 0), 0.55, ghost=VAULT,
                 ghost_alpha=0.12)
ETHMOID = skull(["Ethmoid bone"], "Ethmoid bone", [0.5, 0.3, 1.0], (62, 0, 0), 0.45, ghost=VAULT,
                ghost_alpha=0.12)
PARIETAL = skull(["Parietal bone.l", "Parietal bone.r"], "Parietal bone.r", [0.3, 0.5, 0.9], (35, 0, 60), 0.6)
TEMPORAL = skull(["Temporal bone.l", "Temporal bone.r"], "Temporal bone.r", [0.0, 0.5, 0.5], (0, 0, 90), 0.6)
OCCIPITAL = skull(["Occipital bone"], "Occipital bone", [0.5, 1.0, 0.6], (-25, 0, 160), 0.6)
FRONTAL = skull(["Frontal bone"], "Frontal bone", [0.5, 0.0, 0.7], (0, 0, 20), 0.6)
MAXILLA = skull(["Maxilla.l", "Maxilla.r"], "Maxilla.r", [0.4, 0.0, 0.3], (0, 0, 25), 0.55)
JAW = {"xyz": [0.0, -0.004, 1.565]}  # the jaw joints' line, just in front of the ear canals
MANDIBLE = skull(["Mandible"], "Mandible", [0.5, 0.0, 0.15], (0, 0, 65), 0.6,
                 moves=[{"parts": ["Mandible"], "pivot": JAW,
                         "keys": [[0, 0, 0, 0], [0.6, 10, 0, 0], [1.2, 0, 0, 0], [1.8, 10, 0, 0], [2.4, 0, 0, 0]]}])

SP, ET = "[Sphenoid](sfˈiːnɔɪd)", "[Ethmoid](ˈɛθmɔɪd)"
PA, OC = "[Parietal](pəɹˈaɪɪɾəl)", "[Occipital](ɑːksˈɪpɪɾəl)"
MX, MD = "[Maxilla](mæksˈɪlə)", "[Mandible](mˈændɪbəl)"


ITEMS = [
    study("fmt-types-63", "carpals", 15, "Trapezium", "Trapezoid",
          f"{TM} versus {low(TD)}. You'll never mix them up again.",
          "Trapezium vs trapezoid: all 8 wrist bones you'll never mix up again", "All 8 wrist bones, in two rows of 4.", [
              ty("scaphoid", "SCAPHOID", ["Scaphoid", "boat; breaks most"], "none",
                 [f"{SC}. Thumb side of the first row. It's shaped like a boat.",
                  "Exam trap: it's the wrist bone broken most, often in a fall on an open hand.",
                  "The clue: pain in the snuffbox, the hollow on the back of your wrist."], SCAPHOID),
              ty("lunate", "LUNATE", ["Lunate", "moon; dislocates most"], "none",
                 [f"{LU}. Next to it, shaped like a crescent moon. Luna means moon.",
                  "It's the wrist bone that dislocates most often."], LUNATE),
              ty("triquetrum", "TRIQUETRUM", ["Triquetrum", "3 corners, pinky side"], "none",
                 [f"{TQ}. Three-cornered, on your pinky side."], TRIQUETRUM),
              ty("pisiform", "PISIFORM", ["Pisiform", "a pea in a tendon"], "none",
                 [f"{PI}. A pea-shaped bone sitting on it, inside a tendon.",
                  "That's the row nearest your forearm: She Looks Too Pretty."], PISIFORM),
              ty("trapezium", "TRAPEZIUM", ["Trapezium", "under the thUMb"], "none",
                 [f"{TM}. Second row, right under your thumb.",
                  "Trapezium, thumb. Both are spelled with a U and an M."], TRAPEZIUM),
              ty("trapezoid", "TRAPEZOID", ["Trapezoid", "by the index finger"], "none",
                 [f"{TD}. Its smaller neighbor, under your index finger."], TRAPEZOID),
              ty("capitate", "CAPITATE", ["Capitate", "biggest, in the middle"], "none",
                 [f"{CA}. The biggest wrist bone, right in the middle, with a rounded head."], CAPITATE),
              ty("hamate", "HAMATE", ["Hamate", "the hook"], "none",
                 [f"{HA}. It has a hook on the palm side, near your pinky.",
                  "That's the second row: Try To Catch Her."], HAMATE),
          ], ["scaphoid", "lunate", "trapezium", "trapezoid", "hamate"], "Which one do you always swap?",
          "There are 8 carpal (wrist) bones in two rows of four. Proximal row (nearest the forearm), from lateral "
          "(thumb side) to medial (little-finger side) in anatomical position: scaphoid, lunate, triquetrum, pisiform. "
          "Distal row, lateral to medial: trapezium, trapezoid, capitate, hamate. A common mnemonic for that order is "
          "'She Looks Too Pretty, Try To Catch Her'. Scaphoid: from Greek skaphe/skaphos, boat (boat-shaped); the "
          "most commonly fractured carpal bone, usually from a fall on an outstretched hand; tenderness in the "
          "anatomical snuffbox (the hollow on the back of the wrist at the base of the thumb) is the classic sign. "
          "Lunate: from Latin luna, moon (crescent-shaped); the most commonly dislocated carpal bone. Triquetrum: "
          "Latin for three-cornered, on the medial (ulnar) side of the proximal row. Pisiform: pea-shaped (Latin "
          "pisum, pea), a sesamoid bone within the tendon of flexor carpi ulnaris, sitting on the palmar surface of "
          "the triquetrum. Trapezium: at the base of the thumb, articulating with the first metacarpal (the thumb's "
          "saddle joint); the memory aid 'trapezium, thumb: both end in -um' (trapeziUM under the thUMb). Trapezoid: "
          "smaller, between the trapezium and capitate, articulating with the second (index) metacarpal. Capitate: "
          "the largest carpal bone, in the centre of the distal row; from Latin caput, head, for its rounded head "
          "(proximal end). Hamate: from Latin hamatus, hooked; its hook (hamulus) projects on the palmar side near "
          "the little finger and can fracture in golf, baseball and racquet sports.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/8-2-bones-of-the-upper-limb",
           "https://teachmeanatomy.info/upper-limb/bones/carpal-bones/",
           "https://www.ncbi.nlm.nih.gov/books/NBK536965/",
           "https://www.ncbi.nlm.nih.gov/books/NBK536907/",
           "https://www.etymonline.com/word/scaphoid"],
          "lofi-5",
          "A&P, nursing, pre-med, PT and OT students before a bone practical, where the 8 carpals and trapezium vs "
          "trapezoid are the classic wrist questions. They send it to their lab partner before the practical "
          "(help: the order mnemonic, a trick for each bone and the scaphoid trap), and the closing chart is a "
          "study sheet worth saving."),
    study("fmt-types-64", "skull_bones", 16, "Sphenoid", "Ethmoid",
          f"{SP} versus {low(ET)}. You'll never mix them up again.",
          "Sphenoid vs ethmoid: 8 skull bone names you'll never mix up again",
          "8 skull bone names. The cranium's six spell PEST OF.", [
              ty("parietal", "PARIETAL", ["Parietal", "a pair: the walls"], "none",
                 [f"{PA}. A pair of bones, the top and sides of your skull.",
                  "Parietal comes from the Latin for wall."], PARIETAL),
              ty("ethmoid", "ETHMOID", ["Ethmoid", "a sieve, by the eyes"], "none",
                 [f"{ET}. A small, light bone between your eye sockets.",
                  "Ethmoid means sieve: your smell nerves pass through its tiny holes."], ETHMOID),
              ty("sphenoid", "SPHENOID", ["Sphenoid", "butterfly; keystone"], "none",
                 [f"{SP}. A butterfly-shaped bone behind your eyes.",
                  "Exam trap: it touches every other cranial bone. It's the keystone."], SPHENOID),
              ty("temporal", "TEMPORAL", ["Temporal", "a pair, by the ears"], "none",
                 ["Temporal. A pair at your temples, around your ears.",
                  "Each holds an ear canal, and the bump behind your ear."], TEMPORAL),
              ty("occipital", "OCCIPITAL", ["Occipital", "back, the big hole"], "none",
                 [f"{OC}. The back and base of your skull.",
                  "Its big hole is where your brainstem meets your spinal cord."], OCCIPITAL),
              ty("frontal", "FRONTAL", ["Frontal", "forehead, eye roofs"], "none",
                 ["Frontal. Your forehead, and the roofs of your eye sockets.",
                  "That's PEST OF 6: six names, eight bones."], FRONTAL),
              ty("maxilla", "MAXILLA", ["Maxilla", "upper jaw, stays put"], "none",
                 [f"{MX}. Your upper jaw. It holds your upper teeth and never moves."], MAXILLA),
              ty("mandible", "MANDIBLE", ["Mandible", "lower jaw: it moves"], "none",
                 [f"{MD}. Your lower jaw, the only skull bone that moves when you chew.",
                  "Upper is [maxilla](mæksˈɪlə). Lower is [mandible](mˈændɪbəl)."], MANDIBLE),
          ], ["ethmoid", "sphenoid", "parietal", "occipital", "mandible"], "Which one did you get wrong?",
          "The cranium has 8 bones: frontal (1), parietal (2), temporal (2), occipital (1), sphenoid (1) and ethmoid "
          "(1). A common mnemonic for the six names is PEST OF 6: Parietal, Ethmoid, Sphenoid, Temporal, Occipital, "
          "Frontal (six names, eight bones because the parietal and temporal bones are pairs). Sphenoid: Greek "
          "sphenoeides, wedge-shaped; often described as butterfly- or bat-shaped; it lies in the middle of the skull "
          "base behind the eyes (forming part of the orbits) and articulates with all the other cranial bones, so it "
          "is called the keystone of the cranial floor. Ethmoid: Greek ethmos, sieve; a light, delicate bone between "
          "the orbits forming part of the nasal cavity; its cribriform plate is perforated by small holes through "
          "which the olfactory nerve fibres pass. Parietal bones: a pair forming most of the roof and sides of the "
          "cranium; Latin paries, wall. Temporal bones: a pair forming the lower sides of the skull around the ears "
          "(the temples); each contains the external acoustic meatus (ear canal) and has the mastoid process, the "
          "bump behind the ear. Occipital bone: the back and base of the skull; its foramen magnum is the large "
          "opening where the brainstem (medulla oblongata) is continuous with the spinal cord. Frontal bone: the "
          "forehead and the roofs of the orbits (eye sockets). Maxilla (a pair fused in the midline): the upper jaw, "
          "holding the upper teeth; it does not move independently of the skull. Mandible: the lower jaw, the only "
          "skull bone that moves freely (at the temporomandibular joints), as in chewing.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/7-2-the-skull",
           "https://teachmeanatomy.info/head/osteology/skull/",
           "https://teachmeanatomy.info/head/osteology/sphenoid/",
           "https://www.ncbi.nlm.nih.gov/books/NBK499834/",
           "https://www.etymonline.com/word/ethmoid",
           "https://www.etymonline.com/word/parietal"],
          "ambient-5",
          "A&P, nursing, pre-med, dental and PT students before a skull practical, where sphenoid vs ethmoid and "
          "maxilla vs mandible are the classic mix-ups. They send it to their lab partner before the practical "
          "(help: PEST OF 6, a trick for each bone and the exam traps), and the closing chart is a study sheet worth "
          "saving."),
]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
