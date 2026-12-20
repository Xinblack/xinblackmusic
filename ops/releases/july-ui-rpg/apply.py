"""Build an overlay against the exact verified July Netlify source snapshot."""
from hashlib import sha256
from pathlib import Path
from shutil import copy2, copytree
import subprocess, sys, tempfile

DEPLOY = "6a595c59b963248bcd432ec3"
EXPECTED = {
    "exclusive.html": "e687defe6147f69ae731fce5807a742ed59b3e60344d4b3b327a304fd88caa3b",
    "visualizer.html": "35b8809d2c0dbbb404f9541ba06e88afddea5f71d71c88c25263fe6caa8f99f4",
    "game.html": "c17777496af1e0a6656c5c58f2e052567bfe6f5bef84c618e9481d3843ebf8bd",
}
NEW = ("exclusive-ui.css", "mosh-ui.css", "dv-rpg-render.js")
HERE = Path(__file__).resolve().parent
if len(sys.argv) != 3:
    sys.exit("usage: python3 apply.py PATH_TO_JULY_SITE PATH_TO_NEW_OUTPUT")
base, out = (Path(v).resolve() for v in sys.argv[1:])
if not base.is_dir() or out.exists() or out.is_relative_to(base):
    sys.exit("The source directory must exist and the output must be new and outside it.")
for route in ("index.html", "beats.html", "merch.html", "vault.html"):
    if not (base / route).is_file():
        sys.exit(f"Complete July snapshot required: missing {route}.")
for entry in base.rglob("*"):
    if entry.is_symlink() or entry.name in {".git", ".netlify", ".npmrc", ".DS_Store"} or entry.name.startswith(".env"):
        sys.exit(f"Choose the deployable site folder, not a raw workspace: {entry.relative_to(base)}")
for name, digest in EXPECTED.items():
    if not (base / name).is_file() or sha256((base / name).read_bytes()).hexdigest() != digest:
        sys.exit(f"Not the verified July {DEPLOY} snapshot: {name} differs.")
for name in NEW:
    if (base / name).exists():
        sys.exit(f"Stop: overlay would overwrite a July asset: {name}.")
with tempfile.TemporaryDirectory() as temp:
    stage = Path(temp) / "site"
    copytree(base, stage)
    for name in EXPECTED:
        subprocess.run(["patch", "--batch", "--forward", "--fuzz=0", name, str(HERE / f"{name}.patch")], cwd=stage, check=True)
    for name in NEW:
        copy2(HERE / name, stage / name)
    copytree(stage, out)
print(f"Verified July {DEPLOY}; patched exactly six paths. Output: {out}")
