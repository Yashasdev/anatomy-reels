"""Writes the Dec 7, 2026 HYBRID "types" videos into banks/types/: a sports hook for reach, a "never mix them up"
study payoff for follows. Edit this file and rerun it rather than the JSON.

    python scripts/hybrid_bank.py

Why (Business Suite, Nov 8-Dec 6): sports rankings reached 30-110K views but brought 0.44 follows per 1,000 views;
the "never mix them up" study videos brought 7.9. A hybrid opens like the sports hits (an athlete's injury happening
on frame 1 with a pop, the big title from frame 0, a sport people identify with: fmt-types-14, 22, 55) and then
teaches one confusing pair properly, the way fmt-types-45/46 do: a plain definition on the 3D body, a memory trick
and the exam trap for each term, ending on the study chart (the cover), a save line and "follow for part 2". The
series is "Never Mix Them Up: sports edition" (no number). They fill REACH slots ("goal": "reach") but are not
sports rankings ("sports": false), so the Dec 8 mix's one-sports-ranking-a-day cap doesn't count them.

  fmt-types-70  ACL vs MCL (knee): a twist with no contact vs a hit to the outside; inside the joint vs the inner side;
                what each stops; how each usually heals; the trap (hit outside, the inside ligament tears)
  fmt-types-71  Pitcher's elbow vs tennis elbow (elbow, forearm): the inner ligament (UCL) vs the outer tendon origin;
                throwing vs gripping; the trap (golfer's elbow is the inner side)
  fmt-types-72  Runner's knee vs jumper's knee (knee): around/behind the kneecap vs the tendon below it; who gets
                which; the trap (point to where it hurts)

Shots reuse blocks that already rendered well: the knee's ACL tear (fmt-types-17), football's hit to the outside of
the knee (fmt-types-55), the pitch that gives way (fmt-types-14/experiments), the tennis and golfer's elbow shots of
fmt-diagnose-09, the funny bone and the knee overuse shots of fmt-types-32/39, the LCL of fmt-diagnose-27.
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from experiments_bank import UCL as PITCH_UCL  # noqa: E402  two quick pitches, then the UCL gives way at 1.3 s
from sports_top5_bank import FOOTBALL, VOLLEY  # noqa: E402
from study_bank import PATELLAR, bare  # noqa: E402
from writer_bank import (BANK, BURSA, CREDIT, FUNNY, GOLFER, ITB, OSGOOD, RUNNERS, TENNIS, case_shot, old,  # noqa: E402
                         pt, ty)

TEAR, TEARS = "[tear](tˈɛɹ)", "[tears](tˈɛɹz)"
PATELLAR_W = "[patellar](pətˈɛlɚ)"
SAVE = "Save this for your practical, and follow for part two."
SERIES = "Never Mix Them Up: sports edition"


def hybrid(id_, file, title, opener, hook, hook_title, intro, types, flash, ask, send, why, sources, tags, music, who,
           flash_hit="pop", **extra):
    """One hybrid: the sports opener ("One knee twists. One takes a hit.") and the pair over an injury montage (a pop
    on frame 1, the title from frame 0; the montage lasts until both are said, as Ask the Ace's does), then the study
    payoff, ending on the chart with a comment question, the save + follow line, and the send line."""
    return file, {
        "id": id_, "scene": "parts", "for": who, "goal": "reach", "sports": False, "series_name": "never-mix-sports",
        "title": title, "question": ask.replace("*", ""), "opener": opener, "hook": hook, "hook_title": hook_title, "intro": intro,
        "flash": flash, "flash_seconds": 2.0, "flash_close": True, "flash_hit": flash_hit,
        "types": types, "outro": [ask, SAVE, send.rsplit(" ", 1)[0] + "."],
        "grid_title": hook_title.split(": ")[-1],
        "why": why, "hashtags": tags, "sources": sources, "credit": CREDIT, "send": send, "music": music,
        "caption_extra": f"{SERIES}. Save it for your practical, and follow for part 2 👀",
        "line_gap": 0.32, "type_tail": 0.15,
        "experiment": {
            "variable": "Hybrid: a sports hook (an athlete's injury on frame 1, a sport in the title) with a "
                        "'never mix them up' study payoff (definition, trick, exam trap, study chart)",
            "compare_with": ["fmt-types-55 and fmt-types-22 (sports reach: 57-138K views, about 0.44 follows per 1K)",
                             "fmt-types-45 and fmt-types-46 (study: sprain vs strain, ligament vs tendon)"],
            "hypothesis": "The sports opening carries the reach of the rankings, and the study payoff converts it: "
                          "views well above the study median and follows per 1K well above the rankings' 0.44 "
                          "(aim: 2+).",
            "judge": "Instagram at 1 and 3 days: follows per 1,000 views (Edits Insights) first, then views, % "
                     "watched, saves as % of views and shares per person reached."},
        **extra}


# --- fmt-types-70: ACL vs MCL (model "knee") ---------------------------------------------------------------------
MCL_BAND = copy.deepcopy(FOOTBALL["bands"][0])  # the drawn MCL down the inner side (fmt-types-17's band)

ACL = old("hurt_knee", "acl")  # plant and twist: the shin turns under the thigh bone and the ACL gives way
ACL.update({"chart_t": 1.0, "flash_window": [-0.1, 0.6]})

MCL = copy.deepcopy(FOOTBALL)  # the tackle: a blue arrow strikes the outside of the knee, it bends in, the MCL tears

TRAP_K = copy.deepcopy(FOOTBALL)  # the same hit seen from the front, so the knee visibly caves inward
TRAP_K.update({"orient": [0, 0, 0], "chart_t": 0.6})
TRAP_K.pop("flash_window", None)

PCL = bare(old("hurt_knee", "acl"), ["Anterior cruciate ligament.r", "Posterior cruciate ligament.r"], moves=[],
           orient=[0, 0, -80], pin=pt("Posterior cruciate ligament.r", [0.5, 0.7, 0.5]), chart_t=0.0)
PCL.pop("spans")  # the spans stretch the cruciates as the shin moves; this shot holds still

LCL = case_shot("fmt-diagnose-27", "trap")  # the knee from the outside, the LCL to the fibula lit
LCL.pop("hurt", None)
LCL["chart_t"] = 0.0

HEAL = old("hurt_knee", "acl")  # the ACL torn (red) beside a whole MCL (lit): one heals, one rarely does
HEAL.update({"bands": [MCL_BAND], "lit": ["MCL"], "orient": [0, 0, -40], "chart_t": 1.4,
             "pin": pt("Anterior cruciate ligament.r", [0.5, 0.3, 0.6])})

ACL_MCL = hybrid(
    "fmt-types-70", "hybrid_acl_mcl", "ACL vs MCL: 6 football knee facts you'll never mix up again",
    "One knee twists. One takes a hit.", "ACL versus MCL. Never mix them up again.",
    "FOOTBALL KNEES: ACL VS MCL", "6 facts, and the exam trap.", [
        ty("acl", "ACL", ["ACL", "middle; no shin slide"], "pop",
           ["[ACL](ˌeɪsˌiːˈɛl), the anterior cruciate ligament, deep inside your knee.",
            "It keeps your shin from sliding forward.",
            "Most are torn in a no-contact twist."], ACL),
        ty("mcl", "MCL", ["MCL", "inner side; no cave-in"], "thud",
           ["MCL, the medial collateral ligament, on the inner side.",
            f"It stops your knee caving in. A tackle to the outside can {TEAR} it."], MCL),
        ty("trap", "EXAM TRAP", ["Exam trap", "hit outside = MCL"], "thud",
           ["Exam trap: the hit lands outside, but the MCL, inside, is what stretches."], TRAP_K),
        ty("pcl", "PCL", ["PCL", "behind ACL; an X"], "none",
           ["PCL sits behind the ACL. Cruciate means cross: the two make an X."], PCL),
        ty("lcl", "LCL", ["LCL", "outer side, to fibula"], "none",
           ["LCL, on the outer side. Collateral means alongside: M in, L out."], LCL),
        ty("healing", "HEALING", ["Healing", "MCL heals; ACL rarely"], "none",
           [f"Healing. Most MCL {TEARS} heal without surgery: good blood supply.",
            "A fully torn ACL rarely heals. Athletes often get a new one from a graft."], HEAL),
    ], ["acl", "mcl", "trap", "healing"], "Which one did *you* have backwards?",
    "Send this to the teammate who still mixes them up 🏈",
    "The knee has four main ligaments. ACL (anterior cruciate ligament): inside the knee joint, in the middle, it runs "
    "diagonally from the femur (thigh bone) to the front of the tibia (shin bone) and keeps the tibia from sliding "
    "forward under the femur and from rotating too far. Most ACL injuries are non-contact: changing direction or "
    "cutting, stopping suddenly, pivoting or landing from a jump (AAOS OrthoInfo). MCL (medial collateral ligament): "
    "on the inner side of the knee, from the femur to the tibia; it resists the knee bending inward (valgus). The "
    "classic MCL injury is a blow to the outside of the knee, as in a football tackle, which pushes the knee inward "
    "and stretches or tears the ligament on the inner side; this is a classic exam trap (the force is on the outside, "
    "the injury on the inside). PCL (posterior cruciate ligament): inside the joint, behind the ACL; it keeps the tibia "
    "from sliding backward. The ACL and PCL cross each other, forming an X; 'cruciate' means shaped like a cross. LCL "
    "(lateral collateral ligament): on the outer side, from the femur to the fibula (the thin outer leg bone). "
    "'Collateral' means at the side. Healing: most MCL injuries heal without surgery (bracing and rehab); the MCL has a "
    "good blood supply. A completely torn ACL rarely heals on its own; athletes who return to cutting and pivoting "
    "sports usually have it reconstructed with a tissue graft. A pop with swelling after a knee injury should be checked "
    "by a doctor.",
    ["https://www.orthoinfo.org/en/diseases--conditions/anterior-cruciate-ligament-acl-injuries/",
     "https://www.orthoinfo.org/en/diseases--conditions/collateral-ligament-injuries/",
     "https://www.orthoinfo.org/en/diseases--conditions/posterior-cruciate-ligament-injuries/",
     "https://www.ncbi.nlm.nih.gov/books/NBK499848/",
     "https://www.ncbi.nlm.nih.gov/books/NBK431095/",
     "https://www.nhs.uk/conditions/knee-ligament-surgery/"],
    ["#acl", "#kneeinjury", "#football", "#anatomy", "#physicaltherapy"], "ambient-5",
    "Football players and fans, other athletes who've heard 'ACL' and 'MCL' on a broadcast, and A&P, PT, nursing and "
    "athletic-training students (the four knee ligaments and the valgus trap are classic exam questions). They send it "
    "to the teammate who still mixes them up (a tease that teaches, and the knowledge protects them), and students "
    "save the closing chart as a study sheet.",
    caption_first="Football players and fans: ACL vs MCL. One knee twists, one takes a hit. You'll never mix them up "
                  "again.",
    youtube_title="ACL vs MCL: the football knee injuries you'll never mix up again")


# --- fmt-types-71: pitcher's elbow vs tennis elbow (models "forearm" and "elbow") ----------------------------------
PITCH = copy.deepcopy(PITCH_UCL)
PITCH["flash_window"] = [1.15, 1.75]  # the montage opens on the ligament giving way

TENNIS_E = copy.deepcopy(TENNIS)
GOLFER_E = copy.deepcopy(GOLFER)

TRAP_E = copy.deepcopy(GOLFER)  # the inner side: the golfer's tendons and the pitcher's UCL on the same side
TRAP_E.update({"bands": [{"name": "UCL", "from": pt("Humerus.r", [1.0, 0.5, 0.04]), "to": pt("Ulna.r", [1.0, 0.3, 0.93]),
                          "width": 0.012, "thick": 0.003}],
               "lit": ["Flexor carpi radialis muscle.r", "UCL"], "chart_t": 0.0})
TRAP_E.pop("pulse", None)
TRAP_E.pop("hurt", None)  # both lit, nothing injured: this shot names the side, it doesn't hurt it

ITIS = copy.deepcopy(TENNIS)  # the outer bump again, a little closer: the worn tendon
ITIS.update({"orient": [0, 0, 110], "zoom": 0.5, "chart_t": 0.0})

FUNNY_E = copy.deepcopy(FUNNY)

ELBOWS = hybrid(
    "fmt-types-71", "hybrid_elbows", "Pitcher's elbow vs tennis elbow: 6 elbow facts you'll never mix up again",
    "One arm throws. One arm grips.", "Pitcher's elbow versus tennis elbow. Never mix them up again.",
    "PITCHER'S ELBOW VS TENNIS ELBOW", "6 facts, and the exam trap.", [
        ty("pitcher", "PITCHER'S ELBOW", ["Pitcher's elbow", "UCL: inner ligament"], "pop",
           [f"Pitcher's elbow. Hard throws can {TEAR} the UCL, the inner ligament.",
            "Torn through, a [pitcher's](pˈɪʧəɹz) usual fix is [Tommy John surgery](tˈɑːmi dʒˈɑːn, sˈɜːdʒɚɹi)."],
           PITCH),
        ty("tennis", "TENNIS ELBOW", ["Tennis elbow", "outer bump: tendon"], "thud",
           ["Tennis elbow. Gripping strains a tendon on the outer bump.",
            "Tendons join muscle to bone. Most people with it don't play tennis."], TENNIS_E),
        ty("golfer", "GOLFER'S ELBOW", ["Golfer's elbow", "inner bump: tendon"], "thud",
           ["Golfer's elbow. The same strain, on the inner bump,",
            "where the muscles that bend your wrist start."], GOLFER_E),
        ty("trap", "EXAM TRAP", ["Exam trap", "golf ball goes in: inner"], "none",
           ["Exam trap: golfer's elbow is inside, the same side as the UCL.",
            "Remember: a golf ball goes in the hole."], TRAP_E),
        ty("itis", "EPICONDYLITIS", ["Epicondylitis", "mostly wear, not -itis"], "none",
           ["Epicondylitis: itis means inflammation,",
            "but in tennis elbow the tendon is mostly worn, not inflamed."], ITIS),
        ty("funny", "FUNNY BONE", ["Funny bone", "ulnar nerve, inner side"], "thud",
           ["Funny bone. Not a bone: the ulnar nerve, behind the inner bump.",
            "Hit it, and your ring and little fingers tingle."], FUNNY_E),
    ], ["pitcher", "tennis", "golfer", "funny"], "Which elbow have *you* had?",
    "Send this to the pitcher on your team ⚾",
    "'Pitcher's elbow' is an informal name for throwing injuries on the inner side of the elbow; the best known is an "
    "injury to the ulnar collateral ligament (UCL), a ligament (bone to bone, humerus to ulna) on the inner (medial) "
    "side of the elbow, which repeated hard throwing stretches and can tear; for a pitcher with a full tear who wants "
    "to keep pitching, the usual fix is UCL reconstruction, known as Tommy John surgery (AAOS OrthoInfo). Tennis elbow "
    "(lateral epicondylitis): overuse of the forearm muscles that straighten (extend) the wrist, especially the "
    "extensor carpi radialis brevis, strains their tendon (muscle to bone) where it starts on the lateral epicondyle, "
    "the bony bump on the outer side of the elbow; gripping and lifting hurt; most people who get it don't play "
    "tennis (AAOS OrthoInfo; NHS). Golfer's elbow (medial epicondylitis): the same kind of overuse on the inner bump, "
    "the medial epicondyle, where the muscles that bend (flex) the wrist start. Exam trap: golfer's elbow is medial, "
    "the same side as the UCL; tennis elbow is lateral. Memory trick (a mnemonic, not anatomy): a golf ball goes in the "
    "hole, so golfer's is on the inside. Despite the -itis (inflammation), tennis elbow is mainly a degenerative "
    "tendinopathy (tendinosis), with few inflammatory cells (StatPearls). The 'funny bone' is the ulnar nerve, where it "
    "passes behind the medial epicondyle; a knock makes the ring and little fingers tingle (OrthoInfo).",
    ["https://www.orthoinfo.org/en/diseases--conditions/elbow-injuries-in-the-throwing-athlete/",
     "https://www.orthoinfo.org/en/diseases--conditions/tennis-elbow-lateral-epicondylitis/",
     "https://www.ncbi.nlm.nih.gov/books/NBK431092/",
     "https://www.ncbi.nlm.nih.gov/books/NBK557402/",
     "https://www.nhs.uk/conditions/tennis-elbow/",
     "https://www.orthoinfo.org/en/diseases--conditions/ulnar-nerve-entrapment-at-the-elbow-cubital-tunnel-syndrome/"],
    ["#baseball", "#tenniselbow", "#sportsinjury", "#anatomy", "#physicaltherapy"], "ambient-1",
    "Baseball and softball players (and their parents), tennis, golf and gym people, and A&P, PT, nursing and "
    "athletic-training students (medial vs lateral epicondylitis and the UCL are classic exam questions). They send it "
    "to the pitcher on their team (protect and tease: the ligament every pitcher worries about), and students save the "
    "closing chart as a study sheet.",
    caption_first="Pitchers, tennis players and golfers: pitcher's elbow vs tennis elbow. You'll never mix them up again.",
    youtube_title="Pitcher's elbow vs tennis elbow: you'll never mix them up again")


# --- fmt-types-72: runner's knee vs jumper's knee (model "knee") ---------------------------------------------------
RUN = copy.deepcopy(RUNNERS)  # the kneecap aching (a slow red pulse) as the knee bends
JUMP = copy.deepcopy(VOLLEY)  # landing after landing, the tendon below the kneecap turning red
JUMP["flash_window"] = [-0.1, 0.6]
SPOT = {**copy.deepcopy(PATELLAR), "lit": ["Patella.r", "Patellar tendon"], "chart_t": 0.0,
        "pin": pt("Patellar tendon", [0.5, 0.0, 0.5])}  # both front-of-knee spots lit: the kneecap and the tendon
IT_B = copy.deepcopy(ITB)
TEEN = copy.deepcopy(OSGOOD)
KNEEL = copy.deepcopy(BURSA)

KNEES = hybrid(
    "fmt-types-72", "hybrid_runner_jumper", "Runner's knee vs jumper's knee: 6 knee facts you'll never mix up again",
    "One jumps. One runs.", "Runner's knee versus jumper's knee. Never mix them up again.",
    "RUNNER'S KNEE VS JUMPER'S KNEE", "6 facts: 5 knee pains, 1 exam trap.", [
        ty("runners", "RUNNER'S KNEE", ["Runner's knee", "around the kneecap"], "thud",
           ["Runner's knee. A dull ache around or behind your kneecap.",
            "It gets worse on stairs.",
            "Textbook name: [patellofemoral](pətˌɛloʊfˈɛmɚɹəl) pain syndrome."], RUN),
        ty("jumpers", "JUMPER'S KNEE", ["Jumper's knee", "the tendon below it"], "thud",
           [f"Jumper's knee. Pain just below your kneecap, in the {PATELLAR_W} tendon.",
            "It's common in volleyball and basketball.",
            f"Textbook name: {PATELLAR_W} [tendinopathy](tˌɛndənˈɑːpəθi)."],
           JUMP),
        ty("trap", "EXAM TRAP", ["Exam trap", "point to the spot"], "none",
           ["Exam trap: both cause pain at the front.",
            "Around the kneecap is runner's, just below it is jumper's."], SPOT),
        ty("itband", "IT BAND", ["IT band", "outer knee, runners"], "thud",
           ["IT band syndrome. Runners get this one too, outside the knee,",
            "where a long band of tissue crosses it."], IT_B),
        ty("osgood", "OSGOOD-SCHLATTER", ["Teen knee bump", "Osgood-Schlatter"], "none",
           ["[Osgood-Schlatter](ˈɑzɡʊd ʃlˈætɚ). Growing kids who run and jump get it:",
            "the tendon tugs on the shin, and a sore bump forms below the knee."], TEEN),
        ty("bursa", "KNEECAP BURSITIS", ["Kneecap bursitis", "kneeling: it swells"], "thud",
           ["Kneecap [bursitis](bɚsˈaɪɾɪs). Kneel a lot, and a fluid cushion in front swells."], KNEEL),
    ], ["jumpers", "runners", "itband", "osgood"], "Runner or jumper? Comment *your* sport.",
    "Send this to your running buddy 🏃",
    "Runner's knee is the common name for patellofemoral pain syndrome: a dull pain around or behind the kneecap "
    "(patella), where it glides over the femur; it often gets worse on stairs, squatting, kneeling or sitting a long "
    "time with the knees bent (AAOS OrthoInfo; NHS). Jumper's knee is patellar tendinopathy (often called patellar "
    "tendinitis): pain in the patellar tendon just below the kneecap, from repeated jumping and landing; it is common "
    "in volleyball and basketball players (AAOS OrthoInfo; StatPearls). Exam trap: both cause pain at the front of the "
    "knee; the location tells them apart (around or behind the kneecap vs the tendon just below it). IT band syndrome: "
    "the iliotibial band runs down the outside of the thigh to just below the knee; in runners and cyclists it gets "
    "irritated where it crosses the outside of the knee, causing pain there (StatPearls). Osgood-Schlatter disease: in "
    "children in a growth spurt who run and jump, the patellar tendon pulls on the growth plate at the top of the "
    "shinbone (the tibial tuberosity), causing a sore bump below the knee; it usually goes away when growth stops "
    "(AAOS OrthoInfo; NHS). Prepatellar (kneecap) bursitis: the bursa, a small fluid-filled sac in front of the "
    "kneecap, swells, often from kneeling a lot (AAOS OrthoInfo; NHS). A knee that locks, gives way or swells fast: "
    "get it checked.",
    ["https://www.orthoinfo.org/en/diseases--conditions/patellofemoral-pain-syndrome/",
     "https://www.orthoinfo.org/en/diseases--conditions/patellar-tendon-tear/",
     "https://www.ncbi.nlm.nih.gov/books/NBK532969/",
     "https://www.ncbi.nlm.nih.gov/books/NBK557470/",
     "https://www.ncbi.nlm.nih.gov/books/NBK441858/",
     "https://www.orthoinfo.org/en/diseases--conditions/osgood-schlatter-disease-knee-pain/",
     "https://www.orthoinfo.org/en/diseases--conditions/knee-bursitis/",
     "https://www.nhs.uk/conditions/knee-pain/"],
    ["#runnersknee", "#running", "#volleyball", "#anatomy", "#physicaltherapy"], "ambient-3",
    "Runners, volleyball and basketball players (and parents of kids in growth spurts), and A&P, PT, nursing and "
    "athletic-training students (front-of-knee pain by location is a classic exam and clinic question). They send it to "
    "their running buddy (help: which knee pain they actually have), and students save the closing chart as a study "
    "sheet.", flash_hit="thud",
    caption_first="Runners and jumpers: runner's knee vs jumper's knee. You'll never mix them up again.",
    youtube_title="Runner's knee vs jumper's knee: you'll never mix them up again")

ITEMS = [ACL_MCL, ELBOWS, KNEES]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
