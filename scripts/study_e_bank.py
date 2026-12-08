"""Writes "Never Mix Them Up Again" #24-#25 (fmt-types-79, 80) into banks/types/: the ankle and shoulder study
sequels the Dec 7 knees-hit rule asks for (keep 2+ study videos in stock for knees, shoulders, ankles and backs).
Same mold as scripts/study_b_bank.py (the confusing pair as the big title from frame 0, each term on the 3D body with
a memory trick and the exam trap, the closing chart as a study sheet, a save line and the series follow reason before
the send line).

    python scripts/study_e_bank.py

fmt-types-79 (#24): high vs low ankle sprain: ATFL, CFL, PTFL, the syndesmosis, the deltoid ligament, the malleoli.
  Shots from fmt-types-10 (ankle.json: the rolled and high sprains) and fmt-types-42 (hurt_ankle_2.json: the inside
  sprain), plus the CFL and PTFL drawn as bands on the same leg model (toes toward -y, the lateral side toward -x).
fmt-types-80 (#25): dislocated vs separated shoulder: the glenoid, the rotator cuff, Bankart vs SLAP tears.
  Shots from fmt-types-18 (hurt_shoulder.json) and fmt-types-48 (rotator_cuff.json).
fmt-types-81 (#26): spondylolysis vs spondylolisthesis vs spondylosis, a herniated ("slipped") disc and a compression
  fracture. Shots from fmt-types-11 (back.json) and fmt-types-41 (hurt_lower_back.json), as they rendered there.
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_b_bank import PH, study  # noqa: E402
from writer_bank import BANK, old, pt, ty  # noqa: E402

PH.update({24: "twˈɛnti fˈɔːɹ", 25: "twˈɛnti fˈaɪv", 26: "twˈɛnti sˈɪks", 27: "twˈɛnti sˈɛvən"})


def still(show, **extra):
    """A shot without its motion or break: the same framing, held still, for naming a part."""
    s = copy.deepcopy(show)
    for k in ("moves", "tears", "hurt", "pulse"):
        s.pop(k, None)
    return {**s, "chart_t": 0.0, **extra}


# --- fmt-types-79: the ankle ligaments (model "leg") -------------------------------------------------------------
ROLLED = old("ankle", "rolled")         # the foot rolls in and the ATFL tears
HIGH = old("ankle", "high")             # the foot twists out and the tibiofibular ligaments tear
INSIDE = old("hurt_ankle_2", "inside")  # the foot rolls out and the deltoid ligament tears
ATFL_BAND = ROLLED["bands"][0]
CFL_BAND = {"name": "CFL", "from": {"part": "Fibula.r", "at": [0.3, 0.6, 0.0]},
            "to": {"part": "Calcaneus.r", "at": [0.02, 0.6, 0.6]}, "width": 0.007, "thick": 0.003}
PTFL_BAND = {"name": "PTFL", "from": {"part": "Fibula.r", "at": [0.6, 0.95, 0.04]},
             "to": {"part": "Talus.r", "at": [0.3, 1.0, 0.35]}, "width": 0.007, "thick": 0.003}
OUTER = [ATFL_BAND, CFL_BAND, PTFL_BAND]
CFL = still(ROLLED, bands=OUTER, lit=["CFL"], ghost=[], orient=[0, 0, 75], pin=pt("CFL", [0.5, 0.5, 0.5]), zoom=0.45)
PTFL = still(ROLLED, bands=OUTER, lit=["PTFL"], ghost=[], orient=[0, 0, 130], pin=pt("PTFL", [0.5, 0.5, 0.5]),
             zoom=0.45)
MALLEOLI = still(old("hurt_ankle_2", "both"), lit=["Fibula.r", "Tibia.r"], orient=[0, 0, 0],
                 pin=pt("Fibula.r", [0.3, 0.5, 0.03]))

ATFL = "[ATFL](ˈeɪ tˈi ˈɛf ˈɛl)"
CFLN, PTFLN = "[CFL](sˈi ˈɛf ˈɛl)", "[PTFL](pˈi tˈi ˈɛf ˈɛl)"
TEAR, TEARS = "[tear](tˈɛɹ)", "[tears](tˈɛɹz)"
MALS = "[Malleoli](məlˈiːoʊlaɪ)"

# --- fmt-types-80: the shoulder (model "shoulder") -------------------------------------------------------------
DISLOCATED = old("hurt_shoulder", "dislocation")
SEPARATED = old("hurt_shoulder", "separation")
CUFF = old("hurt_shoulder", "cuff")
BANKART = old("hurt_shoulder", "labrum")   # its tear sits on the front-bottom of the rim (at y 0.15, z 0.25)
LABRUM = old("rotator_cuff", "labrum")     # the rim alone, the arm bone see-through
GLENOID = {**copy.deepcopy(LABRUM), "lit": ["Glenoid labrum.r"], "zoom": 0.75,
           "pin": pt("Glenoid labrum.r", [0.5, 0.5, 0.5])}  # the pin in the ring's middle: the socket itself
SLAP = {**copy.deepcopy(LABRUM), "hurt": ["Glenoid labrum.r"], "pulse": 1.2,
        "pin": pt("Glenoid labrum.r", [0.5, 0.5, 1.0]), "chart_t": 1.0}

GLN = "[Glenoid](ɡlˈɛnɔɪd)"
DIS = "[Dislocated](dˈɪsloʊkˌeɪɾᵻd)"  # Kokoro says dislo-CAY-ted on its own (tests/test_types.py)
BKT = "[Bankart](bˈæŋkɑːɹt)"
SUPRA = "[supraspinatus](sˌupɹəspaɪnˈeɪtəs)"

# --- fmt-types-81: the lower back (model "spine", the discs and nerves drawn as blobs and bands) ------------------
LYSIS = old("back", "stress")                 # L5's thin back bridge (the pars) cracks as the back arches
LISTHESIS = old("back", "slip")               # the spine above slides forward over the sacrum
SPONDYLOSIS = old("back", "stenosis")         # bone spurs grow and the nerves' space narrows
DISC = old("back", "disc")                    # the disc's soft center pushes out onto a nerve root
COMPRESS = old("hurt_lower_back", "compress")  # a vertebra's body squashed flatter
SL = "[Spondylolysis](spˌɑːndɪlˈɑːləsɪs)"
SLL = "[spondylolisthesis](spˌɑːndɪloʊlɪsθˈiːsɪs)"
SOS = "[Spondylosis](spˌɑːndɪlˈoʊsɪs)"

ANKLE_SEND = "Send this to the teammate who keeps rolling their ankle 🦶"
SHOULDER_SEND = "Send this to your lab partner before the practical 📚"  # the back video too


def pair_title(item, text):
    """The pair's big title from frame 0 and on the closing chart, when "A VS B" would be too long."""
    file, q = item
    return file, {**q, "hook_title": text, "grid_title": text}


ITEMS = [
    pair_title(study(
        "fmt-types-79", "ankle_sprains", 24, "High ankle sprain", "Low ankle sprain",
        "High ankle sprain versus low ankle sprain. You'll never mix them up again.",
        "High vs low ankle sprain: 6 ankle ideas you'll never mix up again",
        "6 ankle ideas, outside first.", [
            ty("low", "LOW SPRAIN", ["Low sprain", "rolls in: ATFL first"], "none",
               ["Low ankle sprain. The common one: your foot rolls in,",
                f"and the outside ligaments stretch or {TEAR}. First, the {ATFL}, at the front."], ROLLED),
            ty("cfl", "CFL", ["CFL", "fibula to heel: next"], "none",
               [f"{CFLN}. From your fibula down to your heel bone.",
                f"Roll harder, and it {TEARS} next."], CFL),
            ty("ptfl", "PTFL", ["PTFL", "back: strongest of 3"], "none",
               [f"{PTFLN}. At the back: the strongest of the three, and the one torn least."], PTFL),
            ty("high", "HIGH SPRAIN", ["High sprain", "twists out: leg bones"], "none",
               ["High ankle sprain. Your foot twists outward,",
                f"and the ligaments joining your two leg bones, above the ankle, stretch or {TEAR}.",
                "Exam trap: it's not the outside ligaments, and it's slower to heal."], HIGH),
            ty("deltoid", "DELTOID", ["Deltoid", "inside: a Greek delta"], "none",
               ["Deltoid ligament. The thick fan on the inside, shaped like a Greek delta.",
                "Usually your foot rolls outward to sprain it, and that's much rarer."], INSIDE),
            ty("malleoli", "MALLEOLI", ["Malleoli", "outer: fibula, lower"], "none",
               [f"{MALS}. Your ankle bumps: the outer one is the end of your fibula,",
                "the inner one, your tibia. The outer bump sits lower."], MALLEOLI),
        ], ["low", "cfl", "high", "deltoid", "malleoli"], "Which one did you have backwards?",
        "A typical (low, lateral) ankle sprain happens when the foot rolls inward (inversion, usually with plantar "
        "flexion) and injures the lateral ligaments: the anterior talofibular ligament (ATFL, from the front of the "
        "lateral malleolus of the fibula to the talus) is the first and most often injured; with more force the "
        "calcaneofibular ligament (CFL, from near the tip of the fibula down to the lateral calcaneus, the heel bone) "
        "tears next; the posterior talofibular ligament (PTFL) is the strongest of the three and the least often "
        "torn. A high ankle sprain is an injury to the distal tibiofibular syndesmosis (the ligaments joining the "
        "tibia and fibula above the ankle joint, such as the anterior inferior tibiofibular ligament), usually from "
        "external rotation (the foot twisting outward); it is less common than a lateral sprain and typically takes "
        "longer to recover. The deltoid ligament is the strong, triangular (fan-shaped, named for the Greek letter "
        "delta) medial ligament of the ankle; it is usually injured by eversion (the foot rolling outward), and isolated "
        "deltoid sprains are much less common than lateral sprains. The lateral malleolus is the distal end of the "
        "fibula; the medial malleolus is the distal end of the tibia; the lateral malleolus extends farther "
        "distally (lower) than the medial malleolus.",
        ["https://www.ncbi.nlm.nih.gov/books/NBK459212/",
         "https://www.ncbi.nlm.nih.gov/books/NBK545175/",
         "https://orthoinfo.aaos.org/en/diseases--conditions/sprained-ankle/",
         "https://teachmeanatomy.info/lower-limb/joints/ankle-joint/",
         "https://openstax.org/books/anatomy-and-physiology-2e/pages/8-4-bones-of-the-lower-limb"],
        "lofi-3",
        "Athletes, coaches and parents who've rolled an ankle, plus PT, athletic-training and A&P students, for whom "
        "the ATFL-CFL-PTFL order and high vs low sprain are classic exam and sideline questions. They send it to the "
        "teammate who keeps rolling their ankle (help: it names what they actually tore and why a high sprain keeps "
        "them out longer), and students save the closing chart as a study sheet. An ankle study sequel kept in "
        "stock per the Dec 7 knees-hit rule.",
        send=ANKLE_SEND), "HIGH VS LOW ANKLE SPRAIN"),
    pair_title(study(
        "fmt-types-80", "shoulder_terms", 25, "Dislocated", "Separated",
        f"{DIS} versus separated shoulder. You'll never mix them up again.",
        "Dislocated vs separated shoulder: 6 shoulder terms you'll never mix up again",
        "6 shoulder terms, the two most mixed up first.", [
            ty("dislocated", "DISLOCATED", ["Dislocated", "ball out of socket"], "none",
               [f"{DIS}. The ball of your arm bone pops out of its socket,",
                "almost always out the *front*."], DISLOCATED),
            ty("separated", "SEPARATED", ["Separated", "AC joint, collarbone"], "none",
               ["Separated. The ball stays in. Land on the point of your shoulder,",
                f"and the ligaments joining collarbone to shoulder blade stretch or {TEAR}.",
                "Exam trap: a separation isn't the ball and socket at all."], SEPARATED),
            ty("glenoid", "GLENOID", ["Glenoid", "a shallow golf tee"], "none",
               [f"{GLN}. The socket on your shoulder blade: shallow, like a golf tee.",
                "That's a big reason your shoulder is the major joint that dislocates most."], GLENOID),
            ty("cuff", "ROTATOR CUFF", ["Rotator cuff", "muscles: top tears"], "none",
               [f"Rotator cuff {TEAR}. Four muscles hold the ball on that tee.",
                f"The tendon on top, the {SUPRA}, {TEARS} most."], CUFF),
            ty("bankart", "BANKART", ["Bankart", "rim: front-bottom"], "none",
               [f"{BKT} {TEAR}. The cartilage rim around the socket is the labrum.",
                f"When the ball pops out the front, it can {TEAR} the rim's front-bottom."], BANKART),
            ty("slap", "SLAP", ["SLAP", "rim: the top"], "none",
               [f"[SLAP](slˈæp) {TEAR}. The top of the rim, where a biceps tendon anchors.",
                "Exam trap: SLAP is the top. Bankart is the front-bottom."], SLAP),
        ], ["dislocated", "separated", "glenoid", "bankart", "slap"], "Which one did you have backwards?",
        "Shoulder dislocation: the head (ball) of the humerus comes out of the glenoid (socket) at the "
        "glenohumeral joint; about 95% of shoulder dislocations are anterior (out the front). Shoulder separation: "
        "an injury to the acromioclavicular (AC) joint, where the clavicle (collarbone) meets the acromion of the "
        "scapula (shoulder blade); the AC (and coracoclavicular) ligaments are stretched or torn, usually by a fall "
        "onto the point of the shoulder; the glenohumeral joint is not involved. The glenoid cavity of the scapula "
        "is shallow (often likened to a golf ball on a tee), a main reason the shoulder (glenohumeral joint) is the "
        "most commonly dislocated major joint. The rotator cuff is four muscles (supraspinatus, infraspinatus, teres "
        "minor, subscapularis) whose tendons hold the humeral head in the glenoid; the supraspinatus tendon is the "
        "most commonly torn. The glenoid labrum is a fibrocartilage rim around the glenoid that deepens the socket. "
        "A Bankart lesion is a tear of the anterior-inferior (front-bottom) labrum, typically caused by an anterior "
        "dislocation. A SLAP lesion (superior labrum, anterior to posterior) is a tear of the top of the labrum, "
        "where the long head of the biceps tendon attaches; it is common in overhead throwing athletes.",
        ["https://www.ncbi.nlm.nih.gov/books/NBK459125/",
         "https://orthoinfo.aaos.org/en/diseases--conditions/shoulder-separation/",
         "https://orthoinfo.aaos.org/en/diseases--conditions/dislocated-shoulder/",
         "https://www.ncbi.nlm.nih.gov/books/NBK538234/",
         "https://orthoinfo.aaos.org/en/diseases--conditions/slap-tears/"],
        "lofi-2",
        "A&P, PT, athletic-training, nursing and pre-med students (dislocation vs separation and Bankart vs SLAP are "
        "classic exam and practical swaps), plus athletes who've hurt a shoulder. They send it to their lab partner "
        "before the practical (help: a trick for each term and the traps), and the closing chart is a study sheet "
        "worth saving. A shoulder study sequel kept in stock per the Dec 7 knees-hit rule.",
        send=SHOULDER_SEND), "DISLOCATED VS SEPARATED"),
    study(
        "fmt-types-81", "spondylo", 26, "Spondylolysis", "Spondylolisthesis",
        f"{SL} versus {SLL}. You'll never mix them up again.",
        "Spondylolysis vs spondylolisthesis: 5 back terms you'll never mix up again",
        "5 back terms, starting with the sound-alikes.", [
            ty("lysis", "SPONDYLOLYSIS", ["Spondylolysis", "a crack at the back"], "none",
               [f"{SL}. A crack in the thin bridge at the back of a vertebra.",
                "[Lysis](lˈaɪsɪs) means loosening: the bone is broken, but nothing has slid.",
                "It's usually L5, and common in teens in sports that arch the back."], LYSIS),
            ty("listhesis", "SLIPPED VERTEBRA", ["Slipped vertebra", "spondylolisthesis"], "none",
               [f"Slipped vertebra: {SLL}.",
                "One vertebra slides forward over the one below.",
                "In Greek, [olisthesis](ˌoʊlɪsθˈiːsɪs) means slipping. That crack can let it slide."], LISTHESIS),
            ty("spondylosis", "SPONDYLOSIS", ["Spondylosis", "wear and tear"], "none",
               [f"{SOS}. No crack, no slide: wear and {TEAR} of the spine with age.",
                "Bone spurs can grow and narrow the space for your nerves."], SPONDYLOSIS),
            ty("disc", "HERNIATED DISC", ["Herniated disc", "soft center out"], "none",
               ["Herniated disc. The soft center pushes out and can press on a nerve.",
                "Exam trap: people call it a slipped disc, but the disc doesn't slip."], DISC),
            ty("compress", "COMPRESSION", ["Compression", "body crushed flatter"], "none",
               ["Compression fracture. The block-shaped front of a vertebra is crushed flatter,",
                "most often because osteoporosis has made the bone thin."], COMPRESS),
        ], ["lysis", "listhesis", "spondylosis", "disc", "compress"], "Which one did you have backwards?",
        "Spondylolysis is a defect or stress fracture of the pars interarticularis, the thin bridge of bone in the "
        "posterior arch of a vertebra; it occurs most often at L5 and is a common cause of low back pain in "
        "adolescent athletes in sports with repeated lumbar extension (arching the back), such as gymnastics. The "
        "suffix -lysis is from Greek for loosening or dissolution. Spondylolisthesis is the forward slippage of one "
        "vertebra over the one below it (from Greek olisthesis, slipping); a bilateral pars defect (spondylolysis) "
        "can lead to it (isthmic spondylolisthesis). Spondylosis is age-related degeneration (wear and tear) of the "
        "spine (discs and facet joints) and can include bone spurs (osteophytes) that narrow the spinal canal or "
        "foramina (spinal stenosis). A herniated disc is when the soft inner nucleus pulposus pushes out through the "
        "annulus fibrosus and can compress a nerve root; 'slipped disc' is a common name for it, though the disc does "
        "not slip. A vertebral compression fracture is a collapse (wedging) of the vertebral body, the block-shaped "
        "front part of the vertebra; osteoporosis is the most common cause.",
        ["https://www.ncbi.nlm.nih.gov/books/NBK513333/",
         "https://www.ncbi.nlm.nih.gov/books/NBK430767/",
         "https://www.ncbi.nlm.nih.gov/books/NBK551606/",
         "https://www.nhs.uk/conditions/slipped-disc/",
         "https://orthoinfo.aaos.org/en/diseases--conditions/spondylolysis-and-spondylolisthesis/"],
        "lofi-2",
        "PT, athletic-training, kinesiology, nursing and radiography students, for whom spondylolysis, "
        "spondylolisthesis and spondylosis are the classic sound-alike trap, plus gymnasts, dancers and their "
        "parents. They send it to their lab partner or study group before the exam (help: one rule tells the three "
        "apart, plus the slipped-disc trap), and the closing chart is a study sheet worth saving. A back study "
        "sequel kept in stock per the Dec 7 knees-hit rule.",
        send=SHOULDER_SEND),
]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
