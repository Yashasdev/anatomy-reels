"""Writes two PREMIUM IMMERSIVE videos (Dec 22, 2026), in the detailed look PR #200 built for fmt-types-144: procedural
wet tissue (subsurface scattering, glossy highlights), a close camera that never stops moving and rides through the
structure (render/types_scene.py "macro" + "flycam"), and the new opt-in "deep" block for what they show:

    python scripts/premium_dec22_bank.py

fmt-types-158 (banks/types/inside_break.json) "What actually happens inside a bone when it breaks, and how it heals":
    the deeper sequel to "11 types of fracture". Model "longbone": no atlas file, the whole bone is built in the scene
    (periosteum with its vessels, compact bone with osteons on the cut faces, marrow, spongy bone, cartilage caps), a
    quarter cut away so the camera can ride inside. The crack runs, the vessels bleed, the hematoma clots, a soft
    callus of cartilage bridges the gap, it turns into a hard callus of new bone, and remodelling shrinks it back.
fmt-types-159 (banks/types/inside_acl.json) "What happens inside your knee when you tear your ACL" (sports slot): the
    atlas knee (Z-Anatomy) in detail, the ACL redrawn as crimped collagen fibres in twisted fascicles; the knee caves
    in, the tibia twists and slides forward, the fibres straighten, glow under load and snap group by group (a pop),
    the frayed ends sit in joint fluid, and a tendon graft grows in where the ligament was (fmt-types-103 shows how).

Every spoken line, note and caption line was blind fact-checked by a separate subagent
(~/.anatomy-studio/checks/<id>-facts.json). Both are value videos held for Yashas's review of the new look (keep_hold).
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK, CREDIT, ty  # noqa: E402

WHITE, GOLD_N, BLUE_N, RED_N = (255, 255, 255), (255, 220, 120), (150, 205, 255), (255, 140, 120)
NAVY = {"light": [[34, 52, 92], [8, 13, 30]], "dark": [[34, 52, 92], [8, 13, 30]]}
NAVY_STAGE = {"key": 170, "fill": 30, "rim": 240, "world": 0.30, "exposure": -1.15, "key_rgb": [1.0, 0.95, 0.88],
              "fill_rgb": [0.75, 0.84, 1.0], "rim_rgb": [0.70, 0.82, 1.0], "world_rgb": [0.16, 0.22, 0.36]}


def note(text, when, pin, place, color=GOLD_N):
    """A note (anatomy/types.py draws it at place, 1080 x 1920) with a leader to its pin; pin None: no leader."""
    return {"text": text, "when": when, "pins": [pin] if pin else [], "place": list(place), "color": list(color)}


def item(id_, file, title, chart, hook, hook_title, lines, show, outro, send, why, sources, tags, who, caption_first,
         credit=CREDIT, **kw):
    """A one-shot story: one type with no yellow name, opening straight on the hook (skip_intro), ending on its shot."""
    q = {
        "id": id_, "scene": "parts", "for": who, "title": title, "question": outro,
        "hook": hook, "hook_title": hook_title, "intro": "Here's what happens inside.",  # not said (skip_intro)
        "flash": ["inside"], "flash_single": True, "flash_close": True,
        "types": [ty("inside", "", [chart], "none", lines, show)],
        "outro": [outro], "end_on_shot": True, "grid_title": hook_title,
        "why": why, "hashtags": tags, "sources": sources, "credit": credit, "send": send, "music": "ambient-1",
        "caption_first": caption_first, "caption_extra": "Follow for the next one",
        "line_gap": 0.3, "caption_clear": True, "skip_intro": True, "value": True, "goal": "study",
        "experiment": "premium immersive", **kw,
    }
    return file, q


def at(th_deg, r, z):
    """A point at angle th (degrees; 90 is the back, +y), radius r, height z (the long bone's coordinates)."""
    th = math.radians(th_deg)
    return [round(r * math.cos(th), 5), round(r * math.sin(th), 5), round(z, 5)]


# =====================================================================================================================
# fmt-types-158: inside a bone when it breaks. Model "longbone" (render/types_scene.py "deep" "bone"): z along the bone,
# 0 at the break, the shaft's radius 13.5 mm, the marrow cavity's 8.2 mm, the ends flare to 25.5 mm and are capped at
# z +-0.198; the cut-away quarter faces -y (kept angles -45 to 225 degrees: the cut faces at -45 (right, from the
# front) and 225 (left)). The upper pieces ride move group 1 (the break opens 1.2 mm, then closes under the callus).
# =====================================================================================================================
UPPER = ["Compact bone upper", "Marrow upper", "Periosteum upper", "Spongy bone upper", "Cartilage upper",
         "Vessels upper", "Marrow vessels upper"]
BONE_CAM = [  # (the 70 mm lens sees 0.34 x its distance top to bottom, 0.19 x across; 24 mm: 1.0 x and 0.56 x)
    [-0.4, at(98, 0.0205, -0.105), at(92, 0.0148, -0.062), 24],                # skimming the periosteum, the back
    ["L1+1.6", at(86, 0.0215, -0.085), at(84, 0.0146, -0.040), 24],
    ["E1", at(70, 0.0230, -0.070), at(66, 0.0146, -0.030), 24],
    ["L2+1.5", at(40, 0.0290, -0.060), at(20, 0.0140, -0.034), 30],
    ["E2", at(0, 0.0420, -0.030), at(-30, 0.0120, -0.044), 40],                # over the edge of the window
    ["L3+1.2", at(-90, 0.0300, -0.016), at(-90, 0.0080, -0.045), 50],           # the cross-section: osteons
    ["E3", at(-76, 0.0190, -0.030), at(-70, 0.0105, -0.045), 50],
    ["L4+1.0", at(-92, 0.0150, -0.020), at(-90, 0.0030, 0.040), 24],            # into the window, up the marrow
    ["E4", at(-92, 0.0170, 0.040), at(-88, 0.0020, 0.110), 24],
    ["L5+1.0", at(-91, 0.0158, 0.074), at(-86, 0.0025, 0.130), 24],             # the spongy bone
    ["E5", at(-90, 0.0150, 0.100), at(-80, 0.0030, 0.150), 24],
    ["L6", at(-78, 0.0700, 0.060), at(-72, 0.0000, 0.010), 40],
    ["L6+0.6", at(-60, 0.2000, 0.030), at(-60, 0.0000, -0.004), 70],            # out: the break, from the front
    ["E6", at(-75, 0.1700, 0.012), at(-75, 0.0000, -0.005), 70],
    ["E7", at(-100, 0.1500, 0.010), at(-95, 0.0000, -0.005), 70],               # the hematoma
    ["L8+1.5", at(-92, 0.1000, 0.008), at(-90, 0.0040, -0.004), 70],            # the soft callus, in the window
    ["E9", at(-118, 0.1100, 0.006), at(-110, 0.0020, -0.005), 70],
    ["E10", at(-20, 0.1600, 0.012), at(-20, 0.0000, -0.006), 70],               # the hard callus, outside
    ["E11", at(30, 0.2000, 0.016), at(30, 0.0000, -0.008), 70],                 # remodelling
    ["E12", at(75, 0.2300, 0.020), at(75, 0.0000, -0.008), 70],
    ["END+1", at(110, 0.2400, 0.020), at(110, 0.0000, -0.008), 70]]
BONE_HOOK_CAM = [[0.0, at(-35, 0.200, 0.024), at(-35, 0.0, -0.006), 70], [4.6, at(-95, 0.150, 0.012), at(-95, 0.0, -0.005), 70]]
BONE_SHOW = {
    "model": "longbone", "parts": [], "frame": [[-0.03, -0.03, -0.2], [0.03, 0.03, 0.2]],
    "pin": {"xyz": [0, 0, 0]}, "focus": {"xyz": [0, 0, 0]}, "zoom": 0.8, "chart_t": 1.0,
    "clear_parts": ["Callus"],  # the break and what grows in it stays above the captions
    "cam": [[0, 0.86, 0, [0, 0, 0]]],  # a story (one long shot); the flown camera ("macro" "cam") replaces it
    "flash_window": ["L6+0.2", "L7+2.0"],
    "sounds": [["L6+0.5", "snap"]],
    "moves": [{"parts": UPPER, "pivot": {"xyz": [0, 0, 0]},
               "keys": [[0, 0, 0, 0, 0, 0, 0], ["L6+1.1", 0, 0, 0, 0, 0, 0], ["L6+1.35", 0, 0, 0, 0, -0.0002, 0.0012],
                        ["L10+0.5", 0, 0, 0, 0, -0.0002, 0.0012], ["E10", 0, 0, 0, 0, 0, 0]]}],
    "deep": {"bone": {
        "crack": [[0, 0], ["L6+0.4", 0], ["L6+1.1", 1]],
        "crack_glow": [[0, 0], ["L6+0.3", 0], ["L6+0.5", 9], ["L6+1.3", 6], ["L7+0.6", 0]],
        "bleed": [[0, 0], ["L6+1.2", 0], ["L6+1.6", 2.5], ["L7+2.0", 1.0], ["E7", 0]],
        "grow": [[0, 0], ["L7+0.2", 0], ["L7+2.4", 1]],
        "stage": [[0, 0], ["L8+0.3", 0], ["L8+2.6", 1], ["L10+0.5", 1], ["L10+3.0", 2], ["L11+0.3", 2], ["L11+3.0", 3]],
        "remodel": [[0, 0], ["L11+0.3", 0], ["E12", 1]],
        "show": {"Callus": [[0, 0], ["L7", 0], ["L7", 1], ["E12", 1], ["E12", 0]],
                 "Crack": [[0, 0], ["L6+0.35", 0], ["L6+0.35", 1], ["L7+1.0", 1], ["L7+1.0", 0]]}}},
    "macro": {"cam": BONE_CAM, "hook_cam": BONE_HOOK_CAM,
              "cam_light": {"power": 0.0006, "rgb": [1.0, 0.9, 0.8], "keys": [[0, 0.4], ["L4", 1], ["E5", 1], ["L6+0.4", 0.2]]},
              },
    "organ": {"notes": [
        note("Periosteum", ["L1+0.8", "E1+0.3"], {"xyz": at(88, 0.0142, -0.012)}, [560, 1080]),
        note("Blood vessels", ["L2+0.2", "E2+0.2"], {"xyz": at(75, 0.0150, 0.010)}, [480, 1110], RED_N),
        note("Compact bone", ["L3+0.4", "E3"], {"xyz": at(-45, 0.0115, 0.040)}, [520, 1060]),
        note("Osteons", ["L3+1.8", "E3+0.3"], None, [540, 1150], WHITE),
        note("Marrow", ["L4+0.2", "E4+0.3"], {"xyz": at(-45, 0.0040, 0.085)}, [460, 1080], GOLD_N),
        note("Spongy bone", ["L5+0.2", "E5+0.3"], None, [540, 1120], WHITE),
        note("Fracture", ["L6+0.8", "E6+0.3"], {"xyz": at(-60, 0.0136, 0.003)}, [520, 1100], RED_N),
        note("Hematoma\n(blood clot)", ["L7+1.0", "E7+0.3"], {"xyz": at(-70, 0.0170, 0.000)}, [520, 1100], RED_N),
        note("Soft callus\n(cartilage)", ["L8+0.8", "E9+0.2"], {"xyz": at(-60, 0.0110, 0.001)}, [520, 1100], BLUE_N),
        note("Hard callus\n(new bone)", ["L10+1.5", "E10+0.3"], {"xyz": at(-10, 0.0190, 0.001)}, [520, 1100], GOLD_N),
        note("Remodeling", ["L11+0.5", "E12"], None, [540, 1130], WHITE),
    ]},
}

BONE = item(
    "fmt-types-158", "inside_break", "What actually happens inside a bone when it breaks, and how it heals",
    "Inside a break",
    "This is what happens inside a bone when it breaks, and how it heals.",
    "WHAT HAPPENS INSIDE A BONE WHEN IT BREAKS",
    ["A long bone, like your thigh bone, is wrapped in the [periosteum](pˌɛɹiˈɑːstiəm).",
     "It's a thin layer full of blood vessels that help feed the bone.",
     "Under it is hard compact bone, built from tiny rings called [osteons](ˈɑːstiˌɑːnz).",
     "The shaft is filled with marrow.",
     "The ends are spongy bone: a lattice of tiny beams.",
     "When a bone breaks, the crack runs right through it.",
     "Torn blood vessels bleed, and the blood clots into a [hematoma](hˌiːməˈtoʊmə).",
     "Within days, a soft callus of cartilage forms between the broken ends.",
     "It forms inside and around the break, and holds it steady.",
     "Over several weeks, it's turned into a hard callus of new bone.",
     "Then the bone remodels, and the extra bone is slowly reshaped.",
     "Often, the break ends up hard to see."],
    BONE_SHOW, "Send this to the friend who's broken a bone.", "Send this to the friend who's broken a bone 🦴",
    "A long bone is covered by the periosteum, a membrane with blood vessels and nerves. Under it is compact bone, made "
    "of osteons (rings of bone around a central canal that carries blood vessels). The shaft's hollow middle (the "
    "medullary cavity) holds marrow, and the ends are spongy bone, a lattice of trabeculae. When a bone breaks, torn "
    "blood vessels bleed and the blood clots into a fracture hematoma. Within about two days, a soft callus of "
    "fibrocartilage forms between the broken ends. Over the next several weeks, bone-building cells (osteoblasts) "
    "replace the cartilage with spongy bone, a hard (bony) callus. Then the bone remodels and the extra bone is "
    "reshaped; often little or no sign of the break remains. Healing time varies with the bone, the break and the person.",
    ["https://openstax.org/books/anatomy-and-physiology-2e/pages/6-5-fractures-bone-repair",
     "https://openstax.org/books/anatomy-and-physiology-2e/pages/6-3-bone-structure"],
    ["#anatomy", "#brokenbone", "#fracture", "#anatomyandphysiology", "#nursingstudent"],
    "Everyone who has broken a bone, and the 11-types-of-fracture audience: the inside of a bone (periosteum, osteons, "
    "marrow, spongy bone) and the four healing stages in order, for A&P and nursing students (hematoma, soft callus, "
    "hard callus, remodelling); sent to the friend who's broken a bone.",
    "What actually happens inside a bone when it breaks, and how it heals itself 🦴",
    credit="3D bone: made in Blender for Anatomy Ace", backdrop=NAVY, stage=NAVY_STAGE, speed=1.05, hook_speed=1.08,
    end_seconds=1.5)

# =====================================================================================================================
# fmt-types-159: inside the knee when the ACL tears. Model "knee" (Z-Anatomy, the right knee in body coordinates: z up,
# front -y, lateral -x). Measured Dec 22 under the studio lock: the ACL's femoral footprint centre (-0.0830, 0.0407,
# 0.4488) on the inner wall of the lateral condyle, its tibial footprint (-0.0716, 0.0291, 0.4305) in front of the
# tibial spines; the joint line about z 0.432; the patella x -0.106..-0.063, y -0.019..0.004, z 0.424..0.465. The
# tibia, fibula and menisci ride move group 1 about a point a little lateral of the knee's centre (valgus opens the
# medial side), the PCL and both collaterals stretch between the groups ("spans"), and the "deep" block redraws the ACL
# as fibres whose tibial ends follow the tibia.
# =====================================================================================================================
ACL_F, ACL_T = [-0.0830, 0.0407, 0.4488], [-0.0716, 0.0291, 0.4305]
ACL_M = [round((a + b) / 2, 4) for a, b in zip(ACL_F, ACL_T)]
KNEE_C = [-0.0760, 0.0300, 0.4380]
PIVOT = [-0.0800, 0.0320, 0.4330]
SHIN = ["Tibia.r", "Fibula.r", "Lateral meniscus.r", "Medial meniscus.r"]
KNEE_PARTS = ["Femur.r", "Patella.r", "Anterior cruciate ligament.r", "Posterior cruciate ligament.r"] + SHIN
# (the atlas collateral ligaments are flat ribbons of 8-14 points: left out; both cruciates are redrawn as fibres)


def kp(az, el, d, c=KNEE_C):
    """A camera point d metres from c, at azimuth az (0 = straight in front, -y; 90 = lateral, -x) and elevation el."""
    a, e = math.radians(az), math.radians(el)
    return [round(c[0] - d * math.cos(e) * math.sin(a), 5), round(c[1] - d * math.cos(e) * math.cos(a), 5),
            round(c[2] + d * math.sin(e), 5)]


TEAR_T = ["L8+1.0", "L8+1.25", "L8+1.45", "L8+1.6", "L8+1.8"]  # the fibre groups snap in turn (the pop at the first)
KNEE_MOVE = [[0, 0, 0, 0, 0, 0, 0], ["L4+0.6", 0, 0, 0, 0, 0, 0], ["L4+1.4", 0, 0, 0, 0, -0.0025, 0],
             ["L4+2.2", 0, 0, 0, 0, 0, 0],                                              # the drawer: the ACL stops it
             ["L5+1.0", 0, 0, 0, 0, 0, 0], ["L7+0.4", 0, 3, 4, 0, -0.002, 0], ["E7", 0, 7, 10, 0, -0.0045, 0],
             ["L8+0.9", 0, 8, 12, 0, -0.0055, -0.0006], ["L8+1.9", 0, 10, 16, 0, -0.0105, -0.0008],
             ["L9+0.6", 0, 4, 6, 0, -0.004, 0], ["L9+1.6", 0, 0, 0, 0, -0.0015, 0], ["E9", 0, 0, 0, 0, -0.001, 0]]
KNEE_CAM = [  # (70 mm: the view is 0.34 x the distance tall, 0.19 x wide; the knee is about 8 cm across)
    [-0.4, kp(-30, 8, 0.46), KNEE_C, 70],                                            # the whole knee, front
    ["L1+1.8", kp(-50, 6, 0.36), [-0.076, 0.032, 0.440], 70],
    ["E2", kp(-82, 4, 0.22), ACL_M, 70],                                             # thigh bone to shin bone
    ["L3+1.0", kp(-75, 6, 0.075), ACL_M, 70],                                        # beside the fibres
    ["E3", kp(-100, 2, 0.062), [-0.078, 0.036, 0.442], 70],
    ["L4+1.2", kp(-95, 4, 0.12), ACL_M, 70],                                         # the drawer: the ACL stops it
    ["E4", kp(-60, 6, 0.24), KNEE_C, 70],
    ["E5", kp(-10, 8, 0.42), KNEE_C, 70],                                            # plant and cut: the whole knee
    ["E6", kp(15, 6, 0.40), KNEE_C, 70],
    ["E7", kp(-15, 4, 0.36), KNEE_C, 70],                                            # caving in, from the front
    ["L8+0.6", kp(-140, 6, 0.11), ACL_M, 70],                                        # the tear, from behind
    ["E8", kp(-118, 4, 0.095), ACL_M, 70],
    ["E9", kp(-90, 4, 0.13), ACL_M, 70],
    ["E10", kp(-95, 0, 0.075), ACL_M, 70],                                           # the torn ends
    ["E11", kp(-70, -4, 0.085), ACL_M, 70],
    ["L12+1.5", kp(-85, 4, 0.12), ACL_M, 70],                                        # the graft
    ["E12", kp(-68, 6, 0.15), ACL_M, 70],
    ["END+1", kp(-55, 8, 0.19), ACL_M, 70]]
KNEE_HOOK_CAM = [[0.0, kp(-135, 6, 0.105), ACL_M, 70], [4.6, kp(-112, 4, 0.095), ACL_M, 70]]
XRAY_FEMUR = [[0, 1], ["E2-0.4", 1], ["E2+0.2", 0.2], ["E4-0.6", 0.2], ["E4", 1], ["E7", 1], ["L8+0.3", 0.2],
              ["E12+0.4", 0.2], ["END", 0.55]]
FLUID = [[-0.0700, 0.0200, 0.4330], [-0.0760, 0.0280, 0.4360], [-0.0820, 0.0360, 0.4420], [-0.0850, 0.0440, 0.4470],
         [-0.0800, 0.0470, 0.4420], [-0.0740, 0.0400, 0.4350], [-0.0690, 0.0300, 0.4320]]
KNEE_SHOW = {
    "model": "knee", "parts": KNEE_PARTS, "smooth": ["Femur.r", "Tibia.r", "Patella.r", "Fibula.r", "Lateral meniscus.r",
                                                     "Medial meniscus.r"],
    "frame": [[-0.125, -0.03, 0.36], [-0.025, 0.08, 0.52]],
    "pin": {"xyz": ACL_M}, "focus": {"xyz": ACL_M}, "zoom": 0.8, "chart_t": 1.0,
    "clear_parts": ["ACL fibres", "Graft"],  # the ligament stays above the captions
    "cam": [[0, 0.86, 0, ACL_M]],  # a story (one long shot); the flown camera ("macro" "cam") replaces it
    "flash_window": ["L8+0.3", "L9+0.4"],
    "sounds": [[TEAR_T[0], "pop"]],
    "moves": [{"parts": SHIN, "pivot": {"xyz": PIVOT}, "keys": KNEE_MOVE}],
    "deep": {
        "bones": {"Femur.r": ["Tibia.r", "Patella.r", "Lateral meniscus.r", "Medial meniscus.r"], "Tibia.r": ["Femur.r", "Lateral meniscus.r", "Medial meniscus.r"],
                  "Patella.r": ["Femur.r"], "Fibula.r": ["Tibia.r"]},
        "soft": {"Lateral meniscus.r": "meniscus", "Medial meniscus.r": "meniscus"},
        "pcl": {"part": "Posterior cruciate ligament.r", "femur": "Femur.r", "tibia": "Tibia.r", "fascicles": 8, "per": 16,
                "r": 0.00028, "twist": 40, "crimp": [0.0001, 0.0018], "seed": 9},
        "acl": {"part": "Anterior cruciate ligament.r", "femur": "Femur.r", "tibia": "Tibia.r", "fascicles": 10, "per": 18,
                "r": 0.00026, "twist": 80, "crimp": [0.00012, 0.0018],
                "tear": {"groups": TEAR_T, "at": [0.36, 0.62]},
                "load": [[0, 0], ["L4+0.6", 0], ["L4+1.4", 0.35], ["L4+2.2", 0], ["L7+0.4", 0], ["E7", 0.6], ["L8+0.9", 1.0]],
                "show": [[0, 1], ["L12+1.0", 1], ["L12+1.0", 0]],
                "graft": {"r": 0.0032, "show": [[0, 0], ["L12+0.8", 0], ["L12+2.6", 1]],
                          "glow": [[0, 0], ["L12+0.8", 0], ["L12+1.6", 0.8], ["E12+0.5", 0.15]]}}},
    "macro": {"cam": KNEE_CAM, "hook_cam": KNEE_HOOK_CAM,
              "fades": [{"parts": ["Femur.r"], "keys": XRAY_FEMUR},
                        {"parts": ["Patella.r"], "keys": [[0, 1], ["E2-0.4", 1], ["E2+0.2", 0], ["E4-0.6", 0], ["E4", 1],
                                                          ["E7", 1], ["L8+0.3", 0], ["END", 0]]}],
              "paths": {"fluid": FLUID},
              "trains": [{"name": "Joint fluid", "path": "fluid", "n": 16, "v": 0.006, "size": 0.0006, "rim": 3.0,
                          "show": [[0, 0], ["L10+0.5", 0], ["L11+0.2", 1], ["L12+1.0", 1], ["L12+1.6", 0]]}],
              "lights": [{"type": "AREA", "at": kp(-100, 30, 0.35), "aim": ACL_M, "power": 3.0, "rgb": [1.0, 0.93, 0.85],
                          "size": 0.1}]},
    "organ": {"notes": [
        note("ACL\n(anterior cruciate ligament)", ["L1+0.4", "E1+0.3"], {"xyz": ACL_M}, [560, 1080]),
        note("Thigh bone\n(femur)", ["L2+0.1", "E2+0.2"], {"xyz": [-0.075, 0.020, 0.500]}, [300, 780], WHITE),
        note("Shin bone\n(tibia)", ["L2+0.9", "E2+0.2"], {"xyz": [-0.070, 0.020, 0.400]}, [700, 1120], WHITE),
        note("Collagen fibers", ["L3+0.4", "E3+0.3"], None, [540, 1120], GOLD_N),
        note("Stops the shin bone\nsliding forward", ["L4+0.4", "E4+0.3"], None, [540, 1110], WHITE),
        note("Plant and cut", ["L6+0.1", "E6+0.2"], None, [540, 1120], GOLD_N),
        note("Knee caves in", ["L7+0.3", "E7+0.2"], None, [540, 1120], RED_N),
        note("Torn ACL", ["L8+1.3", "E10+0.3"], {"xyz": ACL_M}, [560, 1100], RED_N),
        note("Joint fluid", ["L11+0.3", "E11+0.3"], None, [540, 1120], BLUE_N),
        note("Tendon graft", ["L12+1.0", "END"], {"xyz": ACL_M}, [560, 1100], GOLD_N),
    ]},
}

KNEE = item(
    "fmt-types-159", "inside_acl", "What happens inside your knee when you tear your ACL", "Torn ACL",
    "One wrong cut can [tear](tˈɛɹ) your [ACL](ˌeɪsˌiːˈɛl). Here's what happens inside your knee.",
    "WHAT HAPPENS WHEN YOU TEAR YOUR ACL",
    ["Your [ACL](ˌeɪsˌiːˈɛl) is a ligament in the middle of your knee.",
     "It connects your thigh bone to your shin bone.",
     "It's made of tough collagen fibers, packed into bundles.",
     "It stops your shin bone sliding forward, and helps control twisting.",
     "Most [ACL](ˌeɪsˌiːˈɛl) [tears](tˈɛɹz) happen without a hit.",
     "Like when you plant your foot to cut, or land from a jump.",
     "Often, your knee caves inward as your shin bone twists and slides forward.",
     "The ligament is stretched past its limit, and its fibers [tear](tˈɛɹ).",
     "Many people hear a pop, and the knee swells within a day.",
     "A completely torn [ACL](ˌeɪsˌiːˈɛl) usually can't heal on its own.",
     "Its torn ends sit in the joint's fluid, part of why it heals poorly.",
     "So surgeons often rebuild it with a tendon graft."],
    KNEE_SHOW, "Send this to the friend who plays every game like it's the final.",
    "Send this to the friend who plays every game like it's the final 🏀",
    "The anterior cruciate ligament (ACL) runs diagonally in the middle of the knee, from the femur (thigh bone) to the "
    "tibia (shin bone), and is made of bundles of collagen fibers (often described as two bundles). It keeps the tibia "
    "from sliding too far forward and helps control rotation. Most ACL tears happen without a direct hit: changing "
    "direction fast (plant and cut), stopping suddenly, or landing badly from a jump. The knee often caves inward "
    "while the shin bone twists and is pushed forward. Many people hear a pop, and the knee usually swells within about "
    "24 hours. A completely torn ACL usually doesn't heal on its own (its torn ends sit in the joint's fluid), so "
    "surgeons often rebuild it with a tendon graft, from your own body (such as the patellar, hamstring or quadriceps tendon) or "
    "from a donor.",
    ["https://orthoinfo.aaos.org/en/diseases--conditions/anterior-cruciate-ligament-acl-injuries/",
     "https://www.ncbi.nlm.nih.gov/books/NBK499848/"],
    ["#acl", "#acltear", "#kneeinjury", "#sportsmedicine", "#anatomy"],
    "Athletes, players and fans (basketball, soccer, football, skiing) who've seen or had an ACL tear: the moment it "
    "happens, shown inside the knee, and why it gets rebuilt; sent to the friend who plays every game like it's the "
    "final. The anatomy (ACL, femur, tibia, collagen fibres) is the lesson; the sport is the hook.",
    "What happens inside your knee when you tear your ACL 🦵",
    caption_second="How surgeons rebuild it, step by step: our video \"How doctors rebuild a torn ACL in 6 steps\" 👉 on our page",
    backdrop=NAVY, stage=NAVY_STAGE, speed=1.05, hook_speed=1.08, end_seconds=1.5, sports=True)

ITEMS = [BONE, KNEE]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
