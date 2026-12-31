"""Hardened SHA-256 Data Integrity Checker implementing Student Challenges 1-4.

Enhancements over integrity_checker.py:
1. Detects renamed files (same SHA-256 hash, different relative path) as RENAMED.
2. Appends every FAIL / ALERT event with an ISO-8601 timestamp to audit.log.
3. Supports skipping glob patterns such as *.tmp via --exclude / -x.
4. Rejects unsigned manifests and unkeyed verification attempts so removing
   INTEGRITY_KEY cannot silently bypass HMAC verification.
"""
import argparse
import fnmatch
import hashlib
import hmac
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path


def sha256_file(path, chunk_size=65536):
    """Compute SHA-256 hex digest of a file using 64 KB binary chunks."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


def is_excluded(rel_path, exclude=None):
    """Return True if relative POSIX path or filename matches any exclude pattern."""
    if not exclude:
        return False
    name = Path(rel_path).name
    return any(fnmatch.fnmatch(rel_path, pat) or fnmatch.fnmatch(name, pat)
               for pat in exclude)


def scan(folder, exclude=None):
    """Return {relative_path: sha256} for non-excluded files under folder."""
    root = Path(folder)
    if not root.is_dir():
        sys.exit(f"ERROR: folder not found: {folder}")
    results = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            if not is_excluded(rel, exclude):
                results[rel] = sha256_file(p)
    return results


def sign_payload(files, exclude=None):
    """Return HMAC-SHA256 hex digest over files and exclusion patterns, or None if unkeyed."""
    key = os.environ.get("INTEGRITY_KEY")
    if not key:
        return None
    payload = {"files": files, "exclude": sorted(exclude or [])}
    data = json.dumps(payload, sort_keys=True).encode()
    return hmac.new(key.encode(), data, hashlib.sha256).hexdigest()


def log_audit(audit_log, folder, reason, details=None):
    """Append a timestamped FAIL record to audit_log."""
    ts = datetime.now().isoformat(timespec="seconds")
    detail_str = f" | {'; '.join(details)}" if details else ""
    entry = f"[{ts}] FAIL | folder={folder} | {reason}{detail_str}\n"
    with open(audit_log, "a", encoding="utf-8") as f:
        f.write(entry)


def create_baseline(folder, manifest, exclude=None):
    """Create a signed baseline manifest; refuse to create an unsigned baseline."""
    exclude_list = sorted(set(exclude or []))
    files = scan(folder, exclude=exclude_list)
    sig = sign_payload(files, exclude_list)
    if not sig:
        print("ALERT: INTEGRITY_KEY is not set - refusing to create unsigned baseline")
        return False
    record = {
        "created": datetime.now().isoformat(timespec="seconds"),
        "exclude": exclude_list,
        "files": files,
        "signature": sig,
    }
    Path(manifest).write_text(json.dumps(record, indent=2), encoding="utf-8")
    excl_note = f", excluded={exclude_list}" if exclude_list else ""
    print(f"Baseline saved: {len(files)} files -> {manifest} (signed{excl_note})")
    return True


def classify_changes(old, new):
    """Compare old and new {path: hash} maps and detect MODIFIED, RENAMED, DELETED, ADDED."""
    modified = [n for n in old if n in new and old[n] != new[n]]
    missing = [n for n in old if n not in new]
    added_candidates = [n for n in new if n not in old]

    new_by_hash = {}
    for n in added_candidates:
        new_by_hash.setdefault(new[n], []).append(n)

    renamed = []
    deleted = []
    for old_name in missing:
        h = old[old_name]
        matches = new_by_hash.get(h)
        if matches:
            new_name = matches.pop(0)
            renamed.append(f"{old_name} -> {new_name}")
        else:
            deleted.append(old_name)

    added = [n for n in added_candidates if n in new_by_hash.get(new[n], [])]
    return {
        "MODIFIED": modified,
        "RENAMED": renamed,
        "DELETED": deleted,
        "ADDED": added,
    }


def verify(folder, manifest, exclude=None, audit_log="audit.log"):
    """Verify folder against signed baseline; reject unsigned or unkeyed checks."""
    manifest_path = Path(manifest)
    if not manifest_path.is_file():
        msg = f"ALERT: baseline manifest not found: {manifest}"
        print(msg)
        log_audit(audit_log, folder, "manifest missing")
        return False

    record = json.loads(manifest_path.read_text(encoding="utf-8"))
    old = record["files"]
    manifest_exclude = record.get("exclude", [])
    stored_sig = record.get("signature")

    if not os.environ.get("INTEGRITY_KEY"):
        print("ALERT: INTEGRITY_KEY is not set - unkeyed verification rejected")
        log_audit(audit_log, folder, "unkeyed verification rejected (INTEGRITY_KEY missing)")
        return False

    if not stored_sig or not isinstance(stored_sig, str):
        print("ALERT: baseline is unsigned - unsigned manifest rejected")
        log_audit(audit_log, folder, "unsigned manifest rejected")
        return False

    expected_sig = sign_payload(old, manifest_exclude)
    if not hmac.compare_digest(expected_sig, stored_sig):
        print("ALERT: baseline signature INVALID (manifest altered or wrong key)")
        log_audit(audit_log, folder, "baseline signature INVALID (manifest altered or wrong key)")
        return False

    combined_exclude = sorted(set(manifest_exclude) | set(exclude or []))
    new = scan(folder, exclude=combined_exclude)
    report = classify_changes(old, new)

    detail_lines = []
    for status, names in report.items():
        for name in names:
            line = f"  {status:<9}{name}"
            print(line)
            detail_lines.append(f"{status}:{name}")

    ok = not any(report.values())
    if ok:
        print("RESULT: PASS - integrity intact")
    else:
        print("RESULT: FAIL - integrity violated")
        log_audit(audit_log, folder, "integrity violated", detail_lines)
    return ok


def watch(folder, manifest, interval, exclude=None, audit_log="audit.log"):
    """Repeatedly verify folder every interval seconds until Ctrl+C."""
    print(f"Watching {folder} every {interval}s. Press Ctrl+C to stop.")
    try:
        while True:
            print(f"[{datetime.now():%H:%M:%S}]")
            verify(folder, manifest, exclude=exclude, audit_log=audit_log)
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nStopped.")


def main():
    ap = argparse.ArgumentParser(
        description="Hardened SHA-256 Data Integrity Checker (Challenges 1-4)"
    )
    ap.add_argument("command", choices=["baseline", "verify", "watch"])
    ap.add_argument("folder")
    ap.add_argument("-m", "--manifest", default="baseline.json",
                    help="baseline file; keep it OUTSIDE the checked folder")
    ap.add_argument("-i", "--interval", type=int, default=5)
    ap.add_argument("-x", "--exclude", action="append", default=[],
                    help="glob pattern to skip (e.g. -x '*.tmp'), repeatable")
    ap.add_argument("--audit-log", default="audit.log",
                    help="log file for timestamped FAIL records (default: audit.log)")
    args = ap.parse_args()

    if args.command == "baseline":
        sys.exit(0 if create_baseline(args.folder, args.manifest, exclude=args.exclude) else 1)
    elif args.command == "verify":
        sys.exit(0 if verify(args.folder, args.manifest, exclude=args.exclude, audit_log=args.audit_log) else 1)
    else:
        watch(args.folder, args.manifest, args.interval, exclude=args.exclude, audit_log=args.audit_log)


if __name__ == "__main__":
    main()
