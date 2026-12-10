# Kaaba Courtyard — Procedural 3D Visualization with Python

A Blender Python project that procedurally builds a stylized 3D visualization of the Kaaba and its surrounding courtyard. The scene is inspired by the supplied screen recording and includes the black Kiswah-covered cuboid, gold embroidered belt and door, a two-level arcade, four minarets, circular courtyard inlays, a curved Hijr Ismail enclosure, and a stylized Maqam Ibrahim enclosure.

> **Scope and representation:** This is an educational, stylized 3D model—not a geographically or architecturally surveyed reconstruction. Decorative details are geometric and intentionally do not imitate or invent Qur'anic or religious calligraphy.

## Requirements

- Blender **4.2 or newer** (the script uses the Blender Python API and Eevee Next).
- No external Python packages or downloaded assets are required.

## Run

From the project directory:

```bash
blender --background --python kaaba_scene.py
```

The script creates an `output/` folder containing:

- `kaaba_courtyard.blend` — editable Blender scene.
- `kaaba_courtyard.png` — still render.

To also render the orbit animation as an MP4:

```bash
KAABA_RENDER_ANIMATION=1 blender --background --python kaaba_scene.py
```

To skip the still render and only save the `.blend` file:

```bash
KAABA_RENDER_STILL=0 blender --background --python kaaba_scene.py
```

On Windows PowerShell:

```powershell
$env:KAABA_RENDER_ANIMATION = "1"
blender --background --python .\kaaba_scene.py
```

## Project structure

```text
kaaba-python-visualization/
├── kaaba_scene.py
├── README.md
├── LICENSE
├── .gitignore
├── run_render.bat
├── run_render.sh
└── .github/workflows/source-check.yml
```

## What the script creates

1. **Kaaba:** black cloth body, fine panel seams, gold belt with geometric embroidery, gold door, roof trim and rain spout.
2. **Courtyard:** circular marble platform, concentric floor inlays and small marker details.
3. **Surrounding architecture:** two-level arcade, repeated arched bays, columns and four tiered minarets.
4. **Courtyard elements:** a curved low marble enclosure and a small gold-framed enclosure.
5. **Presentation:** dark night backdrop, procedural stars, warm/cool area lighting, camera and a subtle orbit animation.

## Customization

Edit the configuration constants near the top of `kaaba_scene.py` to change output resolution, frame range, FPS, or the main Kaaba dimensions. Material colors and object proportions are grouped in helper functions, making it straightforward to adjust the scene.

## Notes

- `kaaba_scene.py` is the source of truth; generated files are written under `output/`.
- The render has not been validated in this development environment because Blender is not installed here. Run the script in Blender 4.2+ to generate the `.blend` file and renders.
- This project is a visual programming exercise and is not intended for religious, architectural, or navigational use.

## License

MIT — see [LICENSE](LICENSE).
