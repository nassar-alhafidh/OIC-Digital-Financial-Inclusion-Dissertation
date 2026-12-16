"""Verify the download and run the packaged numerical tests in a temporary copy."""
import argparse
import hashlib
import os
from pathlib import Path
from shutil import copytree
from subprocess import run
import sys
from tempfile import TemporaryDirectory

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figures", metavar="FONT_DIR", help="Directory of Liberation Sans and Serif TTF files")
    parser.add_argument("--hash-only", action="store_true", help="Check file integrity only")
    args=parser.parse_args()
    if sys.version_info<(3,10) or not __debug__:
        raise SystemExit("Use Python 3.10 or later with assertions enabled.")
    root=Path(__file__).resolve().parent
    checks=(root/"SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for item in checks:
        digest,name=item.split("  ",1)
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise SystemExit("Changed file: "+name+". Check line endings and release version.")
    print(f"Verified {len(checks)} release files.",flush=True)
    if args.hash_only: return
    env=dict(os.environ,PYTHONUTF8="1",PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
    jobs=["cross-checks/verify","pca/check_pca","governance/fixed_dfi","governance/refit",
          "governance/validate","findex/compare","findex/validate","editorial/checks"]
    if args.figures: jobs+=["editorial/figures","findex/plot"]
    with TemporaryDirectory() as tmp:
        dest=Path(tmp)
        for folder in ("chapters","back","source-review","assets"):
            copytree(root/folder,dest/folder)
        for job in jobs:
            print("Running",job,flush=True)
            cmd=[sys.executable,"-X","utf8",str(dest/"source-review"/(job+".py"))]
            if job in ("editorial/figures","findex/plot"): cmd.append(str(Path(args.figures).resolve()))
            run(cmd,cwd=tmp,env=env,check=True)
        if args.figures:
            from shutil import copy2
            output=root/"rebuilt-figures"
            output.mkdir(exist_ok=True)
            charts=list((dest/"assets").rglob("*.pdf"))
            if len(charts)!=8: raise RuntimeError("Expected eight figures.")
            for f in charts: copy2(f,output/f.name)
    print("All selected checks passed.")

if __name__=="__main__": main()
