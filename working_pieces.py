"""Split each production plate at its five established print stations."""
from pathlib import Path
import shutil
import numpy as np
import trimesh
import yaml
import working_printed_pieces as printed


def specifications():
    pieces=[]
    pieces.append(dict(index=1,role="body",name="Handle body",x_mm=0,height_mm=91.5))
    pieces.append(dict(index=2,role="key",name="Slotted lock key",x_mm=17,height_mm=3))
    pieces.append(dict(index=3,role="cradle",name="Side-loading nut cradle",x_mm=28,height_mm=7.2))
    pieces.append(dict(index=4,role="lifter",name="Bearing lifter",x_mm=42,height_mm=2.9))
    pieces.append(dict(index=5,role="insert",name="Countersunk insert",x_mm=55,height_mm=6.75))
    return pieces


def stations(mesh):
    bodies=sorted(mesh.split(only_watertight=False),key=lambda m:m.bounds[0,0])
    for spec,body in zip(specifications(),bodies,strict=True):
        center=body.bounds.mean(axis=0)
        if not body.is_volume or not np.allclose([center[0],*body.bounds[:,2]],
                [spec["x_mm"],0,spec["height_mm"]],atol=.02):
            raise ValueError(f"Unexpected plate station for {spec['role']} at {body.bounds}")
    return bodies


def main(**kwargs):
    import catalogue
    kwargs.setdefault("root",catalogue.ROOT)
    kwargs.setdefault("filter","")
    root=Path(kwargs["root"])
    for folder,record in catalogue.records(root):
        if kwargs["filter"] not in folder.name or "diameter_bit_main" not in record:
            continue
        specs=record["printed_pieces"]
        if specs!=specifications():
            raise ValueError(f"Repopulate {folder.name}")
        rows=printed.describe(folder,specs)
        source=folder/"3dpr.stl"
        for row,body in zip(rows,stations(trimesh.load_mesh(source)),strict=True):
            leaf=folder/row["folder"]
            leaf.mkdir(exist_ok=True)
            offset=body.bounds.mean(axis=0)
            offset[2]=0
            row.update(plate_sha256=printed.digest(source),plate_origin_mm=offset.tolist())
            body.apply_translation(-offset)
            body.export(leaf/"3dpr.stl")
            exported=trimesh.load_mesh(leaf/"3dpr.stl")
            if not exported.is_volume or not np.allclose(exported.triangles,body.triangles,atol=1e-5):
                raise ValueError(f"Child mesh differs from its production plate at {leaf}")
            row["stl_sha256"]=printed.digest(leaf/"3dpr.stl")
            (leaf/"3dpr.scad").write_text('// Standalone print in mm. Edit the parent in working_scad_version_3.py.\nimport("3dpr.stl");\n',encoding="utf-8")
            (leaf/"piece.yaml").write_text(yaml.safe_dump(row,sort_keys=False),encoding="utf-8")
            shutil.copyfile(root/"assembly/render/raw"/("part_"+row["role"]+".png"),leaf/"3dpr.png")
        printed.write_exports(folder,rows)


if __name__=="__main__":
    main()
