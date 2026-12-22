"""Rebuild the local M2 packet and test its contents in an isolated directory."""
import csv
from decimal import Decimal
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

V2 = Path(__file__).resolve().parents[1]


def check_packet(folder):
    for line in (folder / "SHA256SUMS.txt").read_text().splitlines():
        digest, name = line.split("  ", 1)
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, name

    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        [str(V2 / ".work/mesh-tools"), *filter(None, env.get("PYTHONPATH", "").split(os.pathsep))]
    )

    def run(*args):
        return subprocess.check_output(args, cwd=folder, env=env)

    source = folder / "v2"
    reports = source / "reports"
    for script, report in [
        ("check_m2", "wiring"), ("offline_controls", "controls"),
        ("power/m2", "power"), ("power/sense", "sense"),
    ]:
        expected = reports / "M2" / f"{report}.json"
        assert run(sys.executable, f"v2/hardware/{script}.py") == expected.read_bytes(), report

    for pattern in ("*.command", "**/*.sh"):
        for script in source.glob(pattern):
            run("bash", "-n", script)
    run("bash", "v2/tools/build-shared.sh")
    run("c++", "-std=c++17", "-Iv2/firmware/head/main",
        "v2/firmware/head/test/safety_test.cpp", "-o", "safe")
    run("./safe")

    world = source / "webots/worlds/dizzy_m2.wbt"
    meshes = re.findall(r'Mesh \{ url \[ "([^"]+)"', world.read_text())
    assert meshes and all((world.parent / path).is_file() for path in meshes)
    saved = {p: p.read_bytes() for p in (world, reports / "M2-motion.json", reports / "M2-loads.json")}
    for script in ("replay", "dynamics"):
        run(sys.executable, f"v2/cad/m2/{script}.py")
    for path, data in saved.items():
        assert path.read_bytes() == data, path.name

    with (source / "hardware/M2-BOM.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 35 and all(row["stage"] == "Hold" for row in rows)
    assert sum(Decimal(row["subtotal_INR"] or "0") for row in rows) == Decimal("12496.71")
    print("Verified manifests, launchers, C++, controls, wiring, power, motion, loads, scene and BOM.")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without Python optimization so verification assertions are enabled.")
    subprocess.run([sys.executable, V2 / "cad/m2/package.py"], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(V2 / ".work/Dizzy-M2-Engineering.zip") as archive:
            archive.extractall(tmp)
        check_packet(Path(tmp))
