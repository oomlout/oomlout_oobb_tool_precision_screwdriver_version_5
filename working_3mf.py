"""Build Bambu projects while retaining the screwdriver's registered colour bands."""
import argparse
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile
import numpy as np
import trimesh
import catalogue

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'components/print_profiles'))
from print_projects import publish_print_projects, slice_print_projects
from print_project_readmes import update_print_links
from project_summary import SummaryPlate

COLOURS = ['#000000', '#00B1B7', '#388E3C', '#7B3F00', '#F57C00', '#D32F2F', '#FBC02D', '#1976D2', '#7B1FA2', '#757575', '#FFFFFF']
CORE = '{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'


def make_template():
    source = ROOT / 'source_file/print_profiles/default.3mf'
    target = ROOT / 'source_file/print_profiles/colours.3mf'
    with ZipFile(source) as z:
        entries = [(item, z.read(item.filename)) for item in z.infolist()]
    with ZipFile(target, 'w', ZIP_DEFLATED) as z:
        for item, data in entries:
            if item.filename == 'Metadata/project_settings.config':
                data = json.loads((ROOT / 'source_file/print_profiles/colour_settings.json').read_bytes())
                for key, value in list(data.items()):
                    if isinstance(value, list) and len(value) == 5 and not key.startswith('machine_'):
                        data[key] = [value[0]] * len(COLOURS)
                    elif isinstance(value, list) and len(value) == 9 and (key.startswith('filament_') or key.startswith('nozzle_temperature')):
                        data[key] = [value[0]] * len(COLOURS) + value[5:]
                data['flush_volumes_matrix'] = ['0' if i == j else '300' for i in range(len(COLOURS)) for j in range(len(COLOURS))]
                data['flush_volumes_vector'] = ['140'] * (2 * len(COLOURS))
                data['different_settings_to_system'] = data['different_settings_to_system'][:1] + [''] * (len(COLOURS) + 1)
                data['filament_colour'] = COLOURS
                data['default_filament_colour'] = COLOURS
                data['filament_multi_colour'] = COLOURS
                data = json.dumps(data, separators=(',', ':')).encode()
            z.writestr(item, data)
    return target


def band_parts(path):
    with ZipFile(path) as z:
        model = ET.fromstring(z.read('3D/3dmodel.model'))
        config = ET.fromstring(z.read('Metadata/Slic3r_PE_model.config'))
    colours = [x.get('displaycolor')[:7].upper() for x in model.findall(f'{CORE}resources/{CORE}basematerials/{CORE}base')]
    mesh = model.find(f'{CORE}resources/{CORE}object/{CORE}mesh')
    vertices = np.array([[float(v.get(a)) for a in 'xyz'] for v in mesh.find(CORE+'vertices')])
    faces = list(mesh.find(CORE+'triangles'))
    result = []
    for volume in config.findall('object/volume'):
        first, last = int(volume.get('firstid')), int(volume.get('lastid'))
        section = faces[first:last+1]
        slot = COLOURS.index(colours[int(section[0].get('p1'))]) + 1
        name = volume.find("metadata[@key='name']").get('value')
        indices = [[int(face.get(k)) for k in ('v1','v2','v3')] for face in section]
        piece = trimesh.Trimesh(vertices=vertices, faces=indices, process=True)
        result.append((name, piece, slot))
    return result


def main(**kwargs):
    part_filter = kwargs.get('filter', '')
    slicing = kwargs.get('slice_profiles', False)
    plates = []
    for folder, part in catalogue.records():
        if part_filter not in folder.name or not part.get('oobb_details'):
            continue
        source = folder / '3dpr.stl'
        mesh = trimesh.load_mesh(source)
        relative = source.relative_to(ROOT).as_posix()
        if 'diameter_bit_main' in part:
            names = ['Handle', 'Slotted lock key', 'Nut cradle', 'Bearing lifter', 'Countersunk insert']
            from working_pieces import stations
            bodies = stations(mesh)
            if len(bodies) != len(names): raise ValueError(f'Unexpected handle pieces: {folder}')
            name = f"Handle · {part['diameter_bit_main']} mm shaft"
            plates.append(SummaryPlate(part_id=folder.name, name=name, pieces=list(zip(names,bodies,strict=True)),
                source_stls=[relative], notes='Print the handle and four fitting tools in teal.', filaments=[2]*5, keep_layout=True))
        elif part.get('colour_bands'):
            name = f"{part['shape'].title()} {part['siz']} · colour-banded cap"
            pieces = band_parts(folder / '3dpr_banded.3mf')
            sources = [(folder/f'3dpr_color_{n}.stl').relative_to(ROOT).as_posix() for n in ('main','support')]
            plates.append(SummaryPlate(part_id=folder.name, name=name, pieces=[(name,mesh)], source_stls=sources,
                notes='Print face down; keep the colour bands and face marking aligned.', filaments=[2], multipart={0: pieces}, source_projects=[(folder/'3dpr_banded.3mf').relative_to(ROOT).as_posix()]))
    if not plates: raise ValueError(f'No printable design matches {part_filter}')
    indexes = publish_print_projects(repo_root=ROOT, title='OOBB precision screwdriver', plates=plates,
        template=make_template(), full_catalogue=not part_filter)
    if slicing: slice_print_projects(indexes)
    update_print_links(ROOT,indexes)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--filter', default='')
    parser.add_argument('--slice', action='store_true', dest='slice_profiles')
    main(**vars(parser.parse_args()))
