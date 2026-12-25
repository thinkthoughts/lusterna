"""Verifies the developer manifest: python3 -B -I tools/verify.py developer"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "001A/tools"))
import record
bad = record.verify(sys.argv[1]); print(bad or "manifest verifies"); sys.exit(bool(bad))
