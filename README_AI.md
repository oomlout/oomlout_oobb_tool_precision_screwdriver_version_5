# Precision screwdriver version 3

<!-- workshop:start -->
## Recreate the featured design

[Design](parts/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/README.md) · [Part notes](parts/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/README_AI.md) · [Edit inputs](config/part_details/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/working.yaml) · [Resolved record](parts/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/working.yaml) · [Populated record](parts_source/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/working.yaml)

Full ID `tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main`

Input | Value
---|---
`oobb_name` | `precision_screwdriver`
`diameter_bit_main` | `3.5`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = [
    '3dpr.scad',
    'part_1/3dpr.scad',
    'part_2/3dpr.scad',
    'part_3/3dpr.scad',
    'part_4/3dpr.scad',
    'part_5/3dpr.scad',
]
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

To rebuild from the editable definition, run `python action_make_all.py --filter tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main` from the repository root. This updates published files and can also refresh shared indexes.

**Check the result** — Check the handle bore or the cap marking against the chosen ID. Verify that the 606 bearing turns and the lock retains the bit. Measure the round shaft as well as the hex shank. Choose a cap that identifies the installed bit.

[Layout SCAD](parts/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/3dpr.scad) · [Layout STL](parts/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/3dpr.stl) · [Printer project](parts/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/working.3mf) · [Plate assignments](parts/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/plates.yaml) · [First of 5 indexed pieces](parts/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/part_1/)

## Rebuild the documentation

Edit the full-ID YAML in `config/part_details/` and preserve its taxonomy.

Edit [working_ai.yaml](working_ai.yaml) for descriptions, links and individual design notes. The [templates](showcase/templates/) control the layout. Install the documentation dependencies with `python -m pip install -r showcase/requirements.txt`.

Each design has its own `parts/<full-id>/README_AI.md`. Run `python working_showcase.py` to refresh the workshop sections and `python working_showcase.py --check` to detect drift. Run `python working_showcase.py --render` to rebuild the [Blender scene](showcase/workshop.blend).
<!-- workshop:end -->

Edit config/part_details/<id>/working.yaml for a printable design and working_oomp_populate.py for the representative build and its steps. The handle choice comes from round shaft diameter. Cap markings identify the drive independently. A combination does not establish the existence or fit of a particular bit.

Run `python action_make_all.py` for the full build. Populate declares the designs, working_oomp materialises the full IDs, and the catalogue rebuilds the sheets and book. working_pieces checks five print stations. working_selection publishes the selector after the printer projects. For unchanged CAD and scene inputs use `python action_generate_readmes.py`. Run `python verify_screwdriver_version_3.py` and `python -m unittest discover -s tests -q` before release.
