"""Writes the third Dec 7 batch of the "Never Mix Them Up Again" study series (#20-#22, fmt-types-73 to 75) into
banks/types/. Same mold and helpers as scripts/study_b_bank.py (the confusing pair as the big title from frame 0,
"<X> versus <Y>. You'll never mix them up again.", each term on the 3D body with a memory trick and the exam trap,
the closing chart as a study sheet, a save line and the series follow reason before the send line).

    python scripts/study_c_bank.py

fmt-types-73 (#20): semitendinosus vs semimembranosus, 9 thigh muscle terms (hamstrings, quads, the goose's foot).
fmt-types-74 (#21): cerebrum vs cerebellum, the brain's big parts and the four lobes.
fmt-types-75 (#22): atrium vs ventricle, the heart's chambers, sides and valves.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_b_bank import CHAMBERS, HEART, study  # noqa: E402
from study_b_bank import PH  # noqa: E402
from writer_bank import BANK, pt, ty  # noqa: E402

PH.update({21: "twˈɛnti wˈʌn", 22: "twˈɛnti tˈuː", 23: "twˈɛnti θɹˈiː"})
PARTS = json.loads((BANK.parent.parent / "assets" / "models" / "parts.json").read_text())

# --- fmt-types-73: 9 thigh muscle terms (model "hamstring" for the back of the thigh, "thigh" for the front) -------------
LBF, SBF = "Long head of biceps femoris muscle.r", "Short head of biceps femoris muscle.r"
ST, SM = "Semitendinosus muscle.r", "Semimembranosus muscle.r"
GAS = ["Lateral head of gastrocnemius muscle.r", "Medial head of gastrocnemius muscle.r"]
HAMS = [LBF, SBF, ST, SM]
BACK = ["Hip bone.r", "Femur.r", "Tibia.r", "Fibula.r", "Patella.r"] + HAMS + GAS
BACK_FRAME = [[-0.16, -0.06, 0.4], [0.0, 0.1, 0.92]]  # fmt-diagnose-11's hamstring framing


def back(lit, pin_part, at=(0.5, 1.0, 0.6), orient=(0, 0, 180), zoom=0.62, ghost=None):
    """The back of the right thigh (the camera behind it), the lit hamstring(s) glowing, the rest see-through."""
    return {"model": "hamstring", "parts": BACK, "orient": list(orient), "frame": BACK_FRAME, "lit": list(lit),
            "ghost": [p for p in (ghost if ghost is not None else HAMS + GAS) if p not in lit],
            "pin": pt(pin_part, list(at)), "zoom": zoom, "chart_t": 0.0}


RF, VL, VM = "Rectus femoris muscle.r", "Vastus lateralis muscle.r", "Vastus medialis muscle.r"
SAR, GRA, TST = "Sartorius muscle.r", "Gracilis muscle.r", "Semitendinosus muscle.r"
FRONT = ["Hip bone.r", "Femur.r", "Patella.r", "Tibia.r", "Fibula.r", RF, VL, VM, SAR, GRA, TST,
         "Adductor longus.r"]
THIGH_FRAME = [[-0.15, -0.06, 0.55], [0.0, 0.09, 1.02]]  # the groin and quad shots' framing (fmt-types-22, 34)


def front(lit, pin_part, at, orient=(0, 0, 20), zoom=0.55, frame=THIGH_FRAME):
    return {"model": "thigh", "parts": FRONT, "orient": list(orient), "frame": frame, "lit": list(lit),
            "ghost": [p for p in (RF, VL, VM, SAR, GRA, TST, "Adductor longus.r") if p not in lit],
            "pin": pt(pin_part, list(at)), "zoom": zoom, "chart_t": 0.0}


SEMI_T = back([ST], ST, (0.5, 1.0, 0.45), (0, 0, 160))
SEMI_M = back([SM], SM, (0.5, 1.0, 0.55), (0, 0, 160))
BICEPS = back([LBF, SBF], LBF, (0.5, 1.0, 0.6), (0, 0, 200))
ALL_HAMS = back(HAMS, LBF, (0.5, 1.0, 0.6), (0, 0, 180), zoom=0.85)
QUADS = front([RF, VL, VM], RF, (0.5, 0.0, 0.6), zoom=0.85)
RECTUS = front([RF], RF, (0.5, 0.0, 0.75))
LATERALIS = front([VL], VL, (0.3, 0.0, 0.5), (0, 0, 60))
MEDIALIS = front([VM], VM, (0.6, 0.0, 0.25), (0, 0, -30))
KNEE_IN = [[-0.12, -0.05, 0.42], [0.0, 0.08, 0.62]]  # the inside of the right knee
GOOSE = front([SAR, GRA, TST], GRA, (0.5, 0.5, 0.05), (0, 0, -80), zoom=0.5, frame=KNEE_IN)

STN, SMN = "[Semitendinosus](sˌɛmitˌɛndɪnˈoʊsʌs)", "[Semimembranosus](sˌɛmimˌɛmbɹənˈoʊsəs)"
BFN = "[Biceps femoris](bˈaɪsɛps fˈɛmɚɹɪs)"
RFN, VLN, VMN = ("[Rectus femoris](ɹˈɛktəs fˈɛmɚɹɪs)", "[Vastus lateralis](vˈæstəs lˌætɚɹˈeɪlɪs)",
                 "[Vastus medialis](vˈæstəs mˌiːdiˈælɪs)")
SARN, GRAN = "[sartorius](sɑːɹtˈɔːɹiəs)", "[gracilis](ɡɹˈæsɪlɪs)"
STL = "[semitendinosus](sˌɛmitˌɛndɪnˈoʊsʌs)"


def glow(lit):
    """Organ tissue ignores "lit", so the named part glows warm yellow instead (as the adrenal glands do in #18)."""
    return [{"parts": list(lit), "color": [1.0, 0.78, 0.22], "keys": [[0, 0.0], [0.5, 1.4]]}]


# --- fmt-types-74: cerebrum vs cerebellum (model "brain", in brain-tissue colour; the right side faces the camera) ---
BRAIN = PARTS["brain"]
CEREBELLUM = [p for p in BRAIN if any(k in p for k in (
    "quadrangular", "Biventral", "Central lobule", "Culmen", "Declive", "Flocculus", "vermis", "Gracile",
    "semilunar", "Lingula", "Tonsil of cerebellum"))]
STEM = [p for p in BRAIN if p.startswith(("Midbrain", "Pons", "Medulla"))]
FRONTAL = [p for p in BRAIN if p.startswith(("Superior frontal", "Middle frontal", "Opercular part", "Triangular part",
                                             "Orbital", "Straight gyrus", "Precentral", "Transverse frontopolar"))]
PARIETAL = [p for p in BRAIN if p.startswith(("Postcentral", "Superior parietal", "Supramarginal", "Angular",
                                              "Precuneus"))]
TEMPORAL = [p for p in BRAIN if p.startswith(("Superior temporal", "Middle temporal", "Inferior temporal",
                                              "Temporal pole", "Transverse temporal"))]
OCCIPITAL = [p for p in BRAIN if p.startswith(("Occipital pole", "Superior occipital", "Lateral occipital gyrus",
                                               "Inferior occipital", "Cuneus", "Lingual"))]
DEEP = [p for p in BRAIN if p.startswith(("Thalamus", "Hypothalamus", "Hippocampus", "Amygdaloid", "Caudate",
                                          "Putamen", "Fornix", "Corpus callosum", "Adenohypophysis", "Neurohypophysis",
                                          "Optic chiasm", "Superior colliculus", "Inferior colliculus"))]
CEREBRUM = [p for p in BRAIN if p not in CEREBELLUM + STEM + DEEP]
BRAIN_FRAME = [[-0.07, -0.085, 1.52], [0.07, 0.1, 1.7]]  # fmt-types-16's brain framing
LEFT_HALF = [p for p in BRAIN if not p.endswith(".r")]  # the right half taken away: the cut face shows the middle


def brain(lit, pin_part, at, orient=(0, 0, 90), zoom=0.6, parts=None, **extra):
    shown = parts or BRAIN
    return {"model": "brain", "parts": shown, "orient": list(orient), "frame": BRAIN_FRAME, "lit": list(lit),
            "organ": {"tissue": {p: "brain" for p in shown}, "glow": glow(lit)}, "pin": pt(pin_part, list(at)),
            "zoom": zoom,
            "chart_t": 0.0, **extra}


CEREBRUM_SHOW = brain(CEREBRUM, "Superior parietal lobule.r", (0.5, 0.5, 1.0), zoom=0.75)
CEREBELLUM_SHOW = brain(CEREBELLUM, "Posterior quadrangular lobule.r", (0.5, 1.0, 0.5), (0, 0, 125), zoom=0.55)
FRONTAL_SHOW = brain(FRONTAL, "Middle frontal gyrus.r", (0.5, 0.2, 0.7), (0, 0, 70))
PARIETAL_SHOW = brain(PARIETAL, "Superior parietal lobule.r", (0.5, 0.5, 0.9), (0, 0, 100))
TEMPORAL_SHOW = brain(TEMPORAL, "Middle temporal gyrus.r", (0.2, 0.5, 0.5), (0, 0, 90))
OCCIPITAL_SHOW = brain(OCCIPITAL, "Occipital pole.r", (0.3, 1.0, 0.5), (0, 0, 140), zoom=0.6)
STEM_SHOW = brain([p for p in STEM if p.endswith(".l")], "Pons.l", (1.0, 0.3, 0.5), (0, 0, -90), zoom=0.55, parts=LEFT_HALF)
CB = "[Cerebellum](sɛɹɪbˈɛləm)"
CR = "[Cerebrum](səɹˈiːbɹəm)"
CRL = "[cerebrum](səɹˈiːbɹəm)"
PAR, OCC = "[Parietal](pəɹˈaɪɪɾəl)", "[Occipital](ɑːksˈɪpɪɾəl)"
MED = "[medulla](mɪdˈʌlə)"


# --- fmt-types-75: atrium vs ventricle (model "heart_vessels", the beating heart of fmt-types-65/66) --------------
HEART_PARTS = CHAMBERS + ["Ascending aorta", "Aortic arch", "Pulmonary trunk", "Superior vena cava",
                          "Inferior vena cava (thoracic part)"]
VESSEL_TISSUE = {"Ascending aorta": "aorta", "Aortic arch": "aorta", "Pulmonary trunk": "vein",
                 "Superior vena cava": "vein", "Inferior vena cava (thoracic part)": "vein"}
HEART_FRAME = [[-0.05, -0.085, 1.17], [0.085, 0.04, 1.40]]  # fmt-types-65's framing


def heart(lit, pin, orient=(0, 0, -25), zoom=0.85, **extra):
    return {"model": "heart_vessels", "parts": HEART_PARTS, "orient": list(orient), "frame": HEART_FRAME,
            "smooth": CHAMBERS, "lit": list(lit),
            "organ": {"tissue": {**{c: "myocardium" for c in CHAMBERS}, **VESSEL_TISSUE},
                      "alpha": {v: 0.5 for v in VESSEL_TISSUE}, "heart": HEART, "glow": glow(lit)},
            "pin": pin, "focus": {"xyz": [0.02, -0.03, 1.29]}, "zoom": zoom, "chart_t": 0.0, **extra}


RA, RV, LA, LV = CHAMBERS
ATRIA = heart([RA, LA], pt(RA, [0.3, 0.0, 0.6]), (0, 0, 40))
VENTRICLES = heart([RV, LV], pt(RV, [0.5, 0.0, 0.4]))
RIGHT = heart([RA, RV], pt(RV, [0.4, 0.0, 0.5]), (0, 0, 20))
LEFT = heart([LA, LV], pt(LV, [0.7, 0.3, 0.4]), (0, 0, -70))
THICK = heart([LV], pt(LV, [0.6, 0.0, 0.4]), (0, 0, -45), zoom=0.7)
FACING = heart([LV], pt(LV, [0.7, 0.0, 0.4]), (0, 0, 0))
VALVES = heart([RA, RV], pt(RV, [0.3, 0.3, 0.9]), (0, 0, 20), zoom=0.7)
AT, ATS = "[Atrium](ˈeɪtɹiəm)", "[Atria](ˈeɪtɹiə)"
VT, VTS = "[Ventricle](vˈɛntɹɪkəl)", "[Ventricles](vˈɛntɹɪkəlz)"
TRI, MIT = "[tricuspid](tɹaɪkˈʌspɪd)", "[mitral](mˈaɪtɹəl)"
BIC = "[bicuspid](baɪkˈʌspɪd)"


ITEMS = [
    study("fmt-types-73", "thigh_muscles", 20, "Semitendinosus", "Semimembranosus",
          f"{STN} versus {SMN.replace('[S', '[s', 1)}.",
          "Semitendinosus vs semimembranosus: 9 thigh muscle terms you'll never mix up again",
          "9 thigh muscle terms you'll never mix up again, back then front.", [
              ty("semit", "SEMITENDINOSUS", ["Semitendinosus", "TENdon: on top"], "none",
                 [f"{STN}. An inner hamstring, on the back of your thigh.",
                  "Its name means half tendon: a long, cord-like tendon, on top."], SEMI_T),
              ty("semim", "SEMIMEMBRANOSUS", ["Semimembr.", "MEMbrane: under"], "none",
                 [f"{SMN}. Half membrane: it starts as a flat sheet of tendon.",
                  "Exam trap: both are inner hamstrings. Tendon on top, membrane under it."], SEMI_M),
              ty("biceps", "BICEPS FEMORIS", ["Biceps femoris", "outer; 2 heads"], "none",
                 [f"{BFN}. The outer hamstring. Two heads, like a biceps.",
                  "It's the hamstring that's strained most often."], BICEPS),
              ty("hams", "HAMSTRINGS", ["Hamstrings", "back: bend the knee"], "none",
                 ["Hamstrings. Those three, on the back of your thigh.",
                  "They bend your knee and pull your thigh back."], ALL_HAMS),
              ty("quads", "QUADRICEPS", ["Quadriceps", "front: 4, straighten"], "none",
                 ["Quadriceps. Quad means four, on the front of your thigh.",
                  "They straighten your knee. The fourth one hides underneath."], QUADS),
              ty("rectus", "RECTUS FEMORIS", ["Rectus femoris", "the only one: hip too"], "none",
                 [f"{RFN}. Straight down the middle. Rectus means straight.",
                  "Exam trap: it's the only quad that crosses your hip.",
                  "So it lifts your thigh, too."], RECTUS),
              ty("lateralis", "VASTUS LATERALIS", ["Vastus lateralis", "outer, the biggest"], "none",
                 [f"{VLN}. On the outside: the biggest quad."], LATERALIS),
              ty("medialis", "VASTUS MEDIALIS", ["Vastus medialis", "the inner teardrop"], "none",
                 [f"{VMN}. On the inside: the teardrop just above your knee."], MEDIALIS),
              ty("goose", "GOOSE'S FOOT", ["Goose's foot", "Say Grace before Tea"], "none",
                 ["Goose's foot. Three tendons meet below the inside of your knee.",
                  f"Say Grace before Tea: {SARN}, {GRAN}, {STL}."], GOOSE),
          ], ["semit", "semim", "biceps", "rectus", "goose"], "Which one did you have backwards?",
          "Hamstrings (posterior thigh): semitendinosus, semimembranosus and biceps femoris (long and short heads). "
          "Semitendinosus and semimembranosus are the medial hamstrings; biceps femoris is the lateral hamstring. "
          "Semitendinosus lies superficial (posterior) to semimembranosus; it is named for its long, cord-like distal "
          "tendon (semi = half, tendinosus = tendinous). Semimembranosus is named for its flattened, membrane-like "
          "proximal tendon of origin, and lies deep to semitendinosus. Biceps femoris has two heads (long head from "
          "the ischial tuberosity, short head from the femur's linea aspera), like the biceps brachii; the biceps "
          "femoris (especially its long head) is the most commonly strained hamstring. The hamstrings flex the knee "
          "and extend the hip (the short head of biceps femoris crosses only the knee). Quadriceps femoris: four "
          "heads (quad = four): rectus femoris, vastus lateralis, vastus medialis and vastus intermedius (deep to "
          "rectus femoris); together they extend the knee. Rectus femoris (rectus = straight) runs down the middle of "
          "the thigh and is the only quadriceps muscle that crosses the hip, so it also flexes the hip. Vastus "
          "lateralis is the largest of the quadriceps. Vastus medialis forms the teardrop-shaped bulge above the "
          "medial side of the knee. Pes anserinus ('goose's foot'): the conjoined tendons of sartorius, gracilis and "
          "semitendinosus inserting on the anteromedial proximal tibia, just below the knee; mnemonic, from front to "
          "back, 'Say Grace before Tea' (sartorius, gracilis, semitendinosus).",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/11-6-appendicular-muscles-of-the-pelvic-girdle-and-lower-limbs",
           "https://teachmeanatomy.info/lower-limb/muscles/thigh/posterior-compartment-thigh/",
           "https://teachmeanatomy.info/lower-limb/muscles/thigh/anterior-compartment-thigh/",
           "https://www.ncbi.nlm.nih.gov/books/NBK534836/",
           "https://www.ncbi.nlm.nih.gov/books/NBK513273/"],
          "lofi-2",
          "A&P, PT, kinesiology, athletic-training and nursing students before a muscle practical "
          "(semitendinosus vs semimembranosus is the classic thigh swap, and rectus femoris crossing the hip is the "
          "usual trap), plus gym-goers who train quads and hamstrings. They send it to their lab partner before the "
          "muscle practical (help: a trick for each muscle and the trap), and the closing chart is a study sheet "
          "worth saving.",
          send="Send this to your lab partner before the muscle practical 📚"),
    study("fmt-types-74", "brain_parts", 21, "Cerebrum", "Cerebellum",
          f"{CR} versus {CB.replace('[C', '[c', 1)}. You'll never mix them up again.",
          "Cerebrum vs cerebellum: 7 brain parts you'll never mix up again",
          "7 parts of your brain, and what each one does.", [
              ty("cerebrum", "CEREBRUM", ["Cerebrum", "the big one: thinks"], "none",
                 [f"{CR}. The big, folded part on top, in two halves.",
                  "Thinking, memory, your senses and the movements you choose."], CEREBRUM_SHOW),
              ty("cerebellum", "THE CEREBELLUM", ["Cerebellum", "little brain: balance"], "none",
                 [f"The {CB.replace('[C', '[c', 1)}. Latin for little brain, tucked under the back.",
                  "It coordinates your movement and balance.",
                  "Exam trap: it doesn't start a movement. It makes it smooth and accurate."], CEREBELLUM_SHOW),
              ty("frontal", "FRONTAL LOBE", ["Frontal", "plans; moves you"], "none",
                 ["Frontal lobe. Behind your forehead: planning, decisions and personality.",
                  "Its back edge sends the commands for the movements you choose."], FRONTAL_SHOW),
              ty("parietal", "PARIETAL LOBE", ["Parietal", "touch"], "none",
                 [f"{PAR} lobe. On top, just behind it: touch, and where your body is."], PARIETAL_SHOW),
              ty("temporal", "TEMPORAL LOBE", ["Temporal", "hearing, memory"], "none",
                 ["Temporal lobe. By your temples and ears: hearing, and memory."], TEMPORAL_SHOW),
              ty("occipital", "OCCIPITAL LOBE", ["Occipital", "vision, at the back"], "none",
                 [f"{OCC} lobe. At the very back: vision.",
                  "Exam trap: the lobe that sees is the farthest from your eyes."], OCCIPITAL_SHOW),
              ty("stem", "BRAINSTEM", ["Brainstem", "breathing, heart rate"], "none",
                 ["Brainstem. Midbrain, pons and medulla, top to bottom.",
                  f"The {MED} helps control your breathing and heart rate."], STEM_SHOW),
          ], ["cerebrum", "cerebellum", "frontal", "occipital", "stem"], "Which one did you have backwards?",
          "The cerebrum is the largest part of the brain, the folded (convoluted) cerebral hemispheres on top, "
          "divided into left and right halves; it handles higher functions such as thought, memory, sensation and "
          "voluntary movement. The cerebellum ('little brain' in Latin) sits at the back of the head, below the "
          "occipital lobes; it coordinates movement, balance and posture, making movements smooth and accurate rather "
          "than initiating them (the motor cortex initiates voluntary movement). Frontal lobe: behind the forehead; "
          "executive functions (planning, decision-making), personality; its posterior part, the precentral gyrus, is "
          "the primary motor cortex, which sends the commands for voluntary movement. Parietal lobe: behind the frontal lobe "
          "(across the central sulcus), on top; the postcentral gyrus is the primary somatosensory cortex (touch, "
          "pain, temperature) and it handles body position (proprioception, spatial awareness). Temporal lobe: at the "
          "side, by the temples and ears; hearing (primary auditory cortex) and memory (the hippocampus lies in it). "
          "Occipital lobe: at the back; vision (primary visual cortex), the lobe farthest from the eyes. Brainstem: "
          "midbrain, pons and medulla oblongata from top to bottom; the medulla contains centers that help control "
          "breathing, heart rate and blood pressure.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/13-2-the-central-nervous-system",
           "https://www.ncbi.nlm.nih.gov/books/NBK526024/",
           "https://www.ncbi.nlm.nih.gov/books/NBK538507/",
           "https://www.ncbi.nlm.nih.gov/books/NBK544297/",
           "https://www.ncbi.nlm.nih.gov/books/NBK551589/"],
          "lofi-3",
          "Psychology, A&P, nursing, pre-med and neuroscience students (cerebrum vs cerebellum is the classic mix-up, "
          "and which lobe does what is on every intro exam). They send it to their study group before the brain exam "
          "(help: one picture and one job per part, plus the traps), and the closing chart is a study sheet worth "
          "saving.",
          send="Send this to your study group before the brain exam 📚"),
    study("fmt-types-75", "heart_chambers", 22, "Atrium", "Ventricle",
          f"{AT} versus {VT.replace('[V', '[v', 1)}. You'll never mix them up again.",
          "Atrium vs ventricle: 7 heart ideas you'll never mix up again",
          "7 ideas about your heart's 4 chambers.", [
              ty("atria", "ATRIA", ["Atria", "top: blood comes in"], "none",
                 [f"{ATS}. The two top chambers. Atrium means entrance hall.",
                  "Blood comes into your heart here."], ATRIA),
              ty("ventricles", "VENTRICLES", ["Ventricles", "bottom: pump out"], "none",
                 [f"{VTS}. The two bottom chambers, with much thicker walls.",
                  "They pump the blood out of your heart."], VENTRICLES),
              ty("right", "RIGHT SIDE", ["Right side", "to the lungs"], "none",
                 ["Right side. Blood that's low in oxygen comes in from your body,",
                  "and the right ventricle pumps it to your lungs."], RIGHT),
              ty("left", "LEFT SIDE", ["Left side", "to the body"], "none",
                 ["Left side. Blood that's rich in oxygen comes in from your lungs,",
                  "and the left ventricle pumps it out to your whole body."], LEFT),
              ty("thick", "LEFT VENTRICLE", ["Left ventricle", "the thickest wall"], "none",
                 ["Left ventricle. It has the thickest wall of all four.",
                  "Pumping to your whole body takes the most force."], THICK),
              ty("facing", "PATIENT'S LEFT", ["Patient's left", "on YOUR right"], "none",
                 ["Patient's left. Exam trap: left and right are the patient's.",
                  "Facing a heart, its left ventricle is on your right."], FACING),
              ty("valves", "VALVES", ["Valves", "LAB RAT"], "none",
                 ["Valves. A one-way valve sits between each atrium and its ventricle.",
                  f"LAB RAT: left atrium, {BIC}, also called {MIT}.",
                  f"And the right atrium, {TRI}."], VALVES),
          ], ["atria", "ventricles", "thick", "facing", "valves"], "Which one did you have backwards?",
          "The heart has four chambers: two atria (singular atrium, Latin for entrance hall/court) on top and two "
          "ventricles below. The atria receive blood returning to the heart; the ventricles pump blood out of the "
          "heart, and their walls are much thicker than the thin-walled atria. Right side: the right atrium receives "
          "oxygen-poor (deoxygenated) blood from the body via the superior and inferior venae cavae (and coronary "
          "sinus); the right ventricle pumps it through the pulmonary trunk to the lungs. Left side: the left atrium "
          "receives oxygen-rich blood from the lungs via the pulmonary veins; the left ventricle pumps it through the "
          "aorta to the whole body. The left ventricle has the thickest myocardium of the four chambers because it "
          "pumps against the higher pressure of the systemic circulation. In anatomy, left and right always mean the "
          "patient's (the body's own) left and right, so in a front view of the heart (or an anterior diagram) the "
          "left ventricle appears on the viewer's right. Atrioventricular valves: the tricuspid valve between the "
          "right atrium and right ventricle; the mitral (bicuspid) valve between the left atrium and left ventricle; "
          "the mnemonic LAB RAT: Left Atrium Bicuspid, Right Atrium Tricuspid.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/19-1-heart-anatomy",
           "https://www.ncbi.nlm.nih.gov/books/NBK470256/",
           "https://www.ncbi.nlm.nih.gov/books/NBK545260/",
           "https://teachmeanatomy.info/thorax/organs/heart/heart-valves/"],
          "lofi-4",
          "A&P, nursing, EMT, pre-med and high school biology students (atria vs ventricles, the two sides and the "
          "valves are on every heart exam, and the patient's-left trap catches everyone on a diagram). They send it "
          "to their study partner before the heart exam (help: the flow in order, the thickest wall, LAB RAT), and "
          "the closing chart is a study sheet worth saving.",
          send="Send this to your study partner before the heart exam 📚"),
]

for _file, _q in ITEMS[1:]:  # the brain and the heart come up in exams, not bone practicals
    _q["outro"][1] = _q["outro"][1].replace("for your practical", "for your exam")

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
