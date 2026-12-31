"""Demonstration and automated test suite for Student Challenges 1-4."""
import json
import os
import shutil
import tempfile
from pathlib import Path

import integrity_checker_challenges as icc


def setup_folder(root):
    root.mkdir(parents=True, exist_ok=True)
    (root / "payments.csv").write_bytes(b"txn_id,payee,amount\nT001,Ravi,1000\nT002,Meena,2500\n")
    (root / "config.ini").write_bytes(b"[server]\nport=8443\ndebug=false\n")
    (root / "readme.txt").write_bytes(b"End-of-day batch files.\n")


def run_all():
    base = Path(tempfile.mkdtemp(prefix="challenges_"))
    try:
        folder = base / "bank_data"
        manifest = base / "baseline.json"
        audit_log = base / "audit.log"

        os.environ["INTEGRITY_KEY"] = "lab-demo-key"
        setup_folder(folder)

        # ------------------------------------------------------------------
        print("=== Challenge 3: Skip files matching *.tmp ===")
        (folder / "scratch.tmp").write_bytes(b"temporary swap data\n")
        (folder / "sub").mkdir()
        (folder / "sub" / "cache.tmp").write_bytes(b"nested temp file\n")
        ok = icc.create_baseline(str(folder), str(manifest), exclude=["*.tmp"])
        assert ok
        # Modify/create another *.tmp file and confirm verification still passes
        (folder / "scratch.tmp").write_bytes(b"updated temporary data\n")
        (folder / "new_temp.tmp").write_bytes(b"another ignored file\n")
        res_tmp = icc.verify(str(folder), str(manifest), exclude=["*.tmp"], audit_log=str(audit_log))
        assert res_tmp is True
        assert not audit_log.exists(), "PASS must not write to audit.log"

        # ------------------------------------------------------------------
        print("\n=== Challenge 1: Detect renamed file as RENAMED (same hash, new name) ===")
        (folder / "readme.txt").rename(folder / "readme_archived.txt")
        res_rename = icc.verify(str(folder), str(manifest), exclude=["*.tmp"], audit_log=str(audit_log))
        assert res_rename is False

        # Also check copy vs rename: restore readme.txt AND keep readme_archived.txt -> ADDED, not RENAMED
        (folder / "readme.txt").write_bytes(b"End-of-day batch files.\n")
        print("--- Copy (original still present -> should report ADDED, not RENAMED) ---")
        res_copy = icc.verify(str(folder), str(manifest), exclude=["*.tmp"], audit_log=str(audit_log))
        assert res_copy is False
        (folder / "readme_archived.txt").unlink()

        # ------------------------------------------------------------------
        print("\n=== Challenge 4: Reject unsigned or unkeyed checks ===")
        # 4a) Remove INTEGRITY_KEY after forging baseline (the Exercise 5 bypass)
        p = folder / "payments.csv"
        p.write_bytes(p.read_bytes().replace(b"Ravi,1000", b"Ravi,9000"))
        record = json.loads(manifest.read_text(encoding="utf-8"))
        record["files"] = icc.scan(str(folder), exclude=["*.tmp"])
        manifest.write_text(json.dumps(record, indent=2), encoding="utf-8")

        print("--- 4a) Forged baseline WITH key set ---")
        assert icc.verify(str(folder), str(manifest), audit_log=str(audit_log)) is False

        print("--- 4b) Forged baseline with INTEGRITY_KEY removed (unkeyed check) ---")
        os.environ.pop("INTEGRITY_KEY", None)
        assert icc.verify(str(folder), str(manifest), audit_log=str(audit_log)) is False

        print("--- 4c) Unsigned manifest (signature: null) with key restored ---")
        os.environ["INTEGRITY_KEY"] = "lab-demo-key"
        record["signature"] = None
        manifest.write_text(json.dumps(record, indent=2), encoding="utf-8")
        assert icc.verify(str(folder), str(manifest), audit_log=str(audit_log)) is False

        print("--- 4d) Wrong INTEGRITY_KEY ---")
        assert icc.create_baseline(str(folder), str(manifest), exclude=["*.tmp"]) is True
        os.environ["INTEGRITY_KEY"] = "wrong-key"
        assert icc.verify(str(folder), str(manifest), audit_log=str(audit_log)) is False

        # ------------------------------------------------------------------
        print("\n=== Challenge 2: Timestamped FAIL entries in audit.log ===")
        log_text = audit_log.read_text(encoding="utf-8").strip()
        print(log_text)
        lines = log_text.splitlines()
        assert len(lines) == 6, f"Expected 6 FAIL entries, got {len(lines)}"
        print(f"\nVerified {len(lines)} timestamped FAIL entries recorded in audit.log.")
    finally:
        os.environ.pop("INTEGRITY_KEY", None)
        shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    run_all()
