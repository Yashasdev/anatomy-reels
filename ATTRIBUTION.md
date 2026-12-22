# Credits and licenses

## 3D anatomy models (assets/models/)
Extracted from **Z-Anatomy, the libre 3D atlas of anatomy** (https://github.com/Z-Anatomy/Models-of-human-anatomy),
licensed **CC BY-SA 4.0**, which is based on **BodyParts3D, © The Database Center for Life Science**, licensed
**CC BY-SA 2.1 Japan**. The extracted files are adaptations and are shared under **CC BY-SA 4.0**.
Never use the parts Z-Anatomy marks as non-commercial (the "Anatomy of the Inner Ear" and the Lissie Cowley
kidney models): this channel can earn money.

Every video's caption carries: "3D model: Z-Anatomy / BodyParts3D (CC BY-SA 4.0)".

`tears.blend` (Dec 21, 2026, fmt-types-144): the same atlas's face skin regions, eyelashes, lacrimal apparatus, nasal
mucosa, inferior nasal concha and nearby bones (scripts/extract_organ.py). The detailed eye (sclera, cornea, iris,
lens), the eyelid thickness, the tear drain's hollow tubes and the tear drops are built procedurally in
render/types_scene.py's "macro" block (Blender shaders and geometry, no downloaded models or textures).

## Fonts (assets/fonts/)
Inter (SIL Open Font License, LICENSE-Inter.txt); Latin Modern (GUST Font License, GUST-FONT-LICENSE.txt);
Teko and Montserrat, used by the "types" format (SIL Open Font License, OFL-Teko.txt, OFL-Montserrat.txt).

## Voice and sound
Narration by Kokoro (open-weight, Apache 2.0). Sound effects and music are synthesized in anatomy/make.py.
