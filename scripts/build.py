"""Pack the extension for the Chrome Web Store: dist/emoji-wheel-<version>.zip, manifest.json at the root.

Run: python scripts/build.py
"""
import json, pathlib, subprocess, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT = ROOT / "extension"
version = json.loads((EXT / "manifest.json").read_text(encoding="utf-8"))["version"]

for js in sorted(EXT.glob("*.js")):  # syntax check before packing
    r = subprocess.run(["node", "--check", str(js)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"Syntax error in {js.name}:\n{r.stderr}")
for loc in EXT.glob("_locales/*/messages.json"):
    json.loads(loc.read_text(encoding="utf-8"))

out = ROOT / "dist" / f"emoji-wheel-{version}.zip"
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(EXT.rglob("*")):
        if f.is_file() and not f.name.startswith("."):
            z.write(f, f.relative_to(EXT).as_posix())
print(f"Built {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
