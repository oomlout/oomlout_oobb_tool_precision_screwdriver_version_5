# tool_precision_screwdriver_version_3_label_top_phillips_000_size

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/tool_precision_screwdriver_version_3_label_top_phillips_000_size/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/tool_precision_screwdriver_version_3_label_top_phillips_000_size/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `tool_precision_screwdriver_version_3_label_top_phillips_000_size`

Input | Value
---|---
`oobb_name` | `label_top`
`shape` | `phillips`
`siz` | `000`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "tool_precision_screwdriver_version_3_label_top_phillips_000_size"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = ['3dpr.scad']
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

To rebuild from the editable definition, run `python action_make_all.py --filter tool_precision_screwdriver_version_3_label_top_phillips_000_size` from the repository root. This updates published files and can also refresh shared indexes.

**Check the result** — Check the handle bore or the cap marking against the chosen ID. Verify that the 606 bearing turns and the lock retains the bit.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml)
<!-- workshop:end -->

[Part page](README.md) · [Materialised record](working.yaml)

[Editable definition](../../config/part_details/tool_precision_screwdriver_version_3_label_top_phillips_000_size/working.yaml) · [Print project](working.3mf) · [Assembly](../../assembly/README.md)

Keep the marking as a string. The shell, bands and face inlay share a single origin. Preserve their coordinates and filament assignments.

Regenerate from the repository root with `python action_make_all.py`.
