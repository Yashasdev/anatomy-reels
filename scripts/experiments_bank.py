"""Writes the Nov 28, 2026 experiment batch of "types" videos (fmt-types-17 to 22, docs/EXPERIMENTS.md) into
banks/types/. Many shots reuse show blocks that already rendered well in earlier videos (read from their banks, so
they stay identical), so edit this file and rerun it rather than the JSON.

    python scripts/experiments_bank.py

Two variables are tested, each item says which in its "experiment" field:
  A) title framing: "Every way you can hurt your X" (the ankle winner's words) on two flopped topics and a new one
  B) the ranked "Top 5" debate (the sports winner's format): our ranking, #1 kept out of the hook, "What's your #1?"
Every one copies what the winners do: the injury happening in the first frame (a break with chips, a tear, a snap
sound on frame 1), the big title from frame 0 (hook_title, the Types 14 size), a send line naming a person.
"""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "banks" / "types"
CREDIT = "3D model: Z-Anatomy / BodyParts3D (CC BY-SA 4.0)"
N1, N2, N3, N4, N5 = ("[#1](nˈʌmbɚ wˈʌn)", "[#2](nˈʌmbɚ tˈuː)", "[#3](nˈʌmbɚ θɹˈiː)", "[#4](nˈʌmbɚ fˈɔːɹ)",
                      "[#5](nˈʌmbɚ fˈaɪv)")
TEAR, TEARS = "[tear](tˈɛɹ)", "[tears](tˈɛɹz)"


def old(file: str, name: str) -> dict:
    """A type's show block from an earlier video, as it rendered there."""
    q = json.loads((BANK / f"{file}.json").read_text())[0]
    return copy.deepcopy(next(t["show"] for t in q["types"] if t["name"] == name))


def pt(part, at, **kw):
    return {"part": part, "at": at, **kw}


def jolts(times, drop=0.0035):
    """Keys for a short downward jolt at each time (an impact), as fmt-types-15 does."""
    keys = [[0, 0, 0, 0, 0, 0, 0]]
    for t in times:
        keys += [[t - 0.05, 0, 0, 0, 0, 0, 0], [t, 0, 0, 0, 0, 0, -drop], [t + 0.14, 0, 0, 0, 0, 0, 0]]
    return keys


FOREARM = old("common", "wrist")["parts"]  # the radius, ulna and the whole hand
HAND = [p for p in FOREARM if p not in ("Radius.r", "Ulna.r")]
LEG = old("ankle", "rolled")["parts"]  # the tibia, fibula and the whole foot
FOOT = old("ankle", "rolled")["moves"][0]["parts"]
CHEST = json.loads((ROOT / "assets" / "models" / "parts.json").read_text())["chest"]
BFL, BFS = "Long head of biceps femoris muscle.r", "Short head of biceps femoris muscle.r"
ST, SM = "Semitendinosus muscle.r", "Semimembranosus muscle.r"
THIGH_FRAME = [[-0.16, -0.06, 0.40], [0.0, 0.10, 0.92]]  # the Diagnose hamstring shots' framing


def jagged(at, normal, gap=0.004, chips=22, amp=0.0024, seed=4, delay=0.05, groups=None):
    """A break drawn the way the fracture video breaks its femur (types_scene.py's breaks block)."""
    t = {"at": at, "normal": normal, "jagged": amp, "seed": seed, "gap": gap, "delay": delay, "chips": chips}
    return t | ({"groups": groups} if groups else {})


# --- new shots ------------------------------------------------------------------------------------------------
KNEECAP = {"model": "knee", "parts": ["Femur.r", "Tibia.r", "Fibula.r", "Patella.r"], "orient": [0, 0, 20],
           "frame": [[-0.14, -0.02, 0.32], [-0.03, 0.07, 0.57]],
           "tears": [{"part": "Patella.r", **jagged({"xyz": [-0.0845, -0.0073, 0.4443]}, [0, 0.25, 1], 0.004, 18, seed=7)}],
           "lit": ["Patella.r"], "hurt": ["Patella.r"], "pin": pt("Patella.r", [0.5, 0.0, 0.5]), "zoom": 0.45,
           "chart_t": 1.0}

IMPINGE = old("sports", "swim")  # the supraspinatus seen from above, now with the arm lifting again and again
IMPINGE["moves"] = [{"parts": ["Humerus.r"], "pivot": {"fit": "Humerus.r", "at": [0.9, 0.5, 0.92], "r": 0.02},
                     "keys": [[0, 0, 0, 0], [0.5, 0, 70, 0], [1.0, 0, 15, 0], [1.5, 0, 70, 0], [2.0, 0, 15, 0],
                              [2.5, 0, 70, 0], [3.2, 0, 25, 0]]}]
IMPINGE["pulse"] = 1.2
IMPINGE["chart_t"] = 0.5

CHAUFFEUR = {"model": "forearm", "parts": FOREARM, "orient": [0, 0, 60], "frame": [[-0.335, -0.1, 0.7], [-0.2, 0.065, 1.0]],
             "tears": [{"part": "Radius.r", **jagged({"xyz": [-0.276, 0.0, 0.868]}, [-0.7, 0, -0.7], 0.0035, 16, 0.0018, 9)}],
             "lit": ["Radius.r"], "hurt": ["Radius.r"], "pin": pt("Radius.r", [0.0, 0.5, 0.0]), "zoom": 0.4, "chart_t": 1.0}

BUCKLE = {"model": "forearm", "parts": FOREARM, "orient": [0, 0, 60], "frame": [[-0.335, -0.1, 0.7], [-0.2, 0.065, 1.0]],
          "moves": [{"parts": FOREARM, "pivot": pt("Radius.r", [0.5, 0.5, 0.5], snap=False), "keys": jolts([0.1, 0.5, 0.9])}],
          "cracks": [{"part": "Radius.r", "from": pt("Radius.r", [0.0, 0.7, 0.24]), "to": pt("Radius.r", [0.6, 0.0, 0.2]),
                      "steps": [0.1, 0.5, 0.9], "width": 0.0024, "jag": 0.0006, "seed": 5}],
          "impacts": [0.1, 0.5, 0.9], "lit": ["Radius.r"], "pin": pt("Radius.r", [0.1, 0.2, 0.2]),
          "zoom": 0.4, "chart_t": 1.5}

HAMATE = {"model": "forearm", "parts": FOREARM, "orient": [0, 0, -55], "frame": [[-0.31, -0.1, 0.72], [-0.2, 0.03, 0.92]],
          "tears": [{"part": "Hamate bone.r", **jagged({"xyz": [-0.252, -0.025, 0.841]}, [0, -1, 0], 0.003, 14, 0.0012, 3)}],
          "lit": ["Hamate bone.r"], "hurt": ["Hamate bone.r"], "pin": pt("Hamate bone.r", [0.5, 0.0, 0.5]), "zoom": 0.35,
          "chart_t": 1.0}

TAILBONE = {"model": "pelvis", "orient": [0, 0, 150], "frame": [[-0.135, -0.056, 0.797], [0.135, 0.087, 1.012]],
            "tears": [{"part": "Coccyx", **jagged({"xyz": [0.0, 0.077, 0.846]}, [0, 0.55, 0.83], 0.004, 14, 0.0018, 6)}],
            "lit": ["Coccyx"], "hurt": ["Coccyx"], "pin": pt("Coccyx", [0.5, 0.5, 0.2]), "zoom": 0.3, "chart_t": 1.0}

RIB = {"model": "chest", "parts": CHEST, "orient": [0, 0, 70],
       "tears": [{"part": "Fifth rib.r", **jagged(pt("Fifth rib.r", [0.0, 0.45, 0.4]), [0, 1, 0.3], 0.004, 18, seed=8)}],
       "lit": ["Fifth rib.r"], "hurt": ["Fifth rib.r"], "pin": pt("Fifth rib.r", [0.0, 0.45, 0.4]), "zoom": 0.42,
       "chart_t": 1.0}

PELVIS = {"model": "pelvis", "orient": [0, 0, 20], "frame": [[-0.135, -0.056, 0.797], [0.135, 0.087, 1.012]],
          "tears": [{"part": "Hip bone.r", **jagged({"xyz": [-0.045, -0.04, 0.83]}, [1, 0, 0], 0.005, 22, seed=2)}],
          "lit": ["Hip bone.r"], "hurt": ["Hip bone.r"], "pin": {"xyz": [-0.045, -0.045, 0.83]}, "zoom": 0.5, "chart_t": 1.0}

FEMUR = {"model": "thigh", "parts": ["Hip bone.r", "Femur.r"], "orient": [0, 0, 25],
         "frame": [[-0.16, -0.06, 0.42], [0.0, 0.09, 1.02]],
         "moves": [{"parts": [], "pivot": pt("Femur.r", [0.5, 0.5, 0.5]),
                    "keys": [[0, 0, 0, 0], [0.15, 0, 10, -6], [1.8, 0, 10, -6]]}],
         "tears": [{"part": "Femur.r", **jagged(pt("Femur.r", [0.5, 0.5, 0.5]), [0.2, 0.3, 1], 0.005, 24, seed=11,
                                              groups=[1, 0])}],
         "lit": ["Femur.r"], "hurt": ["Femur.r"], "pin": pt("Femur.r", [0.5, 0.2, 0.5]), "zoom": 0.45, "chart_t": 1.0}

AVULSION = {"model": "hamstring", "parts": ["Hip bone.r", "Femur.r", "Tibia.r", "Fibula.r", BFL, BFS, ST, SM],
            "orient": [0, 0, 180], "frame": THIGH_FRAME,
            "moves": [{"parts": [BFL, ST, SM], "pivot": {"xyz": [-0.07, 0.05, 0.8]},
                       "keys": [[0, 0, 0, 0], [0.15, 0, 0, 0, 0, 0.004, -0.03], [1.6, 0, 0, 0, 0, 0.004, -0.03],
                                [2.6, 0, 0, 0, 0, 0.002, -0.022]]}],
            "lit": [BFL, ST, SM], "hurt": [BFL, ST, SM], "ghost": [BFS], "pin": pt("Hip bone.r", [0.6, 0.8, 0.0]),
            "focus": {"xyz": [-0.065, 0.06, 0.78]}, "zoom": 0.5, "chart_t": 1.0}

LISFRANC = {"model": "leg", "parts": [p for p in LEG if p not in ("Tibia.r", "Fibula.r")], "orient": [55, 0, 0],
            "frame": [[-0.14, -0.09, 0.0], [-0.05, 0.02, 0.08]],
            "moves": [{"parts": ["Medial cuneiform bone.r", "First metatarsal bone.r", "Proximal phalanx of first finger of foot.r",
                                 "Distal phalanx of first finger of foot.r"], "pivot": {"xyz": [-0.07, -0.02, 0.05]},
                       "keys": [[0, 0, 0, 0], [0.15, 0, 0, 0, 0.006, 0, 0], [1.6, 0, 0, 0, 0.006, 0, 0],
                                [2.6, 0, 0, 0, 0.0045, 0, 0]]}],
            "bands": [{"name": "Lisfranc ligament", "from": pt("Medial cuneiform bone.r", [0.0, 0.2, 0.9]),
                       "to": pt("Second metatarsal bone.r", [1.0, 0.95, 0.9]), "width": 0.012, "thick": 0.0045}],
            "tears": [{"part": "Lisfranc ligament", "at": pt("Lisfranc ligament", [0.5, 0.5, 0.5]), "normal": [1, 0, 0],
                       "groups": [1, 0], "gap": 0.003, "delay": 0.1}],
            "lit": ["Lisfranc ligament", "Medial cuneiform bone.r", "Second metatarsal bone.r"], "hurt": ["Lisfranc ligament"], "pin": pt("Lisfranc ligament", [0.5, 0.5, 0.5]),
            "zoom": 0.45, "chart_t": 1.0}

UCL = old("sports", "pitch")  # two quick pitches, then the ligament gives way at 1.3 s (it was 6.6 s in Types 14)
UCL["moves"][0]["keys"] = [[0, -70, 0, 0], [0.45, -105, 0, -30], [0.8, -40, 0, -5], [1.3, -108, 0, -38],
                           [2.8, -108, 0, -38], [3.8, -80, 0, -20]]
UCL["tears"][0]["delay"] = 1.3
UCL["chart_t"] = 2.0

SHIN = {"model": "leg", "parts": ["Tibia.r", "Fibula.r", "Talus.r"], "orient": [0, 0, -40],
        "moves": [{"parts": ["Tibia.r", "Fibula.r", "Talus.r"], "pivot": pt("Tibia.r", [0.5, 0.5, 0.5], snap=False),
                   "keys": jolts([0.1, 0.7, 1.3, 1.9, 2.5, 3.1])}],
        "impacts": [0.1, 0.7, 1.3, 1.9, 2.5, 3.1], "lit": ["Tibia.r"], "hurt": ["Tibia.r"], "pulse": 1.2,
        "pin": pt("Tibia.r", [1.0, 0.3, 0.35]), "focus": pt("Tibia.r", [0.8, 0.4, 0.35]), "zoom": 0.6, "chart_t": 1.0}

GROIN = {"model": "thigh", "parts": ["Hip bone.r", "Femur.r", "Adductor longus.r", "Gracilis muscle.r"],
         "orient": [0, 0, -35], "frame": [[-0.15, -0.06, 0.55], [0.0, 0.09, 1.02]], "ghost": ["Gracilis muscle.r"],
         "tears": [{"part": "Adductor longus.r", "at": pt("Adductor longus.r", [0.6, 0.3, 0.75]), "normal": [0.26, 0, 0.97],
                    "gap": 0.005, "delay": 0.1}],
         "lit": ["Adductor longus.r"], "hurt": ["Adductor longus.r"], "pin": pt("Adductor longus.r", [0.6, 0.2, 0.75]),
         "zoom": 0.5, "chart_t": 1.0}

STRAIN = {"model": "hamstring", "parts": ["Hip bone.r", "Femur.r", "Tibia.r", "Fibula.r", BFL, BFS, ST, SM],
          "orient": [0, 0, 190], "frame": THIGH_FRAME,
          "tears": [{"part": BFL, "at": pt(BFL, [0.5, 0.6, 0.55]), "normal": [0.15, 0, 1], "gap": 0.005, "delay": 0.1}],
          "lit": [BFL], "hurt": [BFL], "ghost": [BFS, ST, SM], "pin": pt(BFL, [0.5, 1.0, 0.55]), "zoom": 0.55,
          "chart_t": 1.0}


# --- the six videos --------------------------------------------------------------------------------------------
def every(id_, file, part, verb, hook2, types, flash, outro, send, why, sources, tags, music, experiment, who):
    title = f"Every way you can {verb} your {part}"
    return file, {
        "id": id_, "scene": "parts", "for": who, "experiment": experiment, "hold": True,
        "title": f"{title}: the {len(types)} big ones",
        "question": f"{len(types)} ways people {verb} their {part}. Which one have you had?",
        "hook": f"{title}. {hook2}", "hook_title": title.upper(),
        "intro": f"Here are the {len(types)} big ones.",
        "flash": flash, "flash_seconds": 2.0, "flash_close": True, "flash_hit": "snap",
        "types": types, "outro": outro + [send.rstrip(" 🦵💪✋")],
        "grid_title": f"WAYS TO {verb.upper()} YOUR {part.upper()}",
        "why": why, "hashtags": tags, "sources": sources, "credit": CREDIT, "send": send, "music": music}


def top5(id_, file, title, types, flash, send, why, sources, tags, music, experiment, who, grid):
    return file, {
        "id": id_, "scene": "parts", "for": who, "experiment": experiment, "hold": True,
        "title": f"{title} (our ranking)", "question": "What would you put at #1?",
        "hook": f"{title}. {N1} isn't even close.", "hook_title": title.upper(),
        "intro": "Here's our ranking, from 5 to 1.",
        "flash": flash, "flash_seconds": 2.0, "flash_close": True, "flash_hit": "snap",
        "types": types, "outro": [f"What's *your* {N1}? Comment below.", send.rstrip(" 😤🏆🦴")],
        "grid_title": grid, "why": why, "hashtags": tags, "sources": sources, "credit": CREDIT, "send": send,
        "music": music}


def ty(name, label, chart, sound, lines, show):
    return {"name": name, "label": label, "chart": chart, "sound": sound, "lines": lines, "show": show}


A = "A: title framing"
B = "B: ranked Top 5 debate"
JUDGE = ("Instagram, at 1 day and 3 days old: % of the video watched first (the hits reached 29-36%, the flops 11-17%), "
         "then views, then shares per person reached.")
ITEMS = [
    every("fmt-types-17", "hurt_knee", "knee", "hurt", "You've probably had one.", [
        ty("acl", "ACL TEAR", ["ACL tear", "plant and twist"], "pop",
           [f"ACL {TEAR}. You plant your foot and twist,", f"and this ligament inside your knee can {TEAR}.",
            "Most happen with *nobody* touching you."], old("knee", "acl")),
        ty("meniscus", "MENISCUS TEAR", ["Meniscus tear", "twist under load"], "pop",
           [f"[Meniscus](mənˈɪskəs) {TEAR}. Two rubbery pads cushion your knee,",
            "and a hard twist with your weight on it can rip one."], old("knee", "meniscus")),
        ty("mcl", "MCL SPRAIN", ["MCL sprain", "hit from the outside"], "thud",
           ["MCL sprain. A hit to the outside of your knee",
            f"pushes it inward and stretches or {TEARS} the inside ligament."], old("knee", "mcl")),
        ty("broken", "BROKEN KNEECAP", ["Broken kneecap", "a fall onto it"], "snap",
           ["Broken kneecap. Fall hard onto a bent knee,", "and your kneecap can crack, sometimes into pieces."], KNEECAP),
        ty("dislocation", "SLIPPED KNEECAP", ["Slipped kneecap", "out of its groove"], "pop",
           ["Slipped kneecap. It slides out of its groove,", "almost always to the *outside*."],
           old("knee", "dislocation")),
        ty("jumpers", "JUMPER'S KNEE", ["Jumper's knee", "too much jumping"], "thud",
           ["Jumper's knee. Lots of jumping overloads the tendon", "just below your kneecap until it hurts."],
           old("knee", "jumpers")),
    ], ["broken", "acl", "dislocation", "meniscus"],
        ["Swelling, a pop, or a knee that gives way? Get it checked.", "Which one have *you* had?"],
        "Send this to the teammate who just tweaked their knee 🦵",
        "ACL tear: most ACL injuries (about 70%) happen without contact, from cutting, pivoting, sudden stops or bad "
        "landings; many people feel or hear a pop (AAOS OrthoInfo; AAFP 2010). Meniscus tear: the two C-shaped cartilage pads "
        "between the thigh and shin bones; in athletes usually a twist with the foot planted and the knee bent. MCL "
        "sprain: a blow to the outside of the knee stretches or tears the ligament on the inside. Kneecap (patella) "
        "fracture: usually a direct fall onto the knee or a blow to it; it can break into two or several pieces. "
        "Kneecap dislocation: the patella slips out of its groove on the femur, almost always toward the outside. "
        "Jumper's knee (patellar tendinitis): overuse of the tendon just below the kneecap, common in jumping sports. "
        "Swelling, a pop, or a knee that gives way: get it checked.",
        ["https://www.orthoinfo.org/en/diseases--conditions/anterior-cruciate-ligament-acl-injuries/",
         "https://www.orthoinfo.org/en/diseases--conditions/meniscus-tears/",
         "https://www.orthoinfo.org/en/diseases--conditions/collateral-ligament-injuries/",
         "https://www.orthoinfo.org/en/diseases--conditions/patellar-kneecap-fractures/",
         "https://www.orthoinfo.org/en/diseases--conditions/unstable-kneecap/",
         "https://www.orthoinfo.org/en/diseases--conditions/patellar-tendon-tear/",
         "https://www.ncbi.nlm.nih.gov/books/NBK532969/",
         "https://www.aafp.org/pubs/afp/issues/2010/1015/p917.html"],
        ["#kneeinjury", "#acl", "#sportsinjury", "#athlete", "#anatomy"], "ambient-4",
        {"variable": A, "compare_with": ["fmt-types-02 (5 knee injuries athletes get: a flop, 1.5-5K views, "
                                         "11-17% watched)", "fmt-types-10 (Every way you can hurt your ankle: 84K, 29%)"],
         "hypothesis": "Same topic and mostly the same shots as the flopped knee video; only the framing, the first "
                       "frame and the title change. If the ankle winner's 'Every way you can hurt your X' framing (plus "
                       "a break in frame 1 and the big title) is what won, watch-through rises from the flop's ~15% "
                       "toward the ankle's 29%.", "judge": JUDGE},
        "Anyone who plays a sport or has felt their knee pop: most people know someone with a bad knee. They send it "
        "to the teammate who just tweaked theirs, and the chart is their own knee history."),
    every("fmt-types-18", "hurt_shoulder", "shoulder", "hurt", "You might have had one.", [
        ty("dislocation", "DISLOCATION", ["Dislocation", "ball pops out"], "pop",
           ["Dislocation. The ball of your arm bone pops out of its socket,", "almost always out the *front*."],
           old("shoulder", "dislocation")),
        ty("collarbone", "COLLARBONE", ["Collarbone", "fall on the shoulder"], "snap",
           ["Collarbone. Fall onto your shoulder, and it can snap.", "It's one of the most common broken bones in adults."],
           old("common", "collarbone")),
        ty("separation", "SEPARATION", ["Separation", "fall on the shoulder"], "thud",
           ["Separation. Land on the point of your shoulder,",
            f"and the ligaments holding your collarbone stretch or {TEAR}."], old("shoulder", "separation")),
        ty("cuff", "ROTATOR CUFF", ["Rotator cuff tear", "wear, a fall, lifting"], "pop",
           [f"Rotator cuff {TEAR}. Four muscles hold the ball in its socket.", f"The tendon on top {TEARS} most often."],
           old("shoulder", "cuff")),
        ty("labrum", "LABRAL TEAR", ["Labral tear", "dislocation, throwing"], "pop",
           [f"Labral {TEAR}. The rim of cartilage around your socket rips,",
            "often from a dislocation or lots of throwing."], old("shoulder", "labrum")),
        ty("impinge", "IMPINGEMENT", ["Impingement", "arm overhead"], "thud",
           ["Impingement. Lift your arm overhead again and again,",
            "and the tendon on top gets pinched against the bone above it."], IMPINGE),
    ], ["collarbone", "dislocation", "cuff", "separation"],
        ["Popped out? Go to the ER. Pain that won't quit? Get it checked.", "Which one have *you* had?"],
        "Send this to your gym partner with the bad shoulder 💪",
        "Dislocation: the shoulder is the most commonly dislocated major joint, and 95-97% of dislocations are forward "
        "(anterior) (StatPearls); a dislocated shoulder is an emergency treated in the ER (AAOS OrthoInfo). Broken collarbone (clavicle): usually "
        "a fall onto the shoulder or an outstretched arm; about 2.6-5% of adult fractures. Separation: an injury to "
        "the acromioclavicular (AC) joint, where the collarbone meets the shoulder blade, usually from a fall onto "
        "the point of the shoulder; its ligaments stretch or tear. Rotator cuff tear: four muscles and their tendons "
        "keep the ball of the humerus in its socket; the supraspinatus tendon on top tears most often. Labral tear: "
        "the labrum is the rim of cartilage around the socket; tears come from dislocations, falls and repeated "
        "overhead throwing. Impingement: the rotator cuff tendon on top rubs or is pinched against the acromion as "
        "the arm is lifted, common in swimming, tennis, baseball and overhead work.",
        ["https://www.orthoinfo.org/en/diseases--conditions/dislocated-shoulder/",
         "https://www.ncbi.nlm.nih.gov/books/NBK459125/",
         "https://www.orthoinfo.org/en/diseases--conditions/clavicle-fracture-broken-collarbone/",
         "https://www.ncbi.nlm.nih.gov/books/NBK507892/",
         "https://www.orthoinfo.org/en/diseases--conditions/shoulder-separation/",
         "https://www.orthoinfo.org/en/diseases--conditions/rotator-cuff-tears/",
         "https://www.orthoinfo.org/en/diseases--conditions/slap-tears/",
         "https://www.orthoinfo.org/en/diseases--conditions/shoulder-impingementrotator-cuff-tendinitis/"],
        ["#shoulderinjury", "#rotatorcuff", "#sportsinjury", "#gym", "#anatomy"], "ambient-1",
        {"variable": A, "compare_with": ["fmt-types-04 (4 shoulder injuries athletes get: a flop, 1.5-5K views, "
                                         "11-17% watched)", "fmt-types-10 (Every way you can hurt your ankle: 84K, 29%)"],
         "hypothesis": "The flopped shoulder video's four shots plus two new ones (a collarbone snapping, impingement), "
                       "under the ankle winner's framing, a break in frame 1 and the big title. If the framing is what "
                       "won, watch-through rises from ~15% toward 29%.", "judge": JUDGE},
        "Lifters, swimmers, throwers and anyone with a shoulder that clicks. They send it to the gym partner with the "
        "bad shoulder, and comment which one they've had."),
    every("fmt-types-19", "break_wrist", "wrist", "break", "Some can hide on an X-ray.", [
        ty("colles", "COLLES'", ["Colles'", "tilts back"], "snap",
           ["[Colles'](kˈɑlɪs) fracture. Fall onto an outstretched hand,", "and the end of your forearm bone breaks",
            "and tilts toward the back of your hand."], old("causes", "colles")),
        ty("smith", "SMITH'S", ["Smith's", "tilts to the palm"], "snap",
           ["Smith's fracture. The reverse. Land on the back of your hand,",
            "and the broken end tilts toward your palm instead."], old("causes", "smith")),
        ty("scaphoid", "SCAPHOID", ["Scaphoid", "can hide on X-ray"], "snap",
           ["[Scaphoid](skˈæfɔɪd) fracture. Same fall, but a small wrist bone breaks.", "It can hide on the first X-ray.",
            "Pain at the base of your thumb after a fall? Get a second look."], old("causes", "scaphoid")),
        ty("chauffeur", "CHAUFFEUR'S", ["Chauffeur's", "the thumb-side tip"], "snap",
           ["Chauffeur's fracture. On the thumb side,", "the tip of your forearm bone snaps off.",
            "It's named for drivers hurt by old hand-cranked car engines."], CHAUFFEUR),
        ty("buckle", "BUCKLE (KIDS)", ["Buckle", "kids' soft bones"], "thud",
           ["Buckle fracture. Kids' bones are softer,", "so one side can squash and bulge instead of snapping."], BUCKLE),
        ty("hamate", "HAMATE HOOK", ["Hamate hook", "bat, club, racket"], "snap",
           ["Hamate hook. Golfers, batters and tennis players break this one:",
            "the handle presses on a tiny hook of bone in your palm."], HAMATE),
    ], ["colles", "scaphoid", "hamate", "smith"],
        ["Wrist swollen or bent after a fall? Get an X-ray.", "Which one have *you* had?"],
        "Send this to the friend who always breaks their fall with their hands ✋",
        "Colles fracture: a break of the end of the radius (the forearm bone on the thumb side) with the broken end "
        "tilted toward the back of the hand, usually from a fall onto an outstretched hand; distal radius fractures "
        "are among the most common fractures (AAOS OrthoInfo). Smith fracture: the reverse, the fragment tilted "
        "toward the palm, often from a fall onto a flexed wrist. Scaphoid fracture: the most commonly broken wrist "
        "(carpal) bone, from the same kind of fall; pain in the hollow at the base of the thumb; it may not show on "
        "the first X-ray, so a repeat X-ray or MRI is used when it's suspected. Chauffeur's fracture: a break of the "
        "radial styloid, the tip of the radius on the thumb side; named for early chauffeurs whose wrists were hurt "
        "when a car's hand crank kicked back (Radiopaedia). Buckle (torus) fracture: in children, whose bones are "
        "softer, one side of the bone compresses and bulges without breaking all the way through. Hook of hamate "
        "fracture: a hook-shaped part of a wrist bone on the little-finger side of the palm, broken when a golf club, "
        "bat or racket handle presses into it.",
        ["https://www.orthoinfo.org/en/diseases--conditions/distal-radius-fractures-broken-wrist/",
         "https://www.ncbi.nlm.nih.gov/books/NBK553071/",
         "https://www.orthoinfo.org/en/diseases--conditions/scaphoid-fracture-of-the-wrist/",
         "https://www.ncbi.nlm.nih.gov/books/NBK536989/",
         "https://radiopaedia.org/articles/chauffeur-fracture",
         "https://www.orthoinfo.org/en/diseases--conditions/hook-of-the-hamate-fracture-of-the-wrist/",
         "https://www.orthoinfo.org/en/diseases--conditions/distal-forearm-fractures-in-children/",
         "https://www.ncbi.nlm.nih.gov/books/NBK558950/"],
        ["#brokenwrist", "#fracture", "#anatomy", "#sportsinjury", "#xray"], "ambient-3",
        {"variable": A, "compare_with": ["fmt-types-01 (11 types of fracture: 1.1M, 34% watched)",
                                         "fmt-types-10 (Every way you can hurt your ankle: 84K, 29%)",
                                         "fmt-types-06 (7 bones people break all the time: a flop)"],
         "hypothesis": "A new topic in the winners' mold: bones breaking on screen like the fracture hit, under the "
                       "ankle's framing ('break' for 'hurt'). If both carry over, it lands near the winners' "
                       "29-34% watched, not the 'bones people break' flop.", "judge": JUDGE},
        "Skaters, snowboarders, goalies and anyone who has fallen on an outstretched hand. They send it to the friend "
        "who always catches themselves with their hands, and comment which one they've had."),
    top5("fmt-types-20", "top_painful", "Top 5 most painful bones to break", [
        ty("collar", "#5 COLLARBONE", ["#5 Collarbone", "every arm move"], "snap",
           [f"{N5}, the collarbone. It's the only bone", "that joins your arm to the rest of your skeleton,",
            "so moving your arm pulls on the break."], old("common", "collarbone")),
        ty("tailbone", "#4 TAILBONE", ["#4 Tailbone", "every time you sit"], "snap",
           [f"{N4}, the tailbone. It usually breaks when you fall back onto it,",
            "and then it hurts every time you sit down."], TAILBONE),
        ty("rib", "#3 RIB", ["#3 Rib", "every breath"], "snap",
           [f"{N3}, a rib. There's no cast for a broken rib,", "and it hurts with every breath, cough and laugh."], RIB),
        ty("pelvis", "#2 PELVIS", ["#2 Pelvis", "it can bleed"], "snap",
           [f"{N2}, the pelvis. A bad break here", "usually takes a huge force, like a car crash,",
            "and it can bleed enough to be life-threatening."], PELVIS),
        ty("femur", "#1 FEMUR", ["#1 Femur", "the strongest bone"], "snap",
           [f"{N1}, the femur. It's your thigh bone, the strongest bone you have.",
            "Breaking its shaft usually takes a huge force, like a car crash,",
            "and it can bleed up to a liter and a half into your thigh."], FEMUR),
    ], ["collar", "tailbone", "rib", "pelvis"], "Send this to the friend who's broken the most bones 🦴",
        "The order is our opinion; the facts are sourced. Collarbone (clavicle): the only bony connection between the "
        "arm and the trunk; pain gets worse with shoulder movement (AAOS OrthoInfo; StatPearls). Tailbone (coccyx): "
        "usually broken by a fall backward onto the buttocks; pain is typically worse when sitting (StatPearls). Rib: "
        "broken ribs aren't put in a cast or wrapped; they heal on their own over about six weeks, and pain with "
        "breathing, coughing and laughing is the main symptom (StatPearls). Pelvis: high-energy pelvic fractures, "
        "most often from car or motorcycle crashes, can cause severe, life-threatening bleeding (OrthoInfo). Femur: "
        "the longest and strongest bone in the body; breaking its shaft takes a great deal of force, most often a car "
        "crash (OrthoInfo), and a femoral shaft fracture can lose 1,000-1,500 mL of blood into the thigh (StatPearls; Merck Manual).",
        ["https://www.orthoinfo.org/en/diseases--conditions/clavicle-fracture-broken-collarbone/",
         "https://www.ncbi.nlm.nih.gov/books/NBK507892/",
         "https://www.ncbi.nlm.nih.gov/books/NBK563139/",
         "https://www.ncbi.nlm.nih.gov/books/NBK541020/",
         "https://www.orthoinfo.org/en/diseases--conditions/pelvic-fractures/",
         "https://www.orthoinfo.org/en/diseases--conditions/femur-shaft-fractures-broken-thighbone/",
         "https://www.ncbi.nlm.nih.gov/books/NBK556057/"],
        ["#brokenbone", "#fracture", "#anatomy", "#xray", "#premed"], "ambient-2",
        {"variable": B, "compare_with": ["fmt-types-14 (Top 5 most anatomically challenging sports: 86K, 36%)",
                                         "fmt-types-06 (7 bones people break all the time: a flop)"],
         "hypothesis": "The flopped broken-bones topic as the sports winner's ranked debate (our ranking, #1 kept out "
                       "of the hook, 'What's your #1?'). If the ranking keeps people watching for #1, watch-through "
                       "lands near the sports video's 36% and comments rise.", "judge": JUDGE},
        "Anyone who has broken a bone, or has a friend who breaks everything. They argue the order in the comments "
        "('tailbone is #1, trust me') and send it to the friend who's broken the most bones.",
        "MOST PAINFUL BONES TO BREAK"),
    top5("fmt-types-21", "top_season", "Top 5 injuries that end an athlete's season", [
        ty("avulsion", "#5 HAMSTRING", ["#5 Hamstring", "torn off the bone"], "pop",
           [f"{N5}, a hamstring [avulsion](əvˈʌlʃən). Worse than a pull:", f"the tendon {TEARS} right off your sit bone.",
            "It often takes surgery to reattach it, then months of rehab."], AVULSION),
        ty("lisfranc", "#4 LISFRANC", ["#4 Lisfranc", "the midfoot"], "pop",
           [f"{N4}, a Lisfranc injury. The ligaments", f"that hold your midfoot together {TEAR}.",
            "It can look like a simple sprain, so it gets missed."], LISFRANC),
        ty("acl", "#3 ACL TEAR", ["#3 ACL tear", "plant and twist"], "pop",
           [f"{N3}, an ACL {TEAR}. Plant, twist, *pop*.",
            "Athletes usually get surgery and nine months or more of rehab."], old("knee", "acl")),
        ty("achilles", "#2 ACHILLES", ["#2 Achilles", "the biggest tendon"], "snap",
           [f"{N2}, an Achilles rupture.", "The biggest tendon in your body snaps.",
            "In one study, about 1 in 3 pros never made it back."], old("ankle", "achilles")),
        ty("ucl", "#1 UCL TEAR", ["#1 UCL tear", "Tommy John surgery"], "pop",
           [f"{N1}, a torn UCL, the ligament on the inner side of a pitcher's elbow.",
            "The usual fix is [Tommy John surgery](tˈɑːmi dʒˈɑːn, sˈɜːdʒɚɹi),", "and most baseball pitchers are out a year or more."],
           UCL),
    ], ["achilles", "acl", "lisfranc", "avulsion"], "Send this to the teammate who's coming back from one of these 🏆",
        "The order is our opinion; the facts are sourced. Hamstring avulsion: the hamstring tendons pull off the "
        "ischial tuberosity (the sit bone); complete avulsions are often repaired surgically, followed by months of "
        "rehabilitation (AAOS OrthoInfo; StatPearls). Lisfranc injury: torn ligaments (sometimes with fractures) in "
        "the midfoot, where the metatarsals meet the tarsal bones; it is often mistaken for a simple sprain "
        "(OrthoInfo). ACL tear: athletes who want to return to cutting and pivoting sports usually have reconstruction, "
        "and returning before about nine months raises the risk of tearing it again (OrthoInfo; Grindem 2016). "
        "Achilles rupture: the largest tendon in the body; in studies of NBA and NFL players, a sizeable share never "
        "returned to play (7 of 18 NBA players in Amin 2013; 19 of 62 across four leagues, about 1 in 3, in Trofa 2017). UCL tear: the "
        "ulnar collateral ligament on the inner side of the elbow; its reconstruction is Tommy John surgery, and "
        "83% of MLB pitchers returned to the majors, on average about 20 months after surgery (Erickson 2014).",
        ["https://www.orthoinfo.org/en/diseases--conditions/hamstring-muscle-injuries/",
         "https://www.ncbi.nlm.nih.gov/books/NBK558938/",
         "https://www.orthoinfo.org/en/diseases--conditions/lisfranc-midfoot-injury/",
         "https://www.orthoinfo.org/en/diseases--conditions/anterior-cruciate-ligament-acl-injuries/",
         "https://pubmed.ncbi.nlm.nih.gov/27162233/",
         "https://pubmed.ncbi.nlm.nih.gov/23585487/",
         "https://pubmed.ncbi.nlm.nih.gov/28415766/",
         "https://pubmed.ncbi.nlm.nih.gov/24352622/"],
        ["#sportsinjury", "#athlete", "#acl", "#tommyjohn", "#physicaltherapy"], "ambient-5",
        {"variable": B, "compare_with": ["fmt-types-14 (Top 5 most anatomically challenging sports: 86K, 36%)",
                                         "fmt-types-02 and fmt-types-04 (the athlete-injury flops)"],
         "hypothesis": "The athlete-injury topic that flopped as a plain list, as the sports winner's ranked debate. If "
                       "the ranking is what held the sports audience, watch-through lands near 36% and the comments "
                       "argue the order.", "judge": JUDGE},
        "Athletes, sports fans and Ball Knowledge's audience; everyone has watched a star go down with one of these. "
        "They argue the order and send it to the teammate who's coming back from one.",
        "INJURIES THAT END SEASONS"),
    top5("fmt-types-22", "top_common", "Top 5 most common sports injuries", [
        ty("shin", "#5 SHIN SPLINTS", ["#5 Shin splints", "too much, too fast"], "thud",
           [f"{N5}, shin splints. Pain along the inner edge of your shin bone,",
            "from running or jumping more, too fast."], SHIN),
        ty("groin", "#4 GROIN PULL", ["#4 Groin pull", "kicking, cutting"], "pop",
           [f"{N4}, a [groin](ɡɹˈɔɪn) pull. Kick or cut hard,", f"and a muscle on your inner thigh can {TEAR}.",
            "It's common in soccer and hockey."], GROIN),
        ty("jumpers", "#3 JUMPER'S KNEE", ["#3 Jumper's", "knee, from jumping"], "thud",
           [f"{N3}, jumper's knee. Lots of jumping overloads the tendon", "just below your kneecap until it hurts.",
            "It's common in basketball and volleyball."], old("knee", "jumpers")),
        ty("hamstring", "#2 HAMSTRING", ["#2 Hamstring", "a flat-out sprint"], "pop",
           [f"{N2}, a hamstring strain. Sprint flat out,", f"and the muscle at the back of your thigh can {TEAR}.",
            "It's the most common injury in pro soccer."], STRAIN),
        ty("ankle", "#1 ANKLE SPRAIN", ["#1 Ankle sprain", "foot rolls in"], "pop",
           [f"{N1}, the ankle sprain. Your foot rolls under,", f"and the outside ligaments stretch or {TEAR}.",
            "In college sports, it's the most common injury of all."], old("ankle", "rolled")),
    ], ["hamstring", "groin", "shin", "jumpers"], "Send this to the teammate who's had all five 🏆",
        "Ankle sprains are the most common injury in US college sports (NCAA Injury Surveillance System, 15 sports, "
        "1988-2004: about 15% of all injuries; Hootman 2007); the order of the other four is our opinion. Shin "
        "splints (medial tibial stress syndrome): pain along the inner edge of the shinbone, common in runners and "
        "dancers, often after training more or harder (AAOS OrthoInfo). Groin pull: a strain of the adductor "
        "muscles on the inner thigh, most often the adductor longus, common in soccer and ice hockey (StatPearls). "
        "Jumper's knee (patellar tendinitis): overuse of the tendon just below the kneecap, common in basketball and "
        "volleyball (OrthoInfo). Hamstring strain: the most common injury in a UEFA study of elite European men's "
        "soccer clubs, about 12% of all injuries (Ekstrand 2011). Ankle sprain: most are the foot rolling under "
        "(inversion), stretching or tearing the outside ligaments.",
        ["https://pubmed.ncbi.nlm.nih.gov/17710181/",
         "https://www.orthoinfo.org/en/diseases--conditions/shin-splints/",
         "https://www.ncbi.nlm.nih.gov/books/NBK557629/",
         "https://www.orthoinfo.org/en/diseases--conditions/patellar-tendon-tear/",
         "https://pubmed.ncbi.nlm.nih.gov/21119142/",
         "https://www.orthoinfo.org/en/diseases--conditions/sprained-ankle/"],
        ["#sportsinjury", "#athlete", "#anklesprain", "#physicaltherapy", "#anatomy"], "ambient-1",
        {"variable": B, "compare_with": ["fmt-types-14 (Top 5 most anatomically challenging sports: 86K, 36%)",
                                         "fmt-types-10 (Every way you can hurt your ankle: 84K, 29%)"],
         "hypothesis": "The most relatable sports injuries as a ranked debate, #1 (sourced: ankle sprains lead NCAA "
                       "data) kept for last. If 'which one have you had' plus a ranking stacks, watch-through beats "
                       "both winners' 29-36%.", "judge": JUDGE},
        "Anyone who plays a sport; nearly everyone has had at least one of the five. They comment their own #1 and "
        "send it to the teammate who's had all five.",
        "MOST COMMON SPORTS INJURIES"),
]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
