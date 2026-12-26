"""Deterministic catalogue build, Markdown navigation and validation.

Project geometry remains in working_scad.py. Current parts_source records are the
authoritative catalogue; archives and legacy desktop automation are never scanned.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from urllib.parse import quote, unquote

import yaml

ROOT = Path(__file__).resolve().parent
START = '<!-- oobb-presentation:start -->'
END = '<!-- oobb-presentation:end -->'
NOTICE = 'AI-generated images and instructions. Errors possible.'
ORIGIN = ('This is an entirely AI-generated coding project. The generated outputs are included and usually work, '
          'but the main purpose of publishing it is to give others a starting point for modifying the project with their own AI tools.')

def config(root=ROOT):
    return json.loads((root / 'catalogue.json').read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def records(root=ROOT):
    result = []
    for path in sorted((root / 'parts').glob('*/working.yaml')):
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError(f'Linked part is not supported: {path}')
        data = yaml.safe_load(path.read_text(encoding='utf-8'))
        if not isinstance(data, dict) or data.get('id', path.parent.name) != path.parent.name:
            raise ValueError(f'Invalid canonical part metadata: {path}')
        data['id'] = path.parent.name
        result.append((path.parent, data))
    if not result:
        raise ValueError('No active part metadata')
    return result

def relative(target, page):
    return quote(os.path.relpath(target, page.parent).replace('\\', '/'), safe='/.-_')

def safe_text(value):
    return str(value).replace('|', '\\|').replace('\n', ' ')

def segment(value):
    value = str(value).replace('.', 'd')
    if value in ('', '.', '..') or re.search(r'[<>:"/\\|?*\x00-\x1f]', value) or value.endswith(' '):
        raise ValueError(f'Unsafe taxonomy: {value!r}')
    return value

def natural(path):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', path.name)]

def generated(path, body):
    block = START + '\n' + body.rstrip() + '\n' + END + '\n'
    old = path.read_text(encoding='utf-8') if path.exists() else ''
    if START in old or END in old:
        if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
            raise ValueError(f'Malformed generation markers: {path}')
        return old[:old.index(START)] + block.rstrip('\n') + old[old.index(END)+len(END):]
    return block + ('\n' + old if old else '')

def page(part, source, destination, cfg):
    root = source.parent.parent
    detail = part.get('oobb_details') or {}
    purchased = not detail
    title = part.get('name_proper') or part['id'].replace('_', ' ').title()
    summary = 'Purchased hardware referenced by this project.' if purchased else cfg['summary']
    if cfg.get('version_folder') and not purchased:
        if detail['oobb_name'] == 'label_top':
            title = f"{detail['shape'].title()} {detail['siz']} bearing cap"
            summary = "A closed, marked palm cap with a 17.07 mm seat for the 606 bearing. Fits every version 3 shaft diameter."
        else:
            title = f"Precision handle for a {detail['diameter_bit_main']} mm bit shaft"
            summary = "A 91.5 mm handle with 10 and 13 mm spanner flats for long quarter-inch hex-shank bits."
    if cfg.get("assembly_folder"):
        def link(label, target):
            return f"[{label}]({relative(target, destination)})"
        common = root / cfg["assembly_folder"] / "README.md"
        lines = ["# " + title, "", summary, ""]
        if not purchased:
            from working_selection import SITE
            lines += [f"[Choose both print files]({SITE}choose.html) · [Assembly guide]({SITE}assembly_instructions.html) · " +
                      link("PDF", common.parent / "assembly_instructions.pdf"), ""]
            lines += ["![CAD preview](" + relative(source / "3dpr_presentation.png", destination) + ")", "", NOTICE, ""]
            if part.get("colour_bands"):
                colours = dict.fromkeys(["teal", "black"] + [band["colour"] for band in part["colour_bands"]])
                lines += [link("Download the colour-banded cap (3MF)", source / "3dpr_banded.3mf"),
                          "", f"Filaments ({len(colours)}): " + ", ".join(colours) + ".",
                          "", "| Band from the palm face | Filament | Print Z (mm) |", "| --- | --- | --- |"]
                for band in part["colour_bands"]:
                    lines.append(f'| {band["role"]} | {band["colour"].title()} | {band["from_mm"]:.1f}–{band["to_mm"]:.1f} |')
                lines += ["", "Print face down. Assign teal to the shell and black to the marking. For a two-colour cap, import these two STLs together at their original coordinates.", "",
                          link("Teal shell STL", source / "3dpr_color_main.stl") + " · " + link("Black marking STL", source / "3dpr_color_support.stl"),
                          "", link("Single-colour engraved STL", source / "3dpr.stl")]
            else:
                lines += [link("Download the teal handle plate (3MF)", source / "3dpr_teal.3mf") + " · " +
                          link("Five-piece plate (STL)", source / "3dpr.stl"), "",
                          "Print the body in teal. The plate includes the slotted key, side-loading nut cradle, bearing lifter and countersunk insert."]
                lines += ["", "### Individual pieces", ""]
                for spec in part["printed_pieces"]:
                    folder = source / f'part_{spec["index"]}'
                    lines.append(f'{spec["index"]}. ' + link(spec["name"], folder) + " · " + link("STL", folder / "3dpr.stl"))
        lines += ["", link("Shared assembly guide", common) + " · " + link("Choose handles and caps", root / cfg["version_folder"] / "README.md"),
                  "", f'**OOMP ID**  \n`{part["id"]}`', "", link("Full part definition (YAML)", source / "working.yaml")]
        supplier_readme = root / "source_file" / part["id"] / "readme.md"
        if purchased and supplier_readme.is_file():
            lines += ["", link("Original hardware record", supplier_readme)]
        lines += ["", link("Part folder", source) + " · " + link("OOBB navigation", root / "navigation_oobb")]
        if not purchased:
            metadata = yaml.safe_dump(part, sort_keys=False, allow_unicode=True).rstrip()
            fence = "`" * max([3] + [len(m.group()) + 1 for m in re.finditer(r"`+", metadata)])
            lines += ["", "<details>", "<summary>Full part metadata</summary>", "", fence + "yaml",
                      metadata, fence, "", "</details>"]
        return "\n".join(lines)
    lines = [f'# {safe_text(title)}', '', NOTICE, '', '## Summary', '',
             summary, '', ORIGIN, '']
    if cfg.get("version_folder") and detail.get("oobb_name") == "label_top":
        face = source / "palm_face.png"
        if face.exists():
            lines.extend([f"![Cap marking]({relative(face, destination)})", ""])
    preview = source / '3dpr_presentation.png'
    if preview.exists():
        lines += [f'![CAD preview]({relative(preview, destination)})', '']
    lines += ['## Details', '', f"**Full OOMP ID:** `{part['id']}`", '',
              f'[Part folder]({relative(source, destination)}/) · [OOBB navigation]({relative(root / "navigation_oobb", destination)}/)', '',
              '| Field | Value |', '| --- | --- |']
    for key, value in detail.items():
        if not isinstance(value, (dict, list)) and key not in ('run_scad', 'run_solidcraft'):
            lines.append(f'| {safe_text(key.replace("_", " ").title())} | {safe_text(value)} |')
    taxonomy = [part.get(f'taxonomy_{i}') for i in range(1, 16) if part.get(f'taxonomy_{i}')]
    lines.append('| Taxonomy | ' + safe_text(' / '.join(map(str, taxonomy))) + ' |')
    metadata = yaml.safe_dump(part, sort_keys=False, allow_unicode=True).rstrip()
    fence = '`' * max(3, max((len(m[0])+1 for m in re.finditer(r'`+', metadata)), default=3))
    lines += ['', '<details>', '<summary>Full part details: all working.yaml fields</summary>', '', fence+'yaml', metadata, fence, '', '</details>', '',
              '## Parts', '', ('Purchased hardware; no printable mesh is generated for this record.' if purchased else cfg['parts']), '',
              '## Assembly', '', ('Use the hardware specification above when sourcing this item.' if purchased else cfg['assembly']), '']
    if (root/'PROJECT_GUIDE.md').exists():
        lines += [f'[Project guide and existing assembly notes]({relative(root / "PROJECT_GUIDE.md", destination)})', '']
    return '\n'.join(lines)

def navigation(root=ROOT):
    root = Path(root).resolve(); cfg = config(root); nav = root/'navigation_oobb'
    if nav.is_symlink() or (hasattr(nav,'is_junction') and nav.is_junction()):
        raise ValueError('Navigation must be an ordinary directory')
    if nav.exists():
        for p in nav.rglob('*'):
            if p.is_symlink() or (hasattr(p,'is_junction') and p.is_junction()):raise ValueError(f'Linked navigation: {p}')
            if p.is_file() and p.name not in ('README.md','oomp_id.txt'):
                if cfg.get("assembly_folder") and p.name == "3dpr.stl" and (p.parent / "oomp_id.txt").is_file():
                    continue
                raise ValueError('Archive legacy navigation before regenerating this path: '+str(p))
    leaves={}; dirs={Path('.')}; pages={}
    mesh_copies = {}
    active=records(root)
    taxonomy_paths={part['id']:Path(*[segment(part[f'taxonomy_{i}']) for i in range(1,16) if part.get(f'taxonomy_{i}') not in (None,'','default')]) for _,part in active}
    prefix_ids={identity for identity,path in taxonomy_paths.items() if any(path != other and path in other.parents for other in taxonomy_paths.values())}
    for source, part in active:
        pieces = [segment(part[f'taxonomy_{i}']) for i in range(1,16) if part.get(f'taxonomy_{i}') not in (None,'','default')]
        # Full IDs live in the two leaf files; repeating them in deep directory
        # names exceeded Windows path limits in bearing/electronics catalogues.
        leaf=Path(*pieces) if pieces else Path(part['id'])
        if part['id'] in prefix_ids:leaf=leaf/'_part'
        if leaf in leaves:raise ValueError('Duplicate navigation identity')
        leaves[leaf]=(source,part); dirs.add(leaf); dirs.update(leaf.parents)
        target=nav/leaf/'README.md'
        pages[target]=generated(target,page(part,source,target,cfg))
        pages[nav/leaf/'oomp_id.txt']=part['id']+'\n'
        if cfg.get("assembly_folder") and part.get("oobb_details"):
            mesh = source / "3dpr.stl"
            if mesh.is_file():
                mesh_copies[nav / leaf / mesh.name] = mesh
        canonical=source/'README.md';content=generated(canonical,page(part,source,canonical,cfg))
        # Older builds seeded an unedited copy of the supplier README after the
        # generated block. Keep the source available by link, but do not repeat
        # that imported table. Any changed or handwritten notes are preserved.
        supplier=root/'source_file'/part['id']/'readme.md'
        if not part.get('oobb_details') and supplier.is_file():
            before, after = content.split(END, 1)
            if after.strip() == supplier.read_text(encoding='utf-8').strip():
                content = before + END + '\n'
        pages[canonical]=content
    if any(a != b and a in b.parents for a in leaves for b in leaves):
        raise ValueError('A part taxonomy cannot also be a category')
    def collapse(child):
        while child not in leaves:
            children=[p for p in dirs if p!=Path('.') and p.parent==child]
            if len(children)!=1:break
            child=children[0]
        return leaves[child][0] if child in leaves else nav/child
    for d in sorted(dirs,key=str):
        if d in leaves:continue
        dest=nav/d/'README.md'
        lines=['# '+('OOBB navigation' if d==Path('.') else d.name.replace('_',' ')), '',f'[Canonical parts]({relative(root/"parts",dest)}/)', '']
        if d!=Path('.'):lines+=['[Parent category](../)', '']
        for child in sorted((p for p in dirs if p!=Path('.') and p.parent==d),key=natural):
            lines.append(f'- [{safe_text(child.name)}]({relative(collapse(child),dest)}/)')
        pages[dest]=generated(dest,'\n'.join(lines))
    dest=root/'README.md';discovery=collapse(Path('.'))
    hero=[]
    for source, part in sorted(leaves.values(),key=lambda item:item[1]['id'] != cfg.get('example_id')):
        if (source/'3dpr_presentation.png').exists():
            hero=[f'![Example CAD preview]({relative(source/"3dpr_presentation.png",dest)})', '',f'[Example part]({relative(source,dest)}/)', ''];break
    lines=['# '+cfg['title'],'',NOTICE,'','## Summary','',cfg['summary'],'',ORIGIN,'',*hero,'## Details','',
           f'This catalogue contains **{len(leaves)} records**. [Browse OOBB navigation]({relative(discovery,dest)}/).','',
           'Each part has one canonical folder, its full OOMP ID and complete metadata. Navigation links open folders; use GitHub’s file pane to browse the available files.','',
           '[Build and maintenance guide](CATALOGUE_BUILD.md)','',
           '## Parts','',cfg['parts'],'','## Assembly','',cfg['assembly'],'']
    if (root/'PROJECT_GUIDE.md').exists():lines+=['[Project guide and existing assembly notes](PROJECT_GUIDE.md)','']
    if cfg.get("version_folder"):
        from screwdriver_book.readmes import version_pages
        for target, body in version_pages(root, cfg, active).items():
            pages[target] = generated(target, body)
    else:
        pages[dest]=generated(dest,'\n'.join(lines))
    # Reject unowned geometry before updating the navigation markers.
    for existing in nav.rglob("*.stl"):
        if existing not in mesh_copies:
            raise ValueError(f"Archive retired navigation geometry before rebuilding: {existing}")
    # Compute and validate every page before replacing anything.
    for p,content in pages.items():
        p.parent.mkdir(parents=True,exist_ok=True)
        tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(content,encoding='utf-8')
        for attempt in range(20):
            try:
                os.replace(tmp,p)
                break
            except PermissionError:
                if attempt==19:raise
                time.sleep(0.1)
    for destination, source in mesh_copies.items():
        if not destination.exists() or sha(destination) != sha(source):
            temporary = destination.with_suffix(".stl.tmp")
            shutil.copyfile(source, temporary)
            os.replace(temporary, destination)
    if nav.exists():
        for p in nav.rglob('*'):
            if p.is_file() and p not in pages and p not in mesh_copies:
                old=p.read_text(encoding='utf-8')
                if p.name=='README.md' and (START not in old or old.split(START)[0].strip() or old.split(END)[-1].strip()):
                    raise ValueError(f'Preserve manual notes before retiring navigation: {p}')
                p.unlink()
        for p in sorted((x for x in nav.rglob('*') if x.is_dir()),key=lambda x:len(x.parts),reverse=True):
            if not any(p.iterdir()):p.rmdir()
    main_index = root / 'output/main/plates.yaml'
    if main_index.is_file():
        sys.path.insert(0, str(ROOT / 'components/print_profiles'))
        from print_project_readmes import update_print_links
        update_print_links(root, [*root.glob('parts/*/plates.yaml'), main_index])
    return {'records':len(leaves),'navigation_files':sum(p.is_file() for p in nav.rglob('*'))}

def sources(root=ROOT, part_filter=''):
    result=[]
    for source,part in records(root):
        if part_filter not in part['id'] or not part.get('oobb_details'):continue
        preferred=config(root).get('native_primary',False)
        main=source/('3dpr_solidcraft.stl' if preferred else '3dpr.stl')
        if not main.exists():raise ValueError(f'Missing production mesh: {main}')
        result.append((source,part,'3dpr',main))
        nominal=source/('true_solidcraft.stl' if preferred else 'true.stl')
        if nominal.exists():result.append((source,part,'true',nominal))
    return result

def sync_sources(root=ROOT, part_filter=''):
    # Merge deterministic metadata directly, without launching queued GUI jobs.
    paths=sorted((root/'parts_source').glob('*/working.yaml'))
    if not paths:raise ValueError('Missing parts_source catalogue')
    for p in paths:
        if part_filter not in p.parent.name:continue
        data=yaml.safe_load(p.read_text(encoding='utf-8'))
        if not isinstance(data,dict):raise ValueError(f'Invalid source: {p}')
        if data.get('id',p.parent.name)!=p.parent.name:raise ValueError(f'Source ID mismatch: {p}')
        target=root/'parts'/p.parent.name/'working.yaml';target.parent.mkdir(parents=True,exist_ok=True)
        existing=yaml.safe_load(target.read_text(encoding='utf-8')) if target.exists() else {}
        for asset in data.get("file_copy", []):
            source = root / asset["file_source"]
            destination = target.parent / asset["file_destination"]
            # Purchased hardware links its original record directly. For
            # printable parts, seed source notes only when no README exists.
            if destination.name.lower() == "readme.md" and (not data.get('oobb_details') or destination.exists()):
                continue
            if not destination.exists() or sha(source) != sha(destination):
                shutil.copy2(source, destination)
        existing.update(data);existing['id']=p.parent.name
        existing.setdefault('name_proper',p.parent.name.replace('_',' ').title())
        target.write_text(yaml.safe_dump(existing,sort_keys=False,allow_unicode=True),encoding='utf-8')

def openscad():
    exe=os.environ.get('OPENSCAD_EXE') or shutil.which('openscad.com') or shutil.which('openscad')
    if not exe:raise FileNotFoundError('Set OPENSCAD_EXE or add OpenSCAD to PATH')
    return exe

def build(part_filter='', workers=2, native=False, legacy_actions=False, populate=False, slice_profiles=False):
    root=ROOT
    os.chdir(root)
    if populate:
        import working_oomp_populate
        working_oomp_populate.main(filter=part_filter)
    import working_oomp
    working_oomp.main(catalogue_only=True, root=root, filter=part_filter)
    import working_scad
    modes=config(root).get('modes',['3dpr'])
    working_scad.main(filter=part_filter,typ='fast',save_type='none',navigation=False,overwrite=True,modes=modes,oomp_run=False,generate_stl=False)
    if native or config(root).get('native_primary'):
        import working_solidcraft
        context={'part_filter':part_filter,'modes':['3dpr','true'],'export_stl':True,'export_extras':True,'verify_solidcraft':False}
        if config(root).get('native_recipe'):context['recipe_source']=config(root)['native_recipe']
        working_solidcraft.main(solidcraft_context=context)
    exe=openscad();jobs=[]
    for source,part in records(root):
        if part_filter not in part['id'] or not part.get('oobb_details'):continue
        if config(root).get('native_primary'):continue
        output_modes = list(modes)
        if '3dpr' in modes:
            output_modes.extend('3dpr_color_' + color for color in part.get('color_parts', []))
        for mode in output_modes:
            scad=source/(mode+'.scad')
            if not scad.exists():raise ValueError(f'CAD generation failed to produce {scad}')
            jobs.append(scad)
    logs=root/'build/catalogue';logs.mkdir(parents=True,exist_ok=True)
    def export(scad):
        output=scad.with_suffix('.stl');temporary=scad.with_name(scad.stem+'.building.stl')
        log=logs/(scad.parent.name+'_'+scad.stem+'.log')
        with log.open('w',encoding='utf-8') as stream:
            result=subprocess.run([exe,'--hardwarnings','--export-format','binstl','-o',str(temporary),str(scad)],stdout=stream,stderr=subprocess.STDOUT)
        diagnostics=log.read_text(encoding='utf-8',errors='replace')
        if result.returncode or 'ERROR:' in diagnostics or 'WARNING:' in diagnostics or not temporary.exists() or temporary.stat().st_size<84:
            raise RuntimeError(f'OpenSCAD export failed: {scad}; see {log}')
        from render_parts import dimensions
        dimensions(temporary)
        os.replace(temporary,output)
        print('Exported '+str(output.relative_to(root)),flush=True)
    with ThreadPoolExecutor(max_workers=max(1,min(workers,4))) as pool:list(pool.map(export,jobs))
    if legacy_actions:
        import working_action
        working_action.main(filter=part_filter)
    import render_parts
    render_parts.main(part_filter=part_filter,workers=min(workers,2))
    import working_3mf
    working_3mf.main(filter=part_filter, slice_profiles=slice_profiles)
    build_manual(root)
    navigation(root)
    return verify(root)

def build_manual(root=ROOT):
    cfg = config(root)
    if cfg.get("version_folder"):
        from screwdriver_book.cap_faces import draw
        from screwdriver_book.instructions import publish
        for folder, part in records(root):
            if part.get("oobb_name") == "label_top":
                draw(folder)
        publish(cfg)

def verify(root=ROOT):
    root=Path(root).resolve();parts=records(root);expected={p['id'] for _,p in parts}
    txt=list((root/'navigation_oobb').rglob('oomp_id.txt'))
    if len(txt)!=len(expected) or {p.read_text().strip() for p in txt}!=expected:raise ValueError('Navigation coverage mismatch')
    printable_leaves = {p['id'] for _, p in parts if p.get("oobb_details")}
    copies = {}
    if config(root).get("assembly_folder"):
        copies = {leaf.with_name("3dpr.stl"): root / "parts" / leaf.read_text().strip() / "3dpr.stl"
                  for leaf in txt if leaf.read_text().strip() in printable_leaves}
    for target, source in copies.items():
        if not target.is_file() or sha(target) != sha(source):
            raise ValueError(f"Navigation mesh differs from production: {target}")
    for p in (root / "navigation_oobb").rglob("*"):
        if p.is_file() and p.name not in ("README.md", "oomp_id.txt") and p not in copies:
            raise ValueError(f"Unexpected navigation file: {p}")
    manifest=json.loads((root/'presentation/catalogue.json').read_text())
    rendered={r['id'] for r in manifest['renders'] if r['variant']=='3dpr'}
    printable={p['id'] for _,p in parts if p.get('oobb_details')}
    if rendered!=printable:raise ValueError(f'Render coverage mismatch: {printable-rendered}, {rendered-printable}')
    cap_ids = {part['id'] for _, part in parts if part.get('colour_bands')}
    handle_ids = {part['id'] for _, part in parts if "diameter_bit_main" in part}
    if cap_ids:
        expected_sheets = {(part_id, mode) for part_id in printable for mode in ('3dpr', 'true')}
        if {(row['id'], row['variant']) for row in manifest['renders']} != expected_sheets:
            raise ValueError('Both production and nominal sheets are required for each printable part')
    from render_parts import valid_png
    for r in manifest['renders']:
        if r['id'] in handle_ids and r['variant'] == '3dpr':
            package = f"parts/{r['id']}/3dpr_teal.3mf"
            if r.get('handle_package') != package or sha(root / package) != r.get('handle_package_sha256'):
                raise ValueError("Stale teal handle package for " + r['id'])
        if r['id'] in cap_ids and r.get('banded_source') != f"parts/{r['id']}/3dpr_banded.3mf":
            raise ValueError("Missing colour package for " + r['id'])
        for pathkey,hashkey in [('source','source_sha256'),('image','image_sha256')]:
            if sha(root/r[pathkey])!=r[hashkey]:raise ValueError('Stale artifact: '+r[pathkey])
        if r.get("banded_source") and sha(root / r["banded_source"]) != r["banded_sha256"]:
            raise ValueError("Stale colour package or preview: " + r["id"])
        if not valid_png(root/r['image'],(1600,1000)):raise ValueError('Invalid PNG')
    pages=[root/'README.md',*(s/'README.md' for s,_ in parts),*(root/'navigation_oobb').rglob('README.md')]
    cfg = config(root)
    if cfg.get("version_folder"):
        version = root / cfg["version_folder"]
        pages.append(version / "README.md")
        pages.append(root / "README_AI.md")
        pages.extend((root / "parts").glob("*/README_AI.md"))
        pages.extend((root / "parts").glob("*/part_*/README.md"))
        assembly = root / cfg["assembly_folder"]
        pages.append(assembly / "README.md")
        manual = json.loads((assembly / "assembly_manifest.json").read_text())
        validation = json.loads((assembly / "validation.json").read_text())
        for path, digest in manual["source_sha256"].items():
            if sha(root / path) != digest:
                raise ValueError(f"Stale assembly diagrams for {path}")
        if len(cfg["steps"]) != len(manual["steps"]) or any(
                any(actual.get(key) != value for key, value in definition.items())
                for definition, actual in zip(cfg["steps"], manual["steps"])):
            raise ValueError("Rebuild the assembly sequence")
        for ext in ("pdf", "html"):
            if sha(assembly / ("assembly_instructions." + ext)) != validation[ext + "_sha256"]:
                raise ValueError(f"Stale assembly {ext}")
        source_ids = {p.parent.name for p in (root / "parts_source").glob("*/working.yaml")}
        if source_ids != expected:
            raise ValueError("Source and published catalogue differ")
    links=0
    for p in pages:
        content=p.read_text(encoding='utf-8')
        block=content.split(START,1)[-1].split(END,1)[0]
        # YAML metadata can contain arbitrary Markdown-like strings; it is not navigation.
        block=re.sub(r'<details>.*?</details>','',block,flags=re.S)
        for match in re.finditer(r'!?\[[^\]]*\]\(([^)]+)\)',block):
            url=unquote(match[1]).split('#',1)[0]
            if not url or '://' in url:continue
            target=(p.parent/url).resolve()
            if not target.is_relative_to(root) or not target.exists():raise ValueError(f'Broken link: {p}: {url}')
            links+=1
    result={'records':len(parts),'printable_parts':len(printable),'render_sheets':len(manifest['renders']),'navigation_files':sum(p.is_file() for p in (root/'navigation_oobb').rglob('*')),'checked_links':links}
    (root/'presentation/validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
    return result

def cli(populate_default=False):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['build','docs','render','verify'],nargs='?',default='build')
    parser.add_argument('--filter',default='')
    parser.add_argument('--workers',type=int,default=2,choices=[1,2,3,4])
    parser.add_argument('--native',action='store_true')
    parser.add_argument('--legacy-actions',action='store_true')
    parser.add_argument('--populate',action='store_true',default=populate_default,help='Explicitly rerun the catalogue definition before building')
    parser.add_argument('--slice',action='store_true',help='Validate all delivered plates in Bambu Studio')
    a=parser.parse_args()
    if a.command=='build':build(a.filter,a.workers,a.native,a.legacy_actions,a.populate,a.slice)
    elif a.command=='docs':navigation()
    elif a.command=='verify':verify()
    else:
        import render_parts
        render_parts.main(part_filter=a.filter,workers=min(a.workers,2))
        build_manual()
        navigation()
        verify()

if __name__=='__main__':cli()
