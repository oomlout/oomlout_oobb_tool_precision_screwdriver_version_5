"""Rebuild the guide and navigation with verified existing geometry and views."""
import json
import yaml
import catalogue
from screwdriver_book.instructions import publish_outputs


def main(**kwargs):
    root=catalogue.ROOT
    cfg=catalogue.config(root)
    output=root/cfg["assembly_folder"]
    data=json.loads((output/"assembly_manifest.json").read_bytes())
    for path,expected in data["source_sha256"].items():
        if catalogue.sha(root/path)!=expected:
            raise ValueError(f"Rebuild the assembly views for {path}")
    if (cfg["style"]!=data["style"] or len(cfg["steps"])!=len(data["steps"])
            or any(actual.get(k)!=v for actual,step in zip(data["steps"],cfg["steps"]) for k,v in step.items())
            or any("parts/"+key+"/3dpr" not in " ".join(data["source_sha256"]) for key in (cfg["example_id"],cfg["example_cap"]))):
        raise ValueError("Assembly changed. Run action_make_all.py")
    for folder,record in catalogue.records(root):
        if not record.get("oobb_details"):
            continue
        source=yaml.safe_load((root/"config/part_details"/record["id"]/"working.yaml").read_bytes())
        if any(record.get(k)!=v for k,v in source.items()):
            raise ValueError(f"Rebuild changed design {folder.name}")
    data["book"]=cfg["book"]
    publish_outputs(cfg=cfg,output=output,data=data)
    catalogue.navigation(root)
    return catalogue.verify(root)


if __name__=="__main__":
    main()
    import working_showcase
    working_showcase.main()
