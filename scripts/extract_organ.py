"""Pull named parts out of the Z-Anatomy atlas into small model files (assets/models/<name>.blend).

    blender -b Z-Anatomy/Startup.blend --python scripts/extract_organ.py

Each part keeps its true position (parents, modifiers and constraints from the atlas are baked in or dropped).
Never add the parts Z-Anatomy marks non-commercial (the inner ear models and the Lissie Cowley kidney).
"""
import os
import re
import sys

import bpy

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "models")
MODELS = {
    "lungs": ["Superior lobe of right lung", "Middle lobe of right lung", "Inferior lobe of right lung",
              "Superior lobe of left lung", "Inferior lobe of left lung", "Trachea"],
    "skull": ["Frontal bone", "Parietal bone.l", "Parietal bone.r", "Occipital bone", "Temporal bone.l",
              "Temporal bone.r", "Sphenoid bone", "Zygomatic bone.l", "Zygomatic bone.r", "Maxilla.l", "Maxilla.r",
              "Nasal bone.l", "Nasal bone.r", "Mandible", "Vomer", "Ethmoid bone", "Lacrimal bone.l", "Lacrimal bone.r",
              "Palatine bone.l", "Palatine bone.r", "Inferior nasal concha bone.l", "Inferior nasal concha bone.r"],
    "abdomen": ["Liver", "Gallbladder", "Stomach", "Pancreas", "Spleen", "Duodenum", "Ascending colon",
                "Transverse colon", "Descending colon", "Sigmoid colon"],
    "arm": ["Clavicle.r", "Scapula.r", "Humerus.r", "Radius.r", "Ulna.r"],
    # the "types" videos (anatomy/types.py): the knee with its ligaments and menisci, the shoulder with the cuff
    "knee": ["Femur.r", "Tibia.r", "Fibula.r", "Patella.r", "Anterior cruciate ligament.r",
             "Posterior cruciate ligament.r", "Medial meniscus.r", "Lateral meniscus.r",
             "Superficial part of tibial collateral ligament.r", "Fibular collateral ligament.r"],
    "shoulder": ["Clavicle.r", "Scapula.r", "Humerus.r", "Supraspinatus muscle.r", "Infraspinatus muscle.r",
                 "Teres minor muscle.r", "Subscapularis muscle.r", "Glenoid labrum.r", "Acromioclavicular ligament.r",
                 "First rib.r", "Manubrium of sternum"],
    # fmt-types-05/06: the forearm and hand in place together (Colles', Smith's, nightstick, a child's forearm); the
    # old "arm" model predates the baked transforms, so each of its parts sits at the origin
    "forearm": ["Humerus.r", "Radius.r", "Ulna.r"],
    # fmt-types-07 (headaches): the skull with every bone in place (the old "skull" model has each at the origin)
    "head": ["Frontal bone", "Parietal bone.l", "Parietal bone.r", "Occipital bone", "Temporal bone.l",
             "Temporal bone.r", "Sphenoid bone", "Zygomatic bone.l", "Zygomatic bone.r", "Maxilla.l", "Maxilla.r",
             "Nasal bone.l", "Nasal bone.r", "Mandible", "Vomer", "Ethmoid bone", "Lacrimal bone.l", "Lacrimal bone.r",
             "Palatine bone.l", "Palatine bone.r"],
}

# larger regions, picked by name pattern (right side unless both sides read better); never ligaments or markers
PATTERNS = {
    "leg": r"^(Femur|Patella|Tibia|Fibula|Talus|Calcaneus|Navicular bone|Cuboid bone|(Medial|Intermediate|Lateral) cuneiform bone|(First|Second|Third|Fourth|Fifth) metatarsal bone|(Proximal|Middle|Distal) phalanx of \w+ finger of foot)\.r$",
    "pelvis": r"^(Hip bone\.[lr]|Sacrum|Coccyx|Vertebra L5)$",
    "spine": r"^(Atlas \(C1\)|Axis \(C2\)|Vertebra [CTL]\d+|Sacrum|Coccyx)$",
    "chest": r"^(Manubrium of sternum|Body of sternum|Xiphoid process|(First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth) rib\.[lr]|Costal cartilage of \w+ rib\.[lr])$",
    "hand": r"^((Scaphoid|Lunate|Triquetrum|Pisiform|Trapezium|Trapezoid|Capitate|Hamate) bone|(First|Second|Third|Fourth|Fifth) metacarpal bone|(Proximal|Middle|Distal) phalanx of \w+ finger of hand)\.r$",
    "eye": r"^(Sclera|Cornea|Iris|Lens|(Superior|Inferior|Medial|Lateral) rectus muscle|(Superior|Inferior) oblique muscle)\.r$",
    "thigh": r"^((Gluteus maximus|Gluteus medius|Rectus femoris|Vastus lateralis|Vastus medialis|Sartorius|Gracilis|Semimembranosus|Semitendinosus|Soleus|Tibialis anterior) muscle|Adductor longus|Tensor fasciae latae|Femur|Patella|Tibia|Fibula|Hip bone)\.r$",
    "teeth": r"^(Upper|Lower) (medial incisor|lateral incisor|canine|first premolar|second premolar|first molar tooth|second molar tooth)\.[lr]$",
    # dd-brain-anger (anatomy/cinematic.py): every gyrus of the cortex, the cerebellum and brainstem as the glass
    # shell, and the deep structures that light up inside it
    "brain": r"^(?!.*(artery|vein|nerve|auricle|Tentorium|[Bb]ranch|bronch|palate|eyeball|kidney|testis))"
             r"([^.]*(gyrus|gyri|lobule|pole)\b[^.]*|Cuneus|Precuneus|Insula \(.*|Amygdaloid body|Hippocampus|Hypothalamus|"
             r"Adenohypophysis|Neurohypophysis|Thalamus|Corpus callosum|Caudate nucleus|Putamen|Fornix|Midbrain|Pons|"
             r"Medulla oblongata|Optic chiasm|Culmen|Declive|Folium of vermis|Tuber of vermis|Pyramis of vermis|"
             r"Uvula of vermis|Nodule of vermis|Lingula of cerebellum|Central lobule|Flocculus|Tonsil of cerebellum|"
             r"(Inferior|Superior) colliculus)(\.[lr])?$",
    # its stress-response shot: the adrenal glands (the atlas kidney is adapted from Lissie Cowley's CC BY-NC model,
    # so it's never extracted; render/brain_scene.py builds a plain kidney shape under each gland instead)
    "adrenal": r"^Suprarenal gland\.[lr]$",
    # fmt-types-148 (every way your shoulder moves): the right shoulder with every prime mover the video names, the
    # deltoid's three parts, the four cuff muscles, the pectoralis major's three heads and the latissimus dorsi, over the
    # arm's bones, the collarbone, the blade and the ribcage they pull on
    "shoulder_mm": r"^(Clavicle|Scapula|Humerus|Radius|Ulna)\.r$|^(Acromial|Clavicular|Scapular spinal) part of deltoid muscle\.r$"
                   r"|^(Supraspinatus|Infraspinatus|Teres minor|Subscapularis|Latissimus dorsi) muscle\.r$"
                   r"|^((Clavicular|Sternocostal) head|Abdominal part) of pectoralis major muscle\.r$"
                   r"|^(Manubrium of sternum|Body of sternum|Xiphoid process)$|^(First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth) rib\.r$"
                   r"|^Vertebra T([1-9]|1[0-2])$",
}
# "Diagnose this" in the gray studio (anatomy/diagnose.py, fmt-diagnose-09 on): the bones of a region with the muscles
# and tendons its cases ask about. Atlas names without "muscle"/"ligament" are renamed (RENAME) so the scenes' kind_of
# gives them the right material; the parts keep the same meshes and places.
DIAGNOSE = {
    "elbow": ["Humerus.r", "Radius.r", "Ulna.r", "Extensor carpi radialis brevis.r", "Extensor carpi radialis longus.r",
              "Flexor carpi radialis.r", "Brachioradialis muscle.r"],
    "foot": ["Tibia.r", "Fibula.r", "Plantar aponeurosis.r", "Calcaneal tendon.r"],
    "hamstring": ["Hip bone.r", "Femur.r", "Patella.r", "Tibia.r", "Fibula.r", "Semitendinosus muscle.r",
                  "Semimembranosus muscle.r", "Long head of biceps femoris.r", "Short head of biceps femoris.r",
                  "Rectus femoris muscle.r", "Medial head of gastrocnemius.r", "Lateral head of gastrocnemius.r"],
    "neck": ["Clavicle.r", "Scapula.r", "Humerus.r", "First rib.r", "Manubrium of sternum",
             "Ascending part of trapezius muscle.r", "Transverse part of trapezius muscle.r",
             "Descending part of trapezius muscle.r", "Supraspinatus muscle.r", "Acromial part of deltoid muscle.r",
             "Clavicular part of deltoid muscle.r", "Scapular spinal part of deltoid muscle.r"],
}
# Z-Anatomy swaps the trapezius's parts: its "Ascending part" is the one from the skull to the collarbone (the upper,
# descending fibres) and its "Descending part" is the lower one, so they get plain names here
RENAME = {"Ascending part of trapezius muscle.r": "Upper trapezius muscle.r",
          "Transverse part of trapezius muscle.r": "Middle trapezius muscle.r",
          "Descending part of trapezius muscle.r": "Lower trapezius muscle.r",
          "(Abdominal part of pectoralis major muscle).r": "Abdominal part of pectoralis major muscle.r",  # (the atlas's
          # brackets: the regex for shoulder_mm never matched it)
          "Extensor carpi radialis brevis.r": "Extensor carpi radialis brevis muscle.r",
          "Extensor carpi radialis longus.r": "Extensor carpi radialis longus muscle.r",
          "Flexor carpi radialis.r": "Flexor carpi radialis muscle.r",
          "Plantar aponeurosis.r": "Plantar aponeurosis ligament.r",
          "Calcaneal tendon.r": "Calcaneal tendon.r",
          "Long head of biceps femoris.r": "Long head of biceps femoris muscle.r",
          "Short head of biceps femoris.r": "Short head of biceps femoris muscle.r",
          "Medial head of gastrocnemius.r": "Medial head of gastrocnemius muscle.r",
          "Lateral head of gastrocnemius.r": "Lateral head of gastrocnemius muscle.r"}
MODELS.update(DIAGNOSE)
# fmt-types-50 (Top 5 emergencies, rebuilt Dec 5, 2026): real soft-tissue organs instead of drawn straps. The atlas
# draws vessels and the oesophagus as curves; each is saved as its tube (a mesh, same name) and its centre line
# ("<name> path": a mesh of edges only, in order along the curve, one per spline) so a scene can run blood along it.
EMERGENCY = {
    "airway": ["Trachea", "Thyroid cartilage", "Cricoid cartilage", "Epiglottis", "Hyoid bone", "Tongue",
               "Arytenoid cartilage.l", "Arytenoid cartilage.r", "Corniculate cartilage.l", "Corniculate cartilage.r",
               "Median thyrohyoid ligament", "Soft palate", "Uvula of palate", "Mandible", "Oesophagus",
               "Atlas (C1)", "Axis (C2)", "Vertebra C3", "Vertebra C4", "Vertebra C5", "Vertebra C6", "Vertebra C7",
               "Vertebra T1", "Vertebra T2"],
    "heart_vessels": ["Right atrium", "Right ventricle", "Left atrium", "Left ventricle", "Pulmonary trunk",
                      "Ascending aorta", "Aortic arch", "Superior vena cava", "Inferior vena cava (thoracic part)",
                      "Left pulmonary artery", "Right pulmonary artery", "Left coronary artery",
                      "Anterior interventricular artery", "Circumflex artery of heart", "Right coronary artery",
                      "Right inferolateral branch of right coronary artery", "Coronary sinus"],
    "brain_arteries": ["Internal carotid artery.l", "Middle cerebral artery (M1-segment).l",
                       "Insular branches of middle cerebral artery (M2-segment).l", "Middle cerebral artery (M3 segment).l",
                       "Prefrontal artery.l", "Artery of precentral sulcus.l", "Artery of central sulcus.l",
                       "Parietal branches of middle cerebral artery.l", "Posterior parietal artery.l",
                       "Temporal branches of middle cerebral artery.l", "Anterior cerebral artery.l",
                       "Posterior cerebral artery.l", "Posterior communicating artery.l", "Basilar artery",
                       "Vertebral artery.l"],
}
MODELS.update(EMERGENCY)
# fmt-types-144 rebuilt (Dec 21): the right eye's surroundings in detail, the face's skin (the "Regions of human body"
# shells: the orbital region carries the eyelids), the whole lacrimal apparatus, the nose's lining and its inferior
# concha, the bones around them. The skin shells and the nasal mucosa are drawn by modifiers in the atlas (subdivision,
# a mirror), so their meshes are saved as evaluated, without the solidify shell or boolean cuts (BAKED).
TEARS = {
    "tears": ["Orbital region.r", "Infra-orbital region.r", "Nasal region.r", "Nasal region.l", "Frontal region.r",
              "Zygomatic region.r", "Buccal region.r", "Nasolabial sulcus.r", "Eyebrow.r", "Hairs of eyebrow.r",
              "Eyelashes.r", "Eyelashes.l", "Lacrimal gland.r", "Lacrimal canaliculus.r",
              "Ampulla of lacrimal canaliculus.r", "Lacrimal sac.r", "Nasolacrimal duct.r",
              "Inferior nasal concha bone.r", "Mucosa of nasal cavity", "Nasal septal cartilage", "Maxilla.r",
              "Lacrimal bone.r", "Nasal bone.r", "Zygomatic bone.r", "Frontal bone", "Ethmoid bone",
              "Palpebral part of orbicularis oculi.r", "Superior tarsus.r", "Inferior tarsus.r"],
}
MODELS.update(TEARS)
BAKED = {"tears"}

# fmt-types-162 to 168 (the sequels of 148, "every way your X moves"): each joint with the prime movers the videos
# name. Atlas muscles named without "muscle" get it added (MOVES_RENAME), so kind_of gives them the muscle material.
R = lambda *names: [n + ".r" for n in names]
MOVES = {
    # hip, knee, ankle and foot (162, 165, 166): the right leg with the pelvis and lower spine its muscles pull from
    "leg_mm": ["Hip bone.r", "Hip bone.l", "Sacrum", "Coccyx", "Vertebra L1", "Vertebra L2", "Vertebra L3",
               "Vertebra L4", "Vertebra L5"]
              + R("Psoas major", "Iliacus muscle", "Gluteus maximus muscle", "Gluteus medius muscle",
                  "Gluteus minimus muscle", "Piriformis muscle", "Superior gemellus muscle", "Inferior gemellus muscle",
                  "Obturator internus", "Obturator externus", "Quadratus femoris muscle", "Adductor longus",
                  "Adductor brevis", "Adductor magnus", "Pectineus muscle", "Gracilis muscle", "Tensor fasciae latae",
                  "Sartorius muscle", "Rectus femoris muscle", "Vastus lateralis muscle", "Vastus medialis muscle",
                  "Vastus intermedius muscle", "Long head of biceps femoris", "Short head of biceps femoris",
                  "Semitendinosus muscle", "Semimembranosus muscle", "Popliteus muscle", "Medial head of gastrocnemius",
                  "Lateral head of gastrocnemius", "Soleus muscle", "Tibialis anterior muscle",
                  "Tibialis posterior muscle", "Fibularis longus muscle", "Fibularis brevis muscle",
                  "Extensor digitorum longus", "Extensor hallucis longus", "Flexor digitorum longus",
                  "Flexor hallucis longus", "Calcaneal tendon"),
    # wrist, forearm and elbow (163, 168): the right arm with every forearm prime mover, the biceps, brachialis,
    # brachioradialis and triceps
    "arm_mm": R("Scapula", "Clavicle", "Humerus", "Long head of biceps brachii", "Short head of biceps brachii",
                "Brachialis muscle", "Brachioradialis muscle", "Coracobrachialis muscle", "Long head of triceps brachii",
                "Lateral head of triceps brachii", "Medial head of triceps brachii", "Anconeus muscle", "Supinator",
                "Superficial head of pronator teres", "Deep head of pronator teres", "Pronator quadratus",
                "Flexor carpi radialis", "Humeral head of flexor carpi ulnaris", "Ulnar head of flexor carpi ulnaris",
                "Palmaris longus muscle", "Extensor carpi radialis longus", "Extensor carpi radialis brevis",
                "Humeral head of extensor carpi ulnaris", "Ulnar head of extensor carpi ulnaris"),
    # the neck (164): skull, neck bones and both sides' neck muscles
    "neck_mm": ["Atlas (C1)", "Axis (C2)", "Vertebra C3", "Vertebra C4", "Vertebra C5", "Vertebra C6", "Vertebra C7",
                "Vertebra T1", "Vertebra T2", "Vertebra T3", "Manubrium of sternum", "Hyoid bone"]
               + [n + s for s in (".l", ".r") for n in ("Clavicle", "First rib", "Scapula", "Sternocleidomastoid muscle",
                                                       "Splenius capitis muscle", "Splenius colli muscle",
                                                       "Descending part of trapezius muscle", "Scalenus anterior muscle",
                                                       "Scalenus medius muscle", "Scalenus posterior muscle",
                                                       "Levator scapulae", "Longus colli muscle", "Longus capitis muscle")],
    # the spine and trunk (167): the whole spine, pelvis and ribcage with the abdominal wall and the back's columns
    "trunk_mm": ["Sacrum", "Coccyx", "Manubrium of sternum", "Body of sternum", "Xiphoid process"]
                + [n + s for s in (".l", ".r") for n in ("Hip bone", "Rectus abdominis muscle",
                                                        "External abdominal oblique muscle",
                                                        "Internal abdominal oblique muscle", "Quadratus lumborum muscle",
                                                        "Iliocostalis lumborum muscle", "Iliocostalis thoracis muscle",
                                                        "Longissimus thoracis muscle", "Spinalis thoracis muscle")],
    # set 3 (173-176, Dec 25): the thumb's and the fingers' movers over the forearm and hand bones
    "hand_mm": R("Humerus", "Radius", "Ulna", "Flexor pollicis longus", "Superficial head of flexor pollicis brevis",
                 "Deep head of flexor pollicis brevis", "Extensor pollicis longus", "Extensor pollicis brevis",
                 "Abductor pollicis longus", "Abductor pollicis brevis", "Oblique head of adductor pollicis",
                 "Transverse head of adductor pollicis", "Opponens pollicis muscle",
                 "Humero-ulnar head of flexor digitorum superficialis", "Radial head of flexor digitorum superficialis",
                 "Flexor digitorum profundus", "Extensor digitorum", "Extensor indicis", "Extensor digiti minimi",
                 "Dorsal interossei muscles of hand", "Palmar interossei muscles", "Lumbrical muscles of hand",
                 "Abductor digiti minimi of hand", "Flexor digiti minimi of hand",
                 "Opponens digiti minimi muscle of hand"),
    # the shoulder blade (174): its movers between the skull, neck, back, ribs and the blade, the arm hanging from it
    "scapula_mm": ["Manubrium of sternum", "Body of sternum", "Xiphoid process"]
                  + R("Clavicle", "Scapula", "Humerus", "Radius", "Ulna", "Ascending part of trapezius muscle",
                      "Transverse part of trapezius muscle", "Descending part of trapezius muscle", "Levator scapulae",
                      "Rhomboid major muscle", "Rhomboid minor muscle", "Serratus anterior muscle",
                      "Pectoralis minor muscle"),
    # the jaw (175): the skull, teeth and hyoid with both sides' chewing muscles and the ones under the chin
    "jaw_mm": ["Hyoid bone", "Atlas (C1)", "Axis (C2)"]
              + [n + s for s in (".l", ".r") for n in ("Superficial part of masseter", "Deep part of masseter",
                                                      "Temporalis muscle", "Medial pterygoid muscle",
                                                      "Superior head of lateral pterygoid muscle",
                                                      "Inferior head of lateral pterygoid muscle",
                                                      "Anterior belly of digastric muscle",
                                                      "Posterior belly of digastric muscle", "Geniohyoid muscle",
                                                      "Mylohyoid muscle", "Articular disc of temporomandibular joint")],
    # samples 177 and 178 (Dec 26): the arm going overhead with every mover in one file (the deltoid and
    # supraspinatus of shoulder_mm, the trapezius and serratus of scapula_mm), and the whole spine under the skull
    # with the ribcage and pelvis, bones only
    "abduct_mm": ["Manubrium of sternum", "Body of sternum", "Xiphoid process"]
                 + R("Clavicle", "Scapula", "Humerus", "Radius", "Ulna", "Ascending part of trapezius muscle",
                     "Transverse part of trapezius muscle", "Descending part of trapezius muscle",
                     "Serratus anterior muscle", "Supraspinatus muscle", "Acromial part of deltoid muscle",
                     "Clavicular part of deltoid muscle", "Scapular spinal part of deltoid muscle"),
    "spine_mm": ["Sacrum", "Coccyx", "Manubrium of sternum", "Body of sternum", "Xiphoid process", "Hip bone.l",
                 "Hip bone.r"],
    # chest and back (189, 190, Dec 30): the pectoralis major's three parts and the pectoralis minor in front, the
    # latissimus dorsi, trapezius and rhomboids behind, over the ribcage, the blade and the whole arm with its hand
    "girdle_mm": ["Manubrium of sternum", "Body of sternum", "Xiphoid process"]
                 + R("Clavicle", "Scapula", "Humerus", "Radius", "Ulna", "Clavicular head of pectoralis major muscle",
                     "Sternocostal head of pectoralis major muscle", "(Abdominal part of pectoralis major muscle)",
                     "Pectoralis minor muscle", "Serratus anterior muscle", "Latissimus dorsi muscle",
                     "Teres major muscle", "Ascending part of trapezius muscle", "Transverse part of trapezius muscle",
                     "Descending part of trapezius muscle", "Rhomboid major muscle", "Rhomboid minor muscle"),
}
MODELS.update(MOVES)
MOVES_RENAME = {n: n[:-2] + " muscle" + n[-2:] for m in MOVES.values() for n in m
                if n.endswith((".l", ".r")) and "muscle" not in n.lower()
                and not re.match(r"^(Hip bone|Sacrum|Scapula|Clavicle|Humerus|First rib|Calcaneal tendon|Adductor longus|Tensor fasciae latae|Radius|Ulna|Articular disc)", n)}

for name, pat in PATTERNS.items():
    MODELS[name] = sorted(o.name for o in bpy.data.objects if o.type == "MESH" and re.match(pat, o.name)
                          and max(o.dimensions) > 0.005)
MODELS["forearm"] += MODELS["hand"]
MODELS["elbow"] += MODELS["hand"]
FOOT = [n for n in MODELS["leg"] if n not in ("Femur.r", "Patella.r", "Tibia.r", "Fibula.r")]
MODELS["foot"] += FOOT
MODELS["hamstring"] += FOOT
MODELS["neck"] += MODELS["head"] + [n for n in MODELS["spine"] if re.match(r"^(Atlas|Axis|Vertebra C|Vertebra T[1-6]$)", n)]
MODELS["brain_arteries"] += [n for n in MODELS["brain"] if n.endswith(".l")]  # the left hemisphere it feeds
MODELS["leg_mm"] += MODELS["leg"]
MODELS["arm_mm"] += ["Radius.r", "Ulna.r"] + MODELS["hand"]
MODELS["neck_mm"] += MODELS["head"]
MODELS["trunk_mm"] += MODELS["spine"] + MODELS["chest"]
MODELS["hand_mm"] += MODELS["hand"]
MODELS["scapula_mm"] += MODELS["head"] + [n for n in MODELS["spine"] if re.match(r"^(Atlas|Axis|Vertebra [CT])", n)] \
    + [n for n in MODELS["chest"] if n.endswith(".r")]
MODELS["jaw_mm"] += MODELS["head"] + MODELS["teeth"]
MODELS["abduct_mm"] += MODELS["head"] + [n for n in MODELS["spine"] if re.match(r"^(Atlas|Axis|Vertebra [CT])", n)] \
    + [n for n in MODELS["chest"] if n.endswith(".r")]
MODELS["spine_mm"] += MODELS["head"] + MODELS["spine"] + MODELS["chest"]
MODELS["girdle_mm"] += MODELS["head"] + [n for n in MODELS["spine"] if re.match(r"^(Atlas|Axis|Vertebra [CTL])", n)] \
    + MODELS["chest"] + MODELS["hand"] + ["Clavicle.l"]  # (both sides' ribs: the right half alone read as half a body)
for _m in MOVES:
    MODELS[_m] = list(dict.fromkeys(MODELS[_m]))


def tube_and_path(c):
    """A curve (vessel, oesophagus) as its tube mesh and its centre line, both in world coordinates."""
    name = c.name
    c.name = name + " (curve)"
    dg = bpy.context.evaluated_depsgraph_get()
    tube = bpy.data.objects.new(name, bpy.data.meshes.new_from_object(c.evaluated_get(dg)))
    tube.data.transform(c.matrix_world)
    bare = c.copy()
    bare.data = c.data.copy()
    bare.data.bevel_depth, bare.data.extrude, bare.data.bevel_mode = 0.0, 0.0, "ROUND"
    bare.data.bevel_object = None
    bare.data.taper_object = None
    bpy.context.scene.collection.objects.link(bare)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    path = bpy.data.objects.new(name + " path", bpy.data.meshes.new_from_object(bare.evaluated_get(dg)))
    path.data.transform(c.matrix_world)
    bpy.data.objects.remove(bare)
    return tube, path

only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.context.view_layer.update()
for name, wanted in MODELS.items():
    if only and name not in only:
        continue
    keep = []
    for n in wanted:
        o = bpy.data.objects.get(n)
        if o is not None and o.type == "CURVE" and name in EMERGENCY:
            tube, path = tube_and_path(o)
            keep += [tube, path]
            continue
        if o is None or o.type != "MESH":
            sys.stderr.write("MISSING %s/%s\n" % (name, n))
            continue
        keep.append(o)
    for o in keep:
        if name in EMERGENCY and o.users_collection == ():  # a curve's tube or path: already in world coordinates
            continue
        # bake the full world transform into the mesh: some atlas parts carry a hidden delta scale (x10) that a
        # plain copy of the object transform loses, shrinking them to a tenth of their size
        mw = o.matrix_world.copy()
        if name in BAKED and o.modifiers:  # the evaluated mesh, without the shell or cuts
            for md in o.modifiers:
                if md.type in ("SOLIDIFY", "BOOLEAN"):
                    md.show_viewport = md.show_render = False
            bpy.context.view_layer.update()
            o.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.parent = None
        o.constraints.clear()
        o.modifiers.clear()
        o.data = o.data.copy()
        o.data.transform(mw)
        o.delta_location, o.delta_rotation_euler, o.delta_scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
        o.matrix_world = mw.Identity(4)
        if name in MOVES and o.name in MOVES_RENAME:
            o.name = MOVES_RENAME[o.name]
        if name in ("scapula_mm", "abduct_mm", "girdle_mm") and o.name in RENAME:  # the trapezius's parts by where they are (see RENAME)
            o.name = RENAME[o.name]
        if name in DIAGNOSE and o.name in RENAME:
            o.name = RENAME[o.name]
    # (the atlas's "Cross Section X/Y/Z" cutting planes come along into some files; scenes skip them by name)
    bpy.data.libraries.write(os.path.join(OUT, name + ".blend"), set(keep) | {o.data for o in keep},
                             fake_user=True, compress=True)
    sys.stderr.write("SAVED %s %d parts\n" % (name, len(keep)))
