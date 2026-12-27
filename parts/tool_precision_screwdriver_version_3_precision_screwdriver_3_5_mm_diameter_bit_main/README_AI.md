# tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/working.yaml) · [Project workflow](../../README_AI.md)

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

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [First of 5 indexed pieces](part_1/)
<!-- workshop:end -->

[Part page](README.md) · [Materialised record](working.yaml)

[Editable definition](../../config/part_details/tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main/working.yaml) · [Print project](working.3mf) · [Assembly](../../assembly/README.md)

Use all five pieces from this handle plate. Keep the index order when updating the plate.

- [Handle body](part_1/piece.yaml)

- [Slotted lock key](part_2/piece.yaml)

- [Side-loading nut cradle](part_3/piece.yaml)

- [Bearing lifter](part_4/piece.yaml)

- [Countersunk insert](part_5/piece.yaml)

Regenerate from the repository root with `python action_make_all.py`.
