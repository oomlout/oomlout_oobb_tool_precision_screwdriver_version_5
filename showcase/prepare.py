"""Rebuild the positioned scene geometry in build/showcase."""
import sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
part_id = "tool_precision_screwdriver_version_3_precision_screwdriver_3_5_mm_diameter_bit_main"
folder = root / "parts"/part_id
cache = root/"build/showcase"
cache.mkdir(parents=True,exist_ok=True)
import json
from screwdriver_book.instructions import assembly_meshes
config = json.loads((root/"catalogue.json").read_bytes())
cap = folder.parent / config["example_cap"]
meshes = assembly_meshes(folder/"3dpr.stl",cap/"3dpr_color_main.stl",cap/"3dpr_color_support.stl")
for key,obj in meshes.items():
    obj.export(cache/(key+".stl"))
