"""Create and verify the scoped M1 quotation archive without collecting local configuration."""
from pathlib import Path
import csv, hashlib, json, zipfile, re
root=Path(__file__).resolve().parents[3]
v2=root/'v2'
dest=v2/'.work/Dizzy-M1-Engineering.zip'
dest.parent.mkdir(exist_ok=True)
patterns="""cad/build.sh cad/Build.FCMacro cad/check_clearance.py cad/original/studio.mm cad/original/studio.metal
cad/mechanical/*.py cad/mechanical/*.sh cad/mechanical/*.md cad/mechanical/*.txt cad/mechanical/*.json cad/mechanical/motion.json.gz
cad/mechanical/output/*.FCStd cad/mechanical/output/*.step cad/mechanical/output/*.csv cad/mechanical/output/assembly.json cad/mechanical/output/STL/*.stl
hardware/BUILDER.md hardware/M1-*.csv hardware/wiring.csv hardware/ASSEMBLY.md hardware/check_m1.py hardware/power/m1.py hardware/power/battery.cir
hardware/wokwi/*.c hardware/wokwi/*.json hardware/wokwi/*.yaml hardware/wokwi/*.ino hardware/wokwi/*.h hardware/wokwi/wokwi.toml hardware/wokwi/README.md
webots/build_world.py webots/worlds/dizzy_m1.wbt webots/controllers/dizzy_v2/dizzy_v2.py app/native.py app/__init__.py
shared/*.h shared/*.hpp shared/*.cpp tools/build-shared.sh tools/build-wokwi.sh tools/firmware.sh
reports/M1-*.json reports/M1-proxy-failure.txt reports/M1/*.png reports/M1/*.mp4 reports/design-preview/standing.png""".split()
for board in ['audio','head']:
    for pattern in ['CMakeLists.txt','sdkconfig.defaults','dependencies.lock','main/*.cpp','main/*.hpp','main/CMakeLists.txt','main/idf_component.yml','test/*.cpp']:
        patterns.append('firmware/'+board+'/'+pattern)
items={str(path.relative_to(root)):path.read_bytes() for pat in patterns for path in v2.glob(pat) if path.is_file() and not path.is_symlink()}
report=(v2/'reports/TEST-REPORT.md').read_text().split('## 18 December 2026')[0]
report='# Dizzy V2 M1 test report\n\n## 20 December 2026 · M1'+report.split('## 20 December 2026 · M1',1)[1]
for key in ['v2/hardware/BUILDER.md','v2/hardware/ASSEMBLY.md']:
    items[key]=items[key].split(b'\n',1)[0]+b'\n\n'+items[key].split(b'## Historical instructions and references\n\n',1)[1]
for key in ['v2/cad/build.sh','v2/cad/Build.FCMacro']:
    items[key]=items[key].replace(b'm2/build.py',b'mechanical/build.py').replace(b'"m2"',b'"mechanical"')
items['v2/reports/TEST-REPORT.md']=report.encode()
items['START-HERE.md']=b"""# Dizzy V2 M1 review package

Quote only. Hold purchases and full prints. No physical test has been completed.

1. Read [the scope](v2/hardware/BUILDER.md) and [M1 results](v2/reports/TEST-REPORT.md).
2. Watch [the recorded run](v2/reports/M1/Dizzy-M1.mp4). The shuffle missed its target. Three other tread trials fell.
3. Review [CAD and service order](v2/cad/mechanical/README.md) with the [component estimate](v2/hardware/M1-BOM.csv), [wiring](v2/hardware/wiring.csv) and [neck schedule](v2/hardware/M1-neck.csv).
4. Quote a supported prototype and a separate walking revision. Report all required changes before spending.

Keep control firmware disabled during initial fit work. Sources are included for integration review. Supply local toolchains and dependencies separately.
"""
assert len([x for x in items if x.endswith('.stl')])==38
assert all(not any(a in x for a in ('.work/','.env','__pycache__','FCBak','/build/','managed_components','/sdkconfig.old')) for x in items)
for name,body in items.items():
    if name.endswith(('.py','.md','.cpp','.hpp','.txt','.ini','.toml','.yaml','.csv','.sh','.json','.defaults','.yml','.c','.ino')):
        assert not re.search(rb'(?:AIza[\w-]{35}|sk-[A-Za-z0-9_-]{35,}|ghp_\w{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)',body),name
        if name.endswith('.md'):
            for target in re.findall(r'\]\(([^)]+)\)',body.decode()):
                if '://' not in target and not target.startswith('#'):
                    assert str((root/name).parent.joinpath(target).resolve().relative_to(root)) in items or target.endswith('/'),(name,target)
items['SHA256SUMS.txt']=''.join(f'{hashlib.sha256(data).hexdigest()}  {key}\n' for key,data in sorted(items.items())).encode()
with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED) as archive:
    for key,data in sorted(items.items()):
        entry=zipfile.ZipInfo(key)
        entry.external_attr=(0o100755 if key.endswith('.sh') else 0o100644)<<16
        archive.writestr(entry,data,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(dest) as archive:
    assert archive.testzip() is None
    assert all(archive.read(key)==data for key,data in items.items())
print(dest,len(items),'files',dest.stat().st_size,'bytes')
