"""Create and verify the scoped M2 quotation archive without collecting local configuration."""
from pathlib import Path
import csv, hashlib, json, zipfile, re
root=Path(__file__).resolve().parents[3]
v2=root/'v2'
dest=v2/'.work/Dizzy-M2-Engineering.zip'
dest.parent.mkdir(exist_ok=True)
patterns="""cad/build.sh cad/Build.FCMacro cad/check_clearance.py cad/original/studio.mm cad/original/studio.metal
cad/m2/*.py cad/m2/*.sh cad/m2/*.md cad/m2/*.txt cad/m2/*.json cad/m2/motion.json.gz
cad/m2/output/*.FCStd cad/m2/output/*.step cad/m2/output/*.csv cad/m2/output/assembly.json cad/m2/output/STL/*.stl
hardware/M2-BUILDER.md hardware/M2-ORDER.md hardware/M2-RELEASE.md hardware/M2-*.csv hardware/build_wokwi.py hardware/offline_controls.py hardware/check_m2.py hardware/power/m2.py hardware/power/m2.cir hardware/power/sense.py
hardware/wokwi/*.c hardware/wokwi/*.json hardware/wokwi/*.yaml hardware/wokwi/*.ino hardware/wokwi/*.h hardware/wokwi/wokwi.toml hardware/wokwi/README.md
webots/build_world.py webots/worlds/dizzy_m2.wbt webots/controllers/dizzy_m2/*.py webots/controllers/m2_camera/*.py webots/controllers/m2_trials/*.py app/native.py app/__init__.py
shared/*.h shared/*.hpp shared/*.cpp tools/build-shared.sh tools/build-wokwi.sh tools/verify-wokwi.py tools/live-wokwi.py tools/live-wokwi.html tools/guide.py tools/firmware.sh
studio/*.py studio/*.cjs studio/*.html studio/*.sh reports/M2/*.html reports/M2-*.json reports/M2/*.json reports/M2/*.jsonl reports/M2/*.png reports/M2/*.mp4 reports/design-preview/standing.png""".split()
patterns.extend(['Open V2 Webots.command','Play M2 Webots.command','Walk 30 cm.command','Live Wokwi.command','Test Wokwi.command','Wokwi VS Code.command'])
for board in ['audio','head']:
    for pattern in ['CMakeLists.txt','sdkconfig.defaults','dependencies.lock','main/*.cpp','main/*.hpp','main/CMakeLists.txt','main/idf_component.yml','main/Kconfig.projbuild','test/*.cpp']:
        patterns.append('firmware/'+board+'/'+pattern)
items={str(path.relative_to(root)):path.read_bytes() for pat in patterns for path in v2.glob(pat) if path.is_file() and not path.is_symlink()}
for asset in ('Wiring-Assembly.pdf', 'Wiring-Assembly.mp4', 'Wiring-map.png', 'Trace-a-wire.html'):
    filename = 'v2/deliverables/assembly/' + asset
    items[filename] = (root / filename).read_bytes()
for name in ('LICENSE', 'NOTICE', 'THIRD_PARTY.md', 'THIRD_PARTY_LICENSES.txt'):
    items[name] = (root / name).read_bytes()
for path in (root / 'LICENSES').glob('*.txt'):
    items['LICENSES/' + path.name] = path.read_bytes()
for chip in ('pca9685','ds3231'):
    for suffix in ('c','json'):
        key=f'electronics/wokwi/{chip}.chip.{suffix}'
        items[key]=(root/key).read_bytes()
report=(v2/'reports/TEST-REPORT.md').read_text().split('## Archived 22 December 2026 · pre-refinement M2')[0]
items['v2/reports/TEST-REPORT.md']=report.encode()
items['START-HERE.md']=b"""# Dizzy V2 M2 review package

Quote only. Hold purchases and full prints. No physical test has been completed.

Start with the [wiring map](v2/deliverables/assembly/Wiring-map.png) and [24-page print guide](v2/deliverables/assembly/Wiring-Assembly.pdf). Open [Trace a wire](v2/deliverables/assembly/Trace-a-wire.html) offline to look up either end. The [narrated walkthrough](v2/deliverables/assembly/Wiring-Assembly.mp4) covers wiring first and dry assembly from 03:39. H2 pins 4-8 conflict. Keep the pack and USB disconnected. Do not fabricate a cable from the candidate order.

1. Open [the illustrated guide](v2/reports/M2/Guide.html). Read [the scope](v2/hardware/M2-BUILDER.md) and [M2 results](v2/reports/TEST-REPORT.md).
2. Open [the offline player](v2/reports/M2/Dizzy-Studio.html) or [the full film](v2/reports/M2/Complete.mp4). Watch [Webots](v2/reports/M2/Webots.mp4) and [the studio replay](v2/reports/M2/Dizzy-M2.mp4). All 14 virtual stops were within 5 mm using a separate preset on the 5% lighter rig. The fixed preset failed that case. Review [the walk-only test](v2/reports/M2/Walk-30cm.mp4) and [the connector check](v2/hardware/M2-RELEASE.md). Check the [face detail](v2/reports/M2/Head.png) and [Wokwi log](v2/reports/M2/wokwi-live.json).
3. Review [CAD and service order](v2/cad/m2/README.md) with the [component estimate](v2/hardware/M2-BOM.csv), [wiring](v2/hardware/M2-wiring.csv) and [neck schedule](v2/hardware/M2-neck.csv).
4. Use [the quotation request](v2/hardware/M2-ORDER.md). Quote a supported prototype and separate instrumented walking tests. Report all required changes before spending.

Keep control firmware disabled during initial fit work. Sources are included for integration review. Supply local toolchains and dependencies separately.
"""
for required in ('v2/reports/M2/Dizzy-Studio.html','v2/reports/M2/Complete.mp4','v2/reports/M2/Webots.mp4','v2/reports/M2/Dizzy-M2.mp4','v2/cad/m2/motion.json.gz','v2/cad/m2/output/Dizzy_M2.FCStd','v2/reports/M2/wokwi-live.json','v2/reports/M2/display.json','v2/firmware/head/main/Kconfig.projbuild','v2/webots/worlds/dizzy_m2.wbt'):
    assert items[required], required
assert len([x for x in items if x.endswith('.stl')])==52
assert all(not any(a in x for a in ('.work/','.env','__pycache__','FCBak','/build/','managed_components','/sdkconfig.old')) for x in items)
for name,body in items.items():
    if name.endswith(('.html','.cjs','.py','.md','.cpp','.hpp','.txt','.ini','.toml','.yaml','.csv','.sh','.json','.defaults','.yml','.c','.ino')):
        assert not re.search(rb'(?:AIza[\w-]{35}|sk-[A-Za-z0-9_-]{35,}|ghp_\w{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)',body),name
        if name.endswith('.md'):
            for target in re.findall(r'\]\(([^)]+)\)',body.decode()):
                if '://' not in target and not target.startswith('#'):
                    assert str((root/name).parent.joinpath(target).resolve().relative_to(root)) in items or target.endswith('/'),(name,target)
items['SHA256SUMS.txt']=''.join(f'{hashlib.sha256(data).hexdigest()}  {key}\n' for key,data in sorted(items.items())).encode()
with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED) as archive:
    for key,data in sorted(items.items()):
        entry=zipfile.ZipInfo(key)
        entry.external_attr=(0o100755 if key.endswith(('.sh','.command')) else 0o100644)<<16
        archive.writestr(entry,data,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(dest) as archive:
    assert archive.testzip() is None
    assert all(archive.read(key)==data for key,data in items.items())
print(dest,len(items),'files',dest.stat().st_size,'bytes')
