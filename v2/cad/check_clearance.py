"""Screen exported meshes in mm. Contact candidates need mechanical review."""
import argparse
import itertools
import json
from pathlib import Path

import manifold3d
import numpy as np
import trimesh


def solid(mesh):
    result = manifold3d.Manifold(manifold3d.Mesh(
        vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
        tri_verts=np.asarray(mesh.faces, dtype=np.uint32)))
    if result.status() != manifold3d.Error.NoError:
        raise ValueError(f"Invalid mesh: {result.status()}")
    return result


def intersections(first, second, threshold=0.5):
    hits = []
    for (name, a), (other, b) in itertools.product(first.items(), second.items()):
        if first is second and name >= other:
            continue
        lower, upper = np.array([a.bounding_box(), b.bounding_box()]).reshape(2, 2, 3).transpose(1, 0, 2)
        if np.any(lower.max(axis=0) >= upper.min(axis=0)):
            continue
        volume = (a ^ b).volume()
        if volume > threshold:
            hits.append([name, other, round(volume, 2)])
    return sorted(hits, key=lambda row: -row[2])


def motion_checks(meshes, parts, devices):
    # Use the same neutral pivots as webots_mesh.py. Exclude internal contacts
    # within each moving group, which are covered by the static test.
    links = {item['part']: item['link'] for item in parts}
    by_link = {}
    for name, mesh in meshes.items():
        by_link.setdefault(links[name], {})[name] = mesh
    body = by_link['body']
    results = {}

    def rotate(group, pivot, angles):
        return {name: mesh.translate(-np.array(pivot)).rotate(angles).translate(pivot)
                for name, mesh in group.items()}

    def sample(test, pose, moving, fixed):
        hits = intersections(moving, fixed)
        results.setdefault(test, []).append({'pose':pose, 'pairs':len(hits), 'largest':hits[:1]})

    for yaw, pitch in itertools.product((-45, -22.5, 0, 22.5, 45), (-20, -10, 0, 12.5, 25)):
        head = rotate(by_link['pitch'], (0, 0, 149), (0, -pitch, 0))
        head = rotate(head, (0, 0, 140), (0, 0, yaw))
        sample('neck_deg', [yaw, pitch], head, body | by_link['left_arm'] | by_link['right_arm'])
    for side, sign in [('left', 1), ('right', -1)]:
        for degree in range(0, 91, 15):
            arm = rotate(by_link[side+'_arm'], (0, sign*69, 110), (0, -degree, 0))
            sample(side+'_arm_deg', degree, arm, body | by_link['pitch'] | by_link[side+'_hip'])
        for degree in (-14, -7, 0, 7, 14):
            leg = rotate(by_link[side+'_hip'], (0, sign*32, 53), (0, -degree, 0))
            sample(side+'_hip_deg', degree, leg, body)
        for degree in (-18, -9, 0, 9, 18):
            foot = rotate(by_link[side+'_ankle'], (0, sign*32, 21), (degree, 0, 0))
            sample(side+'_ankle_deg', degree, foot, by_link[side+'_hip'])
    for travel in range(0, 61, 5):
        pack = devices['battery_pack_2s'].translate((-travel, 0, 0))
        sample('battery_exit_mm', travel, {'pack':pack},
               {name:mesh for name,mesh in meshes.items() if name!='Battery_door'})
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path, nargs='?', default=Path(__file__).parent)
    folder = parser.parse_args().folder
    output = folder / 'output'
    manifest = json.loads((folder / 'components.json').read_text())
    parts = json.loads((output / 'parts.json').read_text())
    meshes = {}
    invalid = []
    for item in parts:
        name = item['part']
        mesh = trimesh.load_mesh(output / 'stl' / f'{name}.stl')
        if not mesh.is_volume or max(mesh.extents) > 180:
            invalid.append(name)
        if item['link'] not in ('calibration', 'dock'):
            meshes[name] = solid(mesh)
    devices = {item['id']: manifold3d.Manifold.cube(item['size'], center=True).translate(item['center'])
               for item in manifest['components']}
    report = {
        'parts': len(parts), 'invalid_or_oversize': invalid,
        'component_pairs': intersections(devices, devices),
        'component_to_print': intersections(devices, meshes),
        'print_to_print': intersections(meshes, meshes),
        'sampled_motion': motion_checks(meshes, parts, devices),
    }
    print(json.dumps(report, indent=2))
    return (any(report[key] for key in report if key not in ('parts', 'sampled_motion'))
            or any(row['pairs'] for group in report['sampled_motion'].values() for row in group))


if __name__ == '__main__':
    raise SystemExit(main())
