# Week 4 Hands-On Lab: SHA-256 Data Integrity Checker

**Aim:** Design and build a Python tool using SHA-256 (and HMAC-SHA256) to detect whether files have been modified, deleted, added, or forged.

**Environment:** Windows, Python `3.13.15` (standard library only for the lab tools: `hashlib`, `hmac`, `json`, `argparse`, `pathlib`, `tkinter`, `fnmatch`).

---

## Files in This Folder

- [`integrity_checker.py`](integrity_checker.py) — Complete CLI SHA-256 / HMAC-SHA256 integrity checker (`baseline`, `verify`, `watch`).
- [`sha256_gui.py`](sha256_gui.py) — 4-tab Tkinter GUI lab (`1. Learn (animated)`, `2. Hash Text`, `3. File Integrity`, `4. Skill Check`).
- [`ex1_hash_text.py`](ex1_hash_text.py) — Exercise 1: Hash text strings with SHA-256.
- [`ex2_avalanche.py`](ex2_avalanche.py) — Exercise 2: Measure the avalanche effect (bit differences between two close inputs).
- [`setup_demo.py`](setup_demo.py) — Exercise 3 setup: Creates the demo `bank_data/` folder (`payments.csv`, `config.ini`, `readme.txt`).
- [`ex3_hash_file.py`](ex3_hash_file.py) — Exercise 3: Chunked binary file hashing (`64 KB` chunks).
- [`tamper.py`](tamper.py) — Exercise 4: Simulates an attacker modifying `payments.csv`, deleting `readme.txt`, and adding `backdoor.sh`.
- [`forge.py`](forge.py) — Exercise 5: Simulates an attacker rewriting hashes inside `baseline.json` to match tampered files.
- [`integrity_checker_challenges.py`](integrity_checker_challenges.py) — Hardened integrity checker implementing **Student Challenges 1–4** (`RENAMED` detection, timestamped `audit.log`, `--exclude` patterns like `*.tmp`, and mandatory HMAC key + signed manifest enforcement).
- [`challenges.py`](challenges.py) — Automated verification and demonstration suite for Student Challenges 1–4.
- [`bank_data/`](bank_data/) & [`baseline.json`](baseline.json) — Clean demo dataset and its baseline manifest (ready for immediate `verify` testing).
- [`outputs/`](outputs/) — Captured verbatim terminal outputs for every experiment, CLI check, JSON manifest, and challenge (`all_outputs.txt`).
- [`screenshots/`](screenshots/) — Captured live Windows Tkinter GUI screenshots across all 4 tabs and workflow steps.

---

## Core Concepts

| Method | Needs a key | Reversible | Purpose |
| :--- | :--- | :--- | :--- |
| **Hashing (SHA-256)** | No | No | Detect data changes (`64` hex chars = `256` bits) |
| **Encryption** | Yes | Yes, with the key | Keep data secret |
| **HMAC (HMAC-SHA256)** | Yes | No | Detect changes **and** prove the secret key holder created the baseline |

---

## First Experiments in Python (IDLE / REPL Checks)

Captured in [`outputs/first_experiments_output.txt`](outputs/first_experiments_output.txt):

```text
=== Figure A ===
>>> hashlib.sha256(b"abc").hexdigest()
'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
>>> hashlib.sha256(b"Abc").hexdigest()
'06d90109c8cce34ec0c776950465421e176f08b831a938b3c6e76cb7bee8790b'
>>> len(hashlib.sha256(b"abc").hexdigest())
64
>>> hashlib.sha256(b"abc").digest_size * 8
256

=== Figure B ===
>>> h.hexdigest() == hashlib.sha256(b"Pay Rs 1000 to Ravi").hexdigest()
True
>>> hmac.new(b"lab-demo-key", b"Pay Rs 1000 to Ravi", hashlib.sha256).hexdigest()
'10efa5fa8538873695b455ecf6485e1616e95eeeaffa7045e89eb2490f80a885'
>>> sum(bin(x ^ y).count("1") for x, y in zip(a, b))
142
```

---

## Hands-On Exercises (1 to 6)

### Exercise 1: Hash Some Text (`ex1_hash_text.py`)

Command:

```powershell
python ex1_hash_text.py
```

Recorded Output ([`outputs/ex1_output.txt`](outputs/ex1_output.txt)):

```text
'abc'
  ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad  (64 hex chars)
'Pay Rs 1000 to Ravi'
  85de2e9c2f6cf60d29821b405cf68a5e50d34161d9bd88e8915834025b809a95  (64 hex chars)
'Pay Rs 9000 to Ravi'
  da7b37a15871bcaff6797b01f278f4d92b675cca2f2c1f750639ab1e80ceea45  (64 hex chars)
```

**Observation:** Changing a single digit (`1000` -> `9000`) yields an entirely different 64-character hexadecimal digest.

---

### Exercise 2: Measure the Avalanche Effect (`ex2_avalanche.py`)

Command:

```powershell
python ex2_avalanche.py
```

Recorded Output ([`outputs/ex2_output.txt`](outputs/ex2_output.txt)):

```text
Bits changed: 142 of 256 (55.5%)
```

**Observation:** Flipping one ASCII digit changes `142` of `256` output bits (`55.5%`), demonstrating SHA-256's avalanche effect.

---

### Exercise 3: Hash a File and Cross-Check It (`setup_demo.py`, `ex3_hash_file.py`)

Commands:

```powershell
python setup_demo.py
python ex3_hash_file.py bank_data/payments.csv
Get-FileHash bank_data\payments.csv -Algorithm SHA256
```

Recorded Output ([`outputs/ex3_output.txt`](outputs/ex3_output.txt)):

```text
$ python setup_demo.py
Created 3 files in bank_data
$ python ex3_hash_file.py bank_data/payments.csv
9bcfd347aaec7710d5b14a32501d3ae805dd44ebaac68005fd2e5ab54dd67f79
PS> Get-FileHash bank_data\payments.csv -Algorithm SHA256
Algorithm : SHA256
Hash      : 9BCFD347AAEC7710D5B14A32501D3AE805DD44EBAAC68005FD2E5AB54DD67F79
Path      : C:\Users\Dell\Desktop\tasks\Web3_Expts\Web3_Expt-4\bank_data\payments.csv
```

**Observation:** Python's chunked binary SHA-256 digest matches Windows PowerShell `Get-FileHash` identically (`9bcfd347aaec7710d5b14a32501d3ae805dd44ebaac68005fd2e5ab54dd67f79`).

---

### Exercise 4: Detect Tampering (`integrity_checker.py`, `tamper.py`)

Commands:

```powershell
python integrity_checker.py baseline bank_data
python integrity_checker.py verify bank_data
python tamper.py
python integrity_checker.py verify bank_data
```

Recorded Output ([`outputs/ex4_output.txt`](outputs/ex4_output.txt)):

```text
$ python integrity_checker.py baseline bank_data
Baseline saved: 3 files -> baseline.json (unsigned)
$ python integrity_checker.py verify bank_data
RESULT: PASS - integrity intact
EXIT_CODE=0
$ python tamper.py
Tampering done: 1 modified, 1 deleted, 1 added
$ python integrity_checker.py verify bank_data
  MODIFIED payments.csv
  DELETED  readme.txt
  ADDED    backdoor.sh
RESULT: FAIL - integrity violated
EXIT_CODE=1
```

Sample Unsigned Baseline ([`outputs/baseline_ex4_unsigned.json`](outputs/baseline_ex4_unsigned.json)):

```json
{
  "created": "2026-12-31T10:43:56",
  "files": {
    "config.ini": "5b3c4112c706137526d6237f4c3dbb6b703e3ab59e14e6c0f05150e85d1cb3b1",
    "payments.csv": "9bcfd347aaec7710d5b14a32501d3ae805dd44ebaac68005fd2e5ab54dd67f79",
    "readme.txt": "6ce2cf028c34475c18fe78c820e8deaf2a48df481e0ddb7c1b1277915657257f"
  },
  "signature": null
}
```

---

### Exercise 5: Attack the Checker, Then Defend It (`forge.py`)

Commands:

```powershell
Remove-Item -Recurse -Force bank_data, baseline.json
$env:INTEGRITY_KEY="lab-demo-key"
python setup_demo.py
python integrity_checker.py baseline bank_data
python tamper.py
python forge.py
python integrity_checker.py verify bank_data
Remove-Item Env:INTEGRITY_KEY
python integrity_checker.py verify bank_data
```

Recorded Output ([`outputs/ex5_output.txt`](outputs/ex5_output.txt)):

```text
$env:INTEGRITY_KEY="lab-demo-key"
$ python setup_demo.py
Created 3 files in bank_data
$ python integrity_checker.py baseline bank_data
Baseline saved: 3 files -> baseline.json (signed)
$ python tamper.py
Tampering done: 1 modified, 1 deleted, 1 added
$ python forge.py
Baseline forged to match the tampered files
$ python integrity_checker.py verify bank_data
ALERT: baseline signature INVALID (manifest altered or wrong key)
EXIT_CODE=1
Remove-Item Env:INTEGRITY_KEY
$ python integrity_checker.py verify bank_data
RESULT: PASS - integrity intact
EXIT_CODE=0
```

Signed Baseline ([`outputs/baseline_ex5_signed.json`](outputs/baseline_ex5_signed.json)):

```json
{
  "created": "2026-12-31T10:43:56",
  "files": {
    "config.ini": "5b3c4112c706137526d6237f4c3dbb6b703e3ab59e14e6c0f05150e85d1cb3b1",
    "payments.csv": "9bcfd347aaec7710d5b14a32501d3ae805dd44ebaac68005fd2e5ab54dd67f79",
    "readme.txt": "6ce2cf028c34475c18fe78c820e8deaf2a48df481e0ddb7c1b1277915657257f"
  },
  "signature": "4a2e9f2b3e732c2c11ceb0a02c07ba0b911f47e89b7b52c730490886ad61eb15"
}
```

**Lesson:** With `INTEGRITY_KEY` set, the HMAC signature immediately catches the forged `baseline.json`. When `INTEGRITY_KEY` is removed, the basic checker skips the signature check and trusts the forged hashes — which **Challenge 4** fixes.

---

### Exercise 6: Real-Time Monitoring (`watch`)

Commands (run in two terminals concurrently):

```powershell
# Terminal 1:
python setup_demo.py
python integrity_checker.py baseline bank_data
python integrity_checker.py watch bank_data

# Terminal 2 (while Terminal 1 is watching):
python tamper.py
```

Recorded Output ([`outputs/ex6_output.txt`](outputs/ex6_output.txt)):

```text
$ python setup_demo.py
Created 3 files in bank_data
$ python integrity_checker.py baseline bank_data
Baseline saved: 3 files -> baseline.json (unsigned)
$ python integrity_checker.py watch bank_data
Watching bank_data every 5s. Press Ctrl+C to stop.
[10:44:12]
RESULT: PASS - integrity intact
[10:44:17]
RESULT: PASS - integrity intact
  [Second terminal] $ python tamper.py -> Tampering done: 1 modified, 1 deleted, 1 added
[10:44:22]
  MODIFIED payments.csv
  DELETED  readme.txt
  ADDED    backdoor.sh
RESULT: FAIL - integrity violated
```

---

## Skilling with the GUI (`sha256_gui.py`)

Run locally with:

```powershell
python sha256_gui.py
```

### Screen 1: Learn (Animated)

- **Inside SHA-256** (Stage 4: Final 256-bit digest for `'abc'`):

![Screen 1 - Inside SHA-256](screenshots/screen1_learn_inside_sha256.png)

- **Avalanche Effect** (256-bit grid comparison showing `142` differing bits):

![Screen 1 - Avalanche Effect](screenshots/screen1_learn_avalanche.png)

- **Tamper Detection** (Payment file modified in transit; hashes differ -> `STOP the payment`):

![Screen 1 - Tamper Detection](screenshots/screen1_learn_tamper.png)

### Screen 2: Hash Text

1. **Initial state (`Pay Rs 1000 to Ravi` vs `Pay Rs 9000 to Ravi`):** `DIFFERENT: 142 of 256 bits changed`.

![Screen 2 - One Digit Changed](screenshots/screen2_hash_text_different.png)

2. **Make Message B equal to Message A (`Pay Rs 1000 to Ravi`):** `MATCH: identical`.

![Screen 2 - Identical Messages](screenshots/screen2_hash_text_match.png)

3. **Add one space to Message B (`Pay Rs 1000 to Ravi `):**
   - **What happens:** Adding even a single trailing whitespace character changes the UTF-8 byte sequence (`0x20` appended), triggering the avalanche effect: `DIFFERENT: 131 of 256 bits changed` (`85de2e9c2f6cf60d...` vs `ef318f7ffab4df2b...`).

![Screen 2 - Added One Space](screenshots/screen2_hash_text_space.png)

### Screen 3: File Integrity

1. **Press `1 Create demo files`, `2 Create baseline`, `3 Verify`:** Green banner shows `PASS: integrity intact`.

![Screen 3 - Untouched Files PASS](screenshots/screen3_files_pass.png)

2. **Press `4 Simulate attack`, then `3 Verify`:** Red banner shows `FAIL: do not trust these files` and lists `MODIFIED payments.csv`, `DELETED readme.txt`, and `ADDED backdoor.sh`.

![Screen 3 - After Attack FAIL](screenshots/screen3_files_fail.png)

3. **Enter secret key (`lab-demo-key`), press `1`, `2`, `4`, `5 Forge baseline`, `3 Verify`:** Red banner shows `FAIL: do not trust these files` with `ALERT: baseline signature INVALID (manifest altered or wrong key)`.

![Screen 3 - Forged Baseline Caught by HMAC](screenshots/screen3_files_forged_hmac_caught.png)

4. **Clear the secret key and press `3 Verify` again:**
   - **Why the forgery now passes:** In `integrity_checker.py`, `verify()` checks `if os.environ.get("INTEGRITY_KEY"):` before validating `record["signature"]`. When the key field is cleared, `INTEGRITY_KEY` is removed from the environment, so `verify()` skips the HMAC verification step completely and only compares the tampered folder against the forged `"files"` hashes inside `baseline.json` — which match, producing `PASS: integrity intact`.

![Screen 3 - Cleared Key Forgery Passes](screenshots/screen3_files_forged_no_key.png)

### Screen 4: Skill Check

Selected answers (`64`, `Half the bits`, `No, it is not encryption`, `To stop a forged baseline`, `SHA-1`) -> **`Score: 5 / 5`**:

![Screen 4 - Skill Check 5/5](screenshots/screen4_skill_check.png)

---

## Student Challenges (`integrity_checker_challenges.py`, `challenges.py`)

All four Student Challenges from the lab manual are implemented in [`integrity_checker_challenges.py`](integrity_checker_challenges.py) and tested end-to-end in [`challenges.py`](challenges.py):

1. **Report a renamed file as `RENAMED`:** `classify_changes()` matches missing files from the baseline against newly observed paths with identical SHA-256 digests (`readme.txt -> readme_archived.txt`), while keeping duplicate copies (`original still exists`) classified as `ADDED`.
2. **Write every `FAIL` to `audit.log` with a timestamp:** `log_audit()` appends an ISO-8601 timestamped entry (`[YYYY-MM-DDTHH:MM:SS] FAIL | folder=... | reason | details`) whenever verification fails (integrity violation, invalid signature, unsigned manifest, or unkeyed verification), and writes nothing on `PASS`.
3. **Add an option to skip files such as `*.tmp`:** Added repeatable `-x` / `--exclude` glob filtering in `scan()` and signed inside the HMAC payload (`{"files": ..., "exclude": ...}`) so attackers cannot tamper with exclusion rules.
4. **Reject unsigned or unkeyed verification:** `create_baseline()` refuses to create an unsigned baseline without `INTEGRITY_KEY`, and `verify()` unconditionally rejects missing `INTEGRITY_KEY`, `signature: null`/missing signatures, and mismatched HMAC tags so removing the key can never silently skip verification.

Run commands:

```powershell
python challenges.py
```

Recorded Output ([`outputs/challenges_output.txt`](outputs/challenges_output.txt)):

```text
=== Challenge 3: Skip files matching *.tmp ===
Baseline saved: 3 files -> C:\Users\Dell\AppData\Local\Temp\challenges_hb8tuasz\baseline.json (signed, excluded=['*.tmp'])
RESULT: PASS - integrity intact

=== Challenge 1: Detect renamed file as RENAMED (same hash, new name) ===
  RENAMED  readme.txt -> readme_archived.txt
RESULT: FAIL - integrity violated
--- Copy (original still present -> should report ADDED, not RENAMED) ---
  ADDED    readme_archived.txt
RESULT: FAIL - integrity violated

=== Challenge 4: Reject unsigned or unkeyed checks ===
--- 4a) Forged baseline WITH key set ---
ALERT: baseline signature INVALID (manifest altered or wrong key)
--- 4b) Forged baseline with INTEGRITY_KEY removed (unkeyed check) ---
ALERT: INTEGRITY_KEY is not set - unkeyed verification rejected
--- 4c) Unsigned manifest (signature: null) with key restored ---
ALERT: baseline is unsigned - unsigned manifest rejected
--- 4d) Wrong INTEGRITY_KEY ---
Baseline saved: 3 files -> C:\Users\Dell\AppData\Local\Temp\challenges_hb8tuasz\baseline.json (signed, excluded=['*.tmp'])
ALERT: baseline signature INVALID (manifest altered or wrong key)

=== Challenge 2: Timestamped FAIL entries in audit.log ===
[2026-12-31T10:44:58] FAIL | folder=C:\Users\Dell\AppData\Local\Temp\challenges_hb8tuasz\bank_data | integrity violated | RENAMED:readme.txt -> readme_archived.txt
[2026-12-31T10:44:58] FAIL | folder=C:\Users\Dell\AppData\Local\Temp\challenges_hb8tuasz\bank_data | integrity violated | ADDED:readme_archived.txt
[2026-12-31T10:44:58] FAIL | folder=C:\Users\Dell\AppData\Local\Temp\challenges_hb8tuasz\bank_data | baseline signature INVALID (manifest altered or wrong key)
[2026-12-31T10:44:58] FAIL | folder=C:\Users\Dell\AppData\Local\Temp\challenges_hb8tuasz\bank_data | unkeyed verification rejected (INTEGRITY_KEY missing)
[2026-12-31T10:44:58] FAIL | folder=C:\Users\Dell\AppData\Local\Temp\challenges_hb8tuasz\bank_data | unsigned manifest rejected
[2026-12-31T10:44:58] FAIL | folder=C:\Users\Dell\AppData\Local\Temp\challenges_hb8tuasz\bank_data | baseline signature INVALID (manifest altered or wrong key)

Verified 6 timestamped FAIL entries recorded in audit.log.
```

CLI test output is also captured in [`outputs/challenges_cli_output.txt`](outputs/challenges_cli_output.txt).

---

## Viva Questions and Answers

| Question | Answer |
| :--- | :--- |
| What is a hash function? | It maps data of any size to a fixed-size value. |
| How long is a SHA-256 output? | 256 bits, or 32 bytes, or 64 hex characters. |
| Can a SHA-256 hash be decrypted? | No. It is not encryption. Weak inputs can still be guessed and hashed to match. |
| What is a collision? | Two different inputs with the same hash. None is publicly known for SHA-256. |
| What is the avalanche effect? | A small input change alters about half the output bits. |
| Why read files in binary mode? | Text mode can translate line endings and change the hash. |
| Why read in chunks? | Large files need not fit in memory. |
| Why not use MD5 or SHA-1? | Practical collisions exist for both. |
| What does HMAC add? | Only a holder of the secret key can produce a valid tag. |
| Why `compare_digest`? | It reduces timing leaks when comparing secret values. |
| Does a hash prevent tampering? | No. It only detects it. |
| Does a matching hash prove a file is safe? | No. It proves the file matches the baseline, even if that baseline was already infected. |
| Where should the baseline be kept? | Separately, in read-only or access-controlled storage. |
| HMAC or digital signature? | HMAC shares one secret key. A signature uses a private key to sign and a public key to verify. |
| Why is SHA-256 alone poor for passwords? | It is fast, so attackers can try very many guesses. |
| Why are CRC checksums not enough for security? | An attacker can change the data and make the checksum match. |
| Why was SHA-256 introduced when SHA-1 existed? | To give a longer output and a larger safety margin before SHA-1 failed. |

---

## Result

A SHA-256 data integrity checker (both CLI and Tkinter GUI, plus hardened challenge extensions) was built and tested. It detected modified, deleted, added, and renamed files, logged timestamped failures, supported file exclusions, and used HMAC signatures (with strict key/signature enforcement) to expose forged baselines.
