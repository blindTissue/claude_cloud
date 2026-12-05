"""Bundle the kbenefits package into py.json for the browser calculator.

Run from the repository root:  python3 benefits-calculator/build.py
"""
import json
import pathlib

root = pathlib.Path(__file__).resolve().parent.parent / "kbenefits" / "src"
files = {str(p.relative_to(root)): p.read_text("utf-8")
         for p in sorted(root.joinpath("kbenefits").rglob("*"))
         if p.suffix in (".py", ".json") and "__pycache__" not in p.parts}
out = pathlib.Path(__file__).with_name("py.json")
out.write_text(json.dumps({"files": files}, ensure_ascii=False), "utf-8")
print(f"wrote {out} ({len(files)} files, {out.stat().st_size:,} bytes)")
