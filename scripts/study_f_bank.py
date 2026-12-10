"""Writes "Never Mix Them Up Again" #27-#28 (fmt-types-82, 83) into banks/types/: study sequels of the two sports
hits (fmt-types-54, Top 5 sports hardest on your shoulders, 123K on Dec 9; fmt-types-55, the knees one, 572K), per
the Dec 7 rule (answer a sports hit with study sequels on the same body part). Same mold as fmt-types-62 (the humerus
landmarks, scripts/study_a_bank.py): each landmark is a glowing dot on a surface vertex of the atlas bone, and on a
pair the dot and its label slide from the first spot to the second.

    python scripts/study_f_bank.py

fmt-types-82 (#27): acromion vs coracoid: 9 shoulder blade landmarks in 6 steps (model "shoulder").
fmt-types-83 (#28): condyle vs epicondyle: 7 knee bone landmarks in 6 steps (model "knee").

The points were read from the meshes (Blender, Dec 10, under the studio lock), in body coordinates: x more negative
laterally on the right side, y more negative toward the front, z up. Scapula: the most lateral vertex at the top
(acromion), the most anterior (coracoid tip), the posterior crest at mid-spine, the posterior surface above and below
the spine (the two fossae), the anterior surface (subscapular fossa), the scapula vertex nearest the labrum's centre
(glenoid cavity), the highest medial vertex (superior angle) and the lowest (inferior angle). Knee: the medial face
of the medial condyle and the most medial point 3 cm above it (epicondyle), the notch's roof seen from behind, the
medial half of the tibia's top, the most anterior point of the upper tibia (tuberosity), the patella's front and the
most lateral point of the fibula's head.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_a_bank import spot as _spot  # noqa: E402
from study_b_bank import PH, study  # noqa: E402
from study_e_bank import pair_title  # noqa: E402
from writer_bank import BANK, ty  # noqa: E402

PH.update({28: "twˈɛnti ˈeɪt", 29: "twˈɛnti nˈaɪn"})


def spot(*args, r=0.005, **kw):
    """study_a_bank.spot() with a bigger dot: these shots are wider than the humerus's, and a 3.5 mm dot read too
    small in the Dec 10 stills."""
    s = _spot(*args, **kw)
    s["blobs"][0]["size"] = [r] * 3
    return s
SEND = "Send this to your lab partner before the practical 📚"

# --- fmt-types-82: the shoulder blade (model "shoulder") ---------------------------------------------------------
BLADE = ["Clavicle.r", "Scapula.r", "Humerus.r"]
BLADE_BOX = [[-0.18, -0.01, 1.25], [-0.05, 0.115, 1.43]]
ACROMION, CORACOID = [-0.17358, 0.04492, 1.41201], [-0.13554, -0.00126, 1.39112]
SPINE = [-0.11026, 0.09363, 1.38111]
SUPRA_F, INFRA_F = [-0.09584, 0.06653, 1.39163], [-0.09578, 0.09227, 1.33156]
SUBSCAP_F = [-0.10155, 0.08335, 1.33757]
GLENOID = [-0.14955, 0.04236, 1.37625]
SUP_ANGLE, INF_ANGLE = [-0.08284, 0.07703, 1.40987], [-0.0935, 0.1011, 1.25427]

S_PROCESSES = spot("shoulder", BLADE, BLADE_BOX, ACROMION, CORACOID, orient=(20, 0, 20), zoom=0.45)
S_SPINE = spot("shoulder", BLADE, BLADE_BOX, SPINE, orient=(15, 0, 180), zoom=0.6)
S_FOSSAE = spot("shoulder", BLADE, BLADE_BOX, SUPRA_F, INFRA_F, orient=(30, 0, 180), zoom=0.6)
S_SUBSCAP = spot("shoulder", BLADE, BLADE_BOX, SUBSCAP_F, orient=(0, 0, 25), zoom=0.65)
S_GLENOID = {**spot("shoulder", BLADE, BLADE_BOX, GLENOID, orient=(0, 0, 90), zoom=0.5), "ghost": ["Humerus.r"]}
S_ANGLES = spot("shoulder", BLADE, BLADE_BOX, SUP_ANGLE, INF_ANGLE, orient=(0, 0, 180), zoom=0.9)

ACR, COR = "[Acromion](əkɹˈoʊmiən)", "[coracoid](kˈɔːɹəkɔɪd)"
FOS = "[fossa](fˈɑːsə)"

# --- fmt-types-83: the knee bones (model "knee") ------------------------------------------------------------------
KNEE = ["Femur.r", "Tibia.r", "Fibula.r", "Patella.r"]
KNEE_BOX = [[-0.14, -0.03, 0.3], [-0.03, 0.07, 0.58]]
MED_CONDYLE, MED_EPI = [-0.03849, 0.03577, 0.4361], [-0.03194, 0.03531, 0.465]
NOTCH = [-0.07489, 0.03674, 0.46817]
PLATEAU = [-0.05845, 0.02002, 0.43088]
TUBEROSITY = [-0.0837, -0.00506, 0.39942]
PATELLA = [-0.09237, -0.01866, 0.45278]
FIB_HEAD = [-0.12485, 0.03952, 0.40041]
CRUCIATES = ["Anterior cruciate ligament.r", "Posterior cruciate ligament.r"]

K_CONDYLES = spot("knee", KNEE, KNEE_BOX, MED_CONDYLE, MED_EPI, orient=(0, 0, -90), zoom=0.35)
K_NOTCH = {**spot("knee", KNEE + CRUCIATES, KNEE_BOX, NOTCH, orient=(-10, 0, 180), zoom=0.45),
           "lit": ["Landmark"] + CRUCIATES}
K_PLATEAU = spot("knee", ["Tibia.r", "Fibula.r"], [[-0.125, -0.01, 0.38], [-0.03, 0.07, 0.445]], PLATEAU,
                 orient=(55, 0, 0), zoom=0.7)
K_TUBEROSITY = spot("knee", KNEE, KNEE_BOX, TUBEROSITY, orient=(0, 0, 55), zoom=0.45)
K_PATELLA = spot("knee", KNEE, KNEE_BOX, PATELLA, orient=(0, 0, 20), zoom=0.5)
K_FIBULA = spot("knee", KNEE, KNEE_BOX, FIB_HEAD, orient=(0, 0, 85), zoom=0.45)

CON, EPI = "[Condyle](kˈɑːndaɪl)", "[epicondyle](ˌɛpɪkˈɑːndaɪl)"
CONS, EPIS = "[condyles](kˈɑːndaɪlz)", "[Epicondyles](ˌɛpɪkˈɑːndaɪlz)"
INTER = "[Intercondylar](ˌɪntɚkˈɑːndɪlɚ)"
SES = "[sesamoid](sˈɛsəmɔɪd)"

ITEMS = [
    pair_title(study(
        "fmt-types-82", "scapula", 27, "Acromion", "Coracoid",
        f"{ACR} versus {COR}. You'll never mix them up again.",
        "Acromion vs coracoid: 9 shoulder blade landmarks in 6 steps you'll never mix up",
        "9 landmarks on your shoulder blade, in 6 steps.", [
            ty("processes", "ACROMION", ["Acromion", "top tip of shoulder"], "none",
               [f"{ACR}. The flat tip on top of your shoulder: the high point you can feel.",
                f"[Coracoid](kˈɔːɹəkɔɪd) process. A hook of bone pointing forward, under your collarbone.",
                "Trick: coracoid means like a crow. Picture a crow's beak poking forward."],
               S_PROCESSES) | {"label2": "CORACOID"},
            ty("spine", "SPINE", ["Spine", "ridge on the back"], "none",
               ["Spine of the scapula. The bony ridge across the back of the blade.",
                "Follow it outward, and it ends as the acromion."], S_SPINE),
            ty("fossae", "SUPRASPINOUS", ["Supraspinous", "fossa: above spine"], "none",
               [f"Supraspinous {FOS}. The hollow above the spine, for your supraspinatus.",
                f"Infraspinous {FOS}. The bigger hollow below it, for your infraspinatus.",
                "Exam trap: spinous names the hollow. [Spinatus](spaɪnˈeɪtəs) names the muscle."],
               S_FOSSAE) | {"label2": "INFRASPINOUS"},
            ty("subscap", "SUBSCAPULAR", ["Subscapular", "fossa: front face"], "none",
               [f"Subscapular {FOS}. The front face of the blade, facing your ribs.",
                "The subscapularis muscle fills it."], S_SUBSCAP),
            ty("glenoid", "GLENOID", ["Glenoid cavity", "the shallow socket"], "none",
               ["[Glenoid](ɡlˈɛnɔɪd) cavity. The shallow socket where your arm bone's ball sits."], S_GLENOID),
            ty("angles", "SUPERIOR", ["Superior angle", "top inner corner"], "none",
               ["Superior angle. The top inner corner of the blade.",
                "Inferior angle. The pointed bottom tip."],
               S_ANGLES) | {"label2": "INFERIOR"},
        ], ["processes", "spine", "fossae", "angles"], "Which one did you always mix up?",
        "The scapula (shoulder blade) is a flat, triangular bone on the back of the thorax. The acromion (Greek akron, "
        "tip, + omos, shoulder) is the flattened lateral end of the spine of the scapula; it forms the point (summit) "
        "of the shoulder, articulates with the clavicle and can be felt under the skin. The coracoid process (Greek "
        "korax, crow or raven: like a crow's beak) is a hook-like projection that points forward (anterolaterally) "
        "from the upper scapula, just below the lateral part of the clavicle. The spine of the scapula is the "
        "prominent ridge across the posterior surface; laterally it continues as the acromion. The supraspinous fossa "
        "lies above the spine and holds the supraspinatus muscle; the infraspinous fossa, below the spine, is larger "
        "and holds the infraspinatus muscle. The subscapular fossa is the concave anterior (costal) surface, facing "
        "the ribs, filled by the subscapularis muscle. The glenoid cavity is the shallow socket at the lateral angle "
        "that articulates with the head of the humerus. The superior angle is the upper medial corner; the inferior "
        "angle is the lowest point of the scapula. The fossae are named supraspinous, infraspinous and subscapular; "
        "the muscles in them are the supraspinatus, infraspinatus and subscapularis.",
        ["https://openstax.org/books/anatomy-and-physiology-2e/pages/8-1-the-pectoral-girdle",
         "https://teachmeanatomy.info/upper-limb/bones/scapula/",
         "https://www.ncbi.nlm.nih.gov/books/NBK531475/",
         "https://www.kenhub.com/en/library/anatomy/scapula"],
        "lofi-3",
        "A&P, nursing, pre-med, PT and athletic-training students learning the scapula for a bone practical "
        "(acromion vs coracoid and the fossa vs muscle names are classic mix-ups), plus the shoulder hit's audience "
        "(fmt-types-54, Top 5 sports hardest on your shoulders, 123K views): a study sequel that turns those viewers "
        "into followers. They send it to their lab partner before the practical (help: a trick for each landmark "
        "and the hollow vs muscle trap), and the closing chart is a study sheet worth saving.",
        send=SEND, caption_first="Part 2 of the shoulders video that blew up: 9 shoulder blade landmarks for your "
                                 "practical 🦴"), "ACROMION VS CORACOID"),
    pair_title(study(
        "fmt-types-83", "knee_landmarks", 28, "Condyle", "Epicondyle",
        f"{CON} versus {EPI}. You'll never mix them up again.",
        "Condyle vs epicondyle: 7 knee bone landmarks in 6 steps you'll never mix up",
        "7 landmarks on your knee bones, in 6 steps.", [
            ty("condyles", "CONDYLE", ["Condyles", "the rounded knuckles"], "none",
               [f"[Condyles](kˈɑːndaɪlz). The two rounded knuckles at the end of your thigh bone.",
                f"{EPIS}. The bumps on their sides, just above, where ligaments attach.",
                "Trick: epi means upon. The epicondyle sits on the condyle."],
               K_CONDYLES) | {"label2": "EPICONDYLE"},
            ty("notch", "INTERCONDYLAR", ["Intercondylar", "notch: ACL, PCL"], "none",
               [f"{INTER} notch. The gap between the {CONS}, at the back.",
                "Your ACL and PCL live in this gap."], K_NOTCH),
            ty("plateau", "TIBIAL PLATEAU", ["Tibial plateau", "flat top of the shin"], "none",
               ["Tibial plateau. The flat top of your shin bone, where the thigh bone rests.",
                f"Exam trap: your tibia has {CONS} too. Their flat tops make the plateau."], K_PLATEAU),
            ty("tuberosity", "TIBIAL TUBEROSITY", ["Tibial tuberosity", "bump below kneecap"], "none",
               ["Tibial tuberosity. The bump just below your kneecap.",
                "The tendon from your kneecap anchors right here."], K_TUBEROSITY),
            ty("patella", "PATELLA", ["Patella", "largest sesamoid"], "none",
               [f"[Patella](pətˈɛlə). Your kneecap is a {SES} bone: it forms inside a tendon.",
                f"It's the largest {SES} bone in your body."], K_PATELLA),
            ty("fibula", "HEAD OF FIBULA", ["Head of fibula", "not in the knee joint"], "none",
               ["Head of the fibula. The knob on the outside, just below your knee.",
                "Exam trap: the fibula never touches the femur.",
                "So it's not part of the knee joint."], K_FIBULA),
        ], ["condyles", "notch", "tuberosity", "fibula"], "Which one did you always mix up?",
        "At the lower end of the femur, the medial and lateral condyles are the two large rounded articular "
        "prominences that articulate with the tibia (and the patella, in front). The medial and lateral epicondyles "
        "are bony prominences on the sides of the condyles, just above them, where the collateral ligaments attach "
        "(the medial collateral ligament to the medial epicondyle, the lateral collateral ligament to the lateral "
        "epicondyle). The prefix epi- (Greek) means upon or above. The intercondylar fossa (notch) is the deep gap "
        "between the condyles at the back of the femur; the anterior and posterior cruciate ligaments attach inside "
        "it. The upper end of the tibia also has medial and lateral condyles; their flat superior articular surfaces "
        "form the tibial plateau, on which the femoral condyles rest. The tibial tuberosity is the bump on the front "
        "of the upper tibia, below the patella, where the patellar ligament (often called the patellar tendon) "
        "attaches. The patella (kneecap) is a sesamoid bone that develops within the quadriceps tendon, and it is the "
        "largest sesamoid bone in the body. The head of the fibula is the knob at the fibula's upper end, on the "
        "lateral side just below the knee; the lateral (fibular) collateral ligament attaches to it. The fibula does "
        "not articulate with the femur and is not part of the knee joint (it joins the tibia at the separate proximal "
        "tibiofibular joint).",
        ["https://openstax.org/books/anatomy-and-physiology-2e/pages/8-4-bones-of-the-lower-limb",
         "https://teachmeanatomy.info/lower-limb/bones/femur/",
         "https://teachmeanatomy.info/lower-limb/bones/tibia/",
         "https://teachmeanatomy.info/lower-limb/joints/knee-joint/",
         "https://www.ncbi.nlm.nih.gov/books/NBK526100/"],
        "lofi-5",
        "A&P, nursing, pre-med, PT and athletic-training students learning the knee bones for a practical (condyle "
        "vs epicondyle, the tibia's own condyles and the fibula not being in the knee joint are classic exam traps), "
        "plus the knees hit's audience (fmt-types-55, Top 5 sports hardest on your knees, 572K views): a study "
        "sequel that turns those viewers into followers. They send it to their lab partner before the practical "
        "(help: a trick for each landmark and two traps), and the closing chart is a study sheet worth saving.",
        send=SEND, caption_first="From the knees video that blew up: the 7 knee bone landmarks for your practical "
                                 "🦵"), "CONDYLE VS EPICONDYLE"),
]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
