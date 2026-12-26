"""Publish every valid marking and shaft pairing from the active records."""
import csv
import json
from pathlib import Path

REPO="oomlout/oomlout_oobb_tool_precision_screwdriver_version_5"
SITE="https://oomlout.github.io/"+REPO.split("/")[1]+"/assembly/"
BASE="https://github.com/"+REPO


def options(**kwargs):
    handles=[]
    caps=[]
    for folder,part in kwargs["records"]:
        if not part.get("oobb_details"):
            continue
        identity=part["id"]
        if not (folder/"working.3mf").is_file():
            raise ValueError(f"Build printer project for {identity}")
        entry=dict(id=identity,page=f"{BASE}/tree/main/parts/{identity}",
                   project=f"{BASE}/raw/refs/heads/main/parts/{identity}/working.3mf")
        if "diameter_bit_main" in part:
            handles.append(dict(entry,shaft=part["diameter_bit_main"]))
        elif part.get("colour_bands"):
            caps.append(dict(entry,drive=part["shape"].title(),size=part["siz"],
                             filament=list(dict.fromkeys(["teal","black"]+[b["colour"] for b in part["colour_bands"]]))))
        else:
            raise ValueError(identity)
    handles.sort(key=lambda p:p["shaft"])
    caps.sort(key=lambda p:(p["drive"],float(p["size"].lstrip("T")),-len(p["size"])))
    if not handles or not caps or len({p["shaft"] for p in handles})!=len(handles) or len({(p["drive"],p["size"]) for p in caps})!=len(caps):
        raise ValueError("Check shaft diameters and cap markings")
    return handles,caps


def main(**kwargs):
    import catalogue
    kwargs.setdefault("root",catalogue.ROOT)
    root=Path(kwargs["root"])
    cfg=catalogue.config(root)
    records=catalogue.records(root)
    handles,caps=options(records=records)
    assembly=root/cfg["assembly_folder"]
    with (assembly/"selection.csv").open("w",newline="",encoding="utf-8") as file:
        writer=csv.writer(file,lineterminator="\n")
        writer.writerow(("shaft_mm","drive","marking","handle_id","cap_id","handle_project","cap_project"))
        for handle in handles:
            for cap in caps:
                writer.writerow((handle["shaft"],cap["drive"],cap["drive"]+" "+cap["size"],
                                 handle["id"],cap["id"],handle["project"],cap["project"]))
    data=dict(handles=handles,caps=caps,example=cfg["example_id"],cap=cfg["example_cap"])
    template=(root/"screwdriver_book/choose.html").read_text(encoding="utf-8")
    (assembly/"choose.html").write_text(template.replace("__CATALOGUE__",json.dumps(data).replace("<",r"\u003c")),
                                        encoding="utf-8",newline="\n")
    for folder,part in records:
        lines=["# "+part["id"],"[Part page](README.md) · [Materialised record](working.yaml)"]
        if part.get("oobb_details"):
            lines.append(f'[Editable definition](../../config/part_details/{part["id"]}/working.yaml) · [Print project](working.3mf) · [Assembly](../../assembly/README.md)')
            if "diameter_bit_main" in part:
                lines.append("Use all five pieces from this handle plate. Keep the index order when updating the plate.")
                for spec in part["printed_pieces"]:
                    lines.append(f'- [{spec["name"]}](part_{spec["index"]}/piece.yaml)')
            else:
                lines.append("Keep the marking as a string. The shell, bands and face inlay share a single origin. Preserve their coordinates and filament assignments.")
        else:
            lines.append("Purchased hardware. Keep the supplier files in source_file and the original taxonomy.")
        lines.append("Regenerate from the repository root with `python action_make_all.py`.")
        (folder/"README_AI.md").write_text("\n\n".join(lines)+"\n",encoding="utf-8")
    (root/"README_AI.md").write_text(
        "# Precision screwdriver version 3\n\n"
        "Edit config/part_details/<id>/working.yaml for a printable design and working_oomp_populate.py for the representative build and its steps. "
        "The handle choice comes from round shaft diameter. Cap markings identify the drive independently. A combination does not establish the existence or fit of a particular bit.\n\n"
        "Run `python action_make_all.py` for the full build. Populate declares the designs, working_oomp materialises the full IDs, and the catalogue rebuilds the sheets and book. "
        "working_pieces checks five print stations. working_selection publishes the selector after the printer projects. "
        "For unchanged CAD and scene inputs use `python action_generate_readmes.py`. Run `python verify_screwdriver_version_3.py` and `python -m unittest discover -s tests -q` before release.\n",
        encoding="utf-8")
    (root/cfg["version_folder"]/"README_AI.md").write_text(
        "# Version 3\n\n[Regeneration instructions](../../README_AI.md) · [Print choices](../../assembly/selection.csv)\n",
        encoding="utf-8")
