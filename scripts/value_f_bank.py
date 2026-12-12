"""Writes "Never Mix Them Up Again" #38 (fmt-types-93: Broca vs Wernicke, the brain's language areas plus the motor
and sensory strips) into banks/types/broca_wernicke.json. A value video from the Dec 10 push.

Model "brain", the LEFT hemisphere seen from its outer side (orient z = -90: the front is on the left of the screen).
Body coordinates (read in Blender Dec 11 under the studio lock): the left hemisphere is x > 0 (outer side x ~ 0.069),
front is -y, z up. Broca's area = the opercular and triangular parts of the inferior frontal gyrus (glow). Wernicke's
area = the back of the superior temporal gyrus: that gyrus is one mesh, so only the vertices within R of seed points
on its rear third are painted (an organ "region", as the hip bone's three bones in scripts/value_c_bank.py).
The primary auditory cortex (transverse temporal gyri) is hidden inside the lateral groove, so the outer temporal
parts turn see-through for that step.

    python scripts/value_f_bank.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_b_bank import PH, study as _study  # noqa: E402
from writer_bank import BANK, pt, ty  # noqa: E402

PH.update({38: "θˈɜːɾi ˈeɪt", 39: "θˈɜːɾi nˈaɪn"})
SEND = "Send this to your study group before the brain exam 📚"

PARTS = json.loads((BANK / "brain_parts.json").read_text())[0]["types"][0]["show"]["parts"]
OPER = "Opercular part of inferior frontal gyrus.l"
TRI = "Triangular part of inferior frontal gyrus.l"
STG = "Superior temporal gyrus (Lateral part).l"
MTG = "Middle temporal gyrus.l"
PRE, POST, TTG = "Precentral gyrus.l", "Postcentral gyrus.l", "Transverse temporal gyri.l"
FRAME = [[-0.07, -0.085, 1.52], [0.07, 0.1, 1.7]]
YELLOW, PURPLE, ORANGE, BLUE, GREEN = [1.0, 0.8, 0.0], [0.7, 0.1, 1.0], [1.0, 0.3, 0.0], [0.0, 0.5, 1.0], [0.0, 1.0, 0.25]
# seeds on the rear third of the superior temporal gyrus's outer face (body coordinates)
WERNICKE = [[0.0664, 0.0364, 1.643], [0.0666, 0.0295, 1.6377], [0.0674, 0.0269, 1.6202], [0.063, 0.0468, 1.635],
            [0.0641, 0.0448, 1.6386], [0.0668, 0.0288, 1.6225], [0.0645, 0.0400, 1.630]]
R_WERNICKE = 0.013


def study(*args, **kw):
    file, q = _study(*args, **kw)
    return file, {**q, "goal": "study", "value": True}


def glow(parts, color, start=0.5):
    return {"parts": parts, "color": color, "keys": [[0, 0.0], [start, 0.9]]}


def paint(seeds, rgb, r=R_WERNICKE, start=0.5):
    return {"parts": [STG], "seeds": [{"xyz": s} for s in seeds], "keys": [[0.0, 0.0], [start, r]],
            "dead": rgb, "soft": 0.003}


def show(orient, zoom, focus, pin, glows=(), regions=(), window=None, chart_t=0.0):
    organ = {"tissue": {p: "brain" for p in PARTS}}
    if glows:
        organ["glow"] = list(glows)
    if regions:
        organ["regions"] = list(regions)
    if window:
        organ["window"] = window
    return {"model": "brain", "parts": PARTS, "orient": orient, "frame": FRAME, "organ": organ,
            "zoom": zoom, "pin": pin, "focus": focus, "chart_t": chart_t}


LEFT = [0, 0, -90]
BROCA_SHOW = show(LEFT, 0.5, pt(TRI, [1.0, 0.5, 0.5]), pt(TRI, [1.0, 0.5, 0.5]), [glow([OPER, TRI], YELLOW)])
WERN_SHOW = show([0, 0, -85], 0.5, pt(STG, [1.0, 0.85, 0.5]), pt(STG, [1.0, 0.85, 0.5]), [],
                 [paint(WERNICKE, PURPLE)])
BOTH_SHOW = show([70, 0, -25], 0.7, pt(STG, [0.0, 0.5, 0.5]), pt(OPER, [1.0, 0.5, 0.5]), [glow([OPER, TRI], YELLOW)],
                 [paint(WERNICKE, PURPLE)])
PRE_SHOW = show([0, 0, -90], 0.55, pt(PRE, [1.0, 0.5, 0.6]), pt(PRE, [1.0, 0.4, 0.7]), [glow([PRE], ORANGE)])
POST_SHOW = show([0, 0, -90], 0.55, pt(POST, [1.0, 0.5, 0.6]), pt(POST, [1.0, 0.5, 0.7]),
                 [glow([PRE], ORANGE, 0.0), glow([POST], BLUE)])
AUD_SHOW = show([0, 0, -75], 0.5, pt(TTG, [0.8, 0.5, 0.5]), pt(TTG, [0.8, 0.5, 0.5]), [glow([TTG], GREEN)],
                [paint(WERNICKE, PURPLE, start=0.0)], {"parts": [STG, MTG], "keys": [[0, 1.0], [0.8, 0.15]]})

BR, WE = "[Broca](bɹˈoʊkə)", "[Wernicke](vˈɛɹnɪki)"
PRC, POC = "[Precentral](pɹiːsˈɛntɹəl)", "[Postcentral](poʊstsˈɛntɹəl)"
GY = "[gyrus](dʒˈaɪɹəs)"

BW = study(
    "fmt-types-93", "broca_wernicke", 38, "Broca", "Wernicke",
    f"{BR} versus {WE}. You'll never mix them up again.",
    "Broca vs Wernicke: 6 brain parts you'll never mix up again",
    "2 language areas, 2 strips, 1 hearing area, 1 trap: 6 parts.", [
        ty("broca", "BROCA'S AREA", ["Broca", "frontal: speaking"], "none",
           [f"[Broca's](bɹˈoʊkəz) area. Lower left frontal lobe, in front of the motor strip.",
            "It builds your speech.",
            "Damage here, and words come out slow and broken.",
            f"Memory trick: {BR}, broken speech."], BROCA_SHOW),
        ty("wernicke", "WERNICKE'S AREA", ["Wernicke", "temporal: meaning"], "none",
           [f"[Wernicke's](vˈɛɹnɪkiz) area. Left temporal lobe, toward the back.",
            "It understands language.",
            "Damage here, and speech flows but makes little sense.",
            f"Memory trick: {WE}, word salad."], WERN_SHOW),
        ty("trap", "EXAM TRAP", ["Both on the left", "in most people"], "none",
           ["Exam trap: in most people, both are on the left side."], BOTH_SHOW),
        ty("precentral", "PRECENTRAL", ["Precentral", "motor: sends out"], "none",
           [f"{PRC} {GY}. The strip in front of the central groove.",
            "It sends movement out."], PRE_SHOW),
        ty("postcentral", "POSTCENTRAL", ["Postcentral", "touch: takes in"], "none",
           [f"{POC} {GY}. The strip just behind it.", "It takes touch in.", "Memory trick: pre moves, post feels."], POST_SHOW),
        ty("auditory", "PRIMARY AUDITORY", ["Auditory cortex", "next to Wernicke"], "none",
           ["Primary auditory cortex. On top of the temporal lobe, in the side groove,",
            f"next to [Wernicke's](vˈɛɹnɪkiz) area.",
            "This is where sound first reaches the [cortex](kˈɔːɹtɛks)."], AUD_SHOW),
    ], ["broca", "wernicke", "precentral", "postcentral"], "Which one did you always mix up?",
    "Language is handled mainly by the left hemisphere in most people. Broca's area (the inferior frontal gyrus, "
    "pars opercularis and pars triangularis, in the left frontal lobe) is needed to produce speech; damage causes a "
    "non-fluent aphasia with slow, effortful, broken speech. Wernicke's area (the posterior part of the superior "
    "temporal gyrus, in the left temporal lobe) is needed to understand language; damage causes a fluent aphasia, "
    "with speech that flows but makes little sense. The precentral gyrus is the primary motor cortex, just in front "
    "of the central sulcus; the postcentral gyrus, just behind it, is the primary somatosensory cortex (touch). The "
    "primary auditory cortex lies in the transverse temporal gyri on the upper surface of the temporal lobe, next to "
    "Wernicke's area. Exam trap: in most people both language areas are in the left hemisphere only. In this video "
    "the 3D model is the left hemisphere; Wernicke's area is marked on the back of the superior temporal gyrus.",
    ["https://openstax.org/books/anatomy-and-physiology-2e/pages/14-2-central-processing",
     "https://www.ncbi.nlm.nih.gov/books/NBK430805/", "https://www.ncbi.nlm.nih.gov/books/NBK436020/",
     "https://www.ncbi.nlm.nih.gov/books/NBK554439/"],
    "lofi-3",
    "A&P, nursing, pre-med and speech-pathology students, and every AP Psychology and intro-psych student, before the "
    "brain exam, where Broca vs Wernicke is a guaranteed question. They send it to their study group (help: both areas "
    "lit one after another on a real 3D brain, a memory trick for each, and the closing chart is a study sheet worth "
    "saving).",
    send=SEND, hook_title="BROCA VS WERNICKE", grid_title="BROCA VS WERNICKE",
    question="Broca vs Wernicke. Which one did you always mix up?",
    caption_first="Broca vs Wernicke, with the motor and sensory strips, for your brain exam 🧠")

BW = (BW[0], {**BW[1], "caption_clear": True})  # Dec 12: the subject ends 50 px above the caption band (anatomy/types.py clear_spec)

if __name__ == "__main__":
    file, q = BW
    path = BANK / f"{file}.json"
    path.write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
