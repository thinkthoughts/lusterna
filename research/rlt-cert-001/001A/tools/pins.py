"""A01: records commits, pins, toolchains and hashes of the baseline."""
import hashlib, json, pathlib, subprocess, sys
base = pathlib.Path(sys.argv[1]); phase = sys.argv[2]
def git(*a, cwd=base):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None
lean = base / "examples/toyvault_lusterna/lusterna/lean"
out = {"phase": phase, "head": git("rev-parse", "HEAD"), "tree": git("rev-parse", "HEAD^{tree}")}
out["status"] = git("status", "--porcelain", "--ignore-submodules=none")
subs = ["deps/aeneas", "deps/solanalib"]
out["gitlinks"] = {s: git("rev-parse", f"HEAD:{s}") for s in subs}
out["submodule_heads"] = {s: git("rev-parse", "HEAD", cwd=base / s) for s in subs}
out["submodule_status"] = {s: git("status", "--porcelain", cwd=base / s) for s in subs}
out["toolchains"] = {str(p.relative_to(base)): p.read_text().strip() for p in [
    lean / "lean-toolchain", base / "lusterna-lib/lean-toolchain", base / "lusterna-spec/lean-toolchain",
    base / "deps/aeneas/backends/lean/lean-toolchain", base / "deps/solanalib/lean-toolchain"] if p.exists()}
man = json.loads((lean / "lake-manifest.json").read_text())
out["manifest"] = {p["name"]: p["rev"] for p in man["packages"] if p["type"] == "git"}
pk = base / "deps/aeneas/backends/lean/.lake/packages"
out["package_heads"] = {n: git("rev-parse", "HEAD", cwd=pk / n) if (pk / n).is_dir() else None for n in out["manifest"]}
out["package_status"] = {n: git("status", "--porcelain", cwd=pk / n) if (pk / n).is_dir() else None for n in out["manifest"]}
root = "examples/toyvault_lusterna"
files = git("ls-files", root).splitlines()
out["evidence_sha256"] = {f: hashlib.sha256((base / f).read_bytes()).hexdigest() for f in files}
print(json.dumps(out, indent=1, sort_keys=True))
