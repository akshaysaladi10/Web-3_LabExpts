# Week 3 Hands-On Lab: Blockchain Blocks, Transactions, and Chain Linking

**Environment:** Windows, Python `3.13.15` (standard library only: `hashlib`, `json`, `time`, `copy`).

## Files in This Folder

- [`chain.py`](chain.py) — Core blockchain helper functions (`sha`, `block_hash`, `mine`, `tx`, `validate`, `show`, `balances`) and the initial 3-block mined chain (`DIFFICULTY = 3`). Produces no output when run directly.
- [`exp1.py`](exp1.py) — Experiment 1: Hash fingerprints and avalanche effect.
- [`exp2.py`](exp2.py) — Experiment 2: Transaction fingerprinting and balance calculation.
- [`exp3.py`](exp3.py) — Experiment 3: Blocks, proof-of-work nonces, and chain linking.
- [`exp4.py`](exp4.py) — Experiment 4: Tampering detection and re-mining cascade.
- [`exp5.py`](exp5.py) — Experiment 5: Mining difficulty scaling vs. attempts and elapsed time.
- [`challenge.py`](challenge.py) — Student Challenges 1, 2, and 3 (adding Block 3, deleting Block 1, and balance-enforcing `validate_with_balances`).
- [`outputs/`](outputs/) — Captured verbatim terminal outputs for every script (`chain_output.txt`, `exp1_output.txt`–`exp5_output.txt`, `challenge_output.txt`, and `all_outputs.txt`).

---

## Core Concepts

- **Hash:** A fixed-length SHA-256 fingerprint (64 hexadecimal characters / 256 bits) of input data.
- **Transaction:** A dictionary `{"from": sender, "to": receiver, "amount": amount}`.
- **Block:** A dictionary containing `index`, `transactions`, `prev_hash`, `nonce`, and its own `hash`.
- **Nonce:** A counter incremented from `0` during mining until `block_hash(b)` starts with `DIFFICULTY` leading zeros (`"000"` when `DIFFICULTY = 3`).
- **Chain:** An ordered list of blocks where every block with `i > 0` stores `chain[i - 1]["hash"]` in its `prev_hash` field (Block 0 uses `"0" * 64`).

---

## Main Program: `chain.py`

Run command:

```powershell
python chain.py
```

Observed output: *(empty — `chain.py` defines functions and builds `chain` in memory for the experiments to import).*

Initial 3-block ledger created on import:

- **Block 0:** `SYSTEM -> Asha: 100` (`prev_hash = "0" * 64`)
- **Block 1:** `Asha -> Ravi: 50` (`prev_hash = Block 0 hash`)
- **Block 2:** `Ravi -> Meena: 20` (`prev_hash = Block 1 hash`)

---

## Experiments 1 to 5 (Predictions, Commands, Outputs & Results)

### Experiment 1: Hash Fingerprints (`exp1.py`)

- **Aim:** Observe how SHA-256 reacts to a tiny 1-character change and how output length behaves on large input.
- **Prediction (written before running):** Changing uppercase `"B"` in `"Blockchain"` to lowercase `"b"` in `"blockchain"` will produce two completely different 16-character prefixes, and hashing a 10,000-character string `"x" * 10000` will still produce a 64-character SHA-256 hex digest.
- **Run command:**
  ```powershell
  python exp1.py
  ```
- **Recorded Output:**
  ```text
  625da44e4eaf58d6
  ef7797e13d3a7552
  64
  ```
- **Result:** Confirmed. A single-character case change (`B` → `b`) yields a completely unrelated digest (avalanche effect), and SHA-256 always outputs 64 hex characters regardless of input length.

---

### Experiment 2: Transactions (`exp2.py`)

- **Aim:** Fingerprint individual transactions and compute account balances by replaying the chain.
- **Prediction (written before running):** Changing the transaction amount from `50` to `51` will produce two completely different hashes. `balances(chain)` will replay the 3 blocks (`SYSTEM -> Asha 100`, `Asha -> Ravi 50`, `Ravi -> Meena 20`) and return `{'Asha': 50, 'Ravi': 30, 'Meena': 20}`.
- **Run command:**
  ```powershell
  python exp2.py
  ```
- **Recorded Output:**
  ```text
  66dd1332d783e019
  faa72fc6967a42ac
  {'Asha': 50, 'Ravi': 30, 'Meena': 20}
  ```
- **Result:** Confirmed. Every transaction produces a unique SHA-256 fingerprint (`json.dumps(t, sort_keys=True)` ensures deterministic key ordering), and `balances(chain)` derives final holdings from the full transaction history.

---

### Experiment 3: Blocks and Linking (`exp3.py`)

- **Aim:** Verify that each block stores the previous block's hash and passes `validate(chain)`.
- **Prediction (written before running):** `show(chain)` will display Blocks `0`, `1`, and `2` with hashes starting with `"000"`, Block `0` having `prev_hash` `000000000000`, Block `1`'s `prev_hash` matching Block `0`'s `hash`, and Block `2`'s `prev_hash` matching Block `1`'s `hash`. `validate(chain)` will print `Chain is VALID`.
- **Run command:**
  ```powershell
  python exp3.py
  ```
- **Recorded Output:**
  ```text
  0 nonce 354 | 000000000000 -> 000ffe5012ae
  1 nonce 10736 | 000ffe5012ae -> 000f85dcfecd
  2 nonce 1003 | 000f85dcfecd -> 00071a07b159
  Chain is VALID
  ```
- **Result:** Confirmed. Each block's `prev_hash` equals the hash of the preceding block (`000ffe5012ae` links Block 0 → 1; `000f85dcfecd` links Block 1 → 2).

---

### Experiment 4: Tampering (`exp4.py`)

- **Aim:** Edit Asha's payment in Block 1 from `50` to `500` and trace why tampering is detected at each repair attempt.
- **Prediction (written before running):**
  - **Step A** (edit `amount` to `500`): `Block 1` will fail the hash check (`contents do not match hash`).
  - **Step B** (recompute `chain[1]["hash"]` without mining): `Block 1` will pass the hash equality check, then fail proof of work (`no proof of work`).
  - **Step C** (re-mine `Block 1`): `Block 1` will pass both hash and PoW checks, but `Block 2` still stores the old `prev_hash` and will fail (`broken link to block 1`).
  - **Step D** (re-mine `Block 2` using the new `Block 1` hash): All checks will pass (`Chain is VALID`), leaving Asha with an impossible negative balance (`-400`) because the base `validate()` does not verify funds or signatures.
- **Run command:**
  ```powershell
  python exp4.py
  ```
- **Recorded Output:**
  ```text
  A: Block 1 INVALID: contents do not match hash
  B: Block 1 INVALID: no proof of work
  C: Block 2 INVALID: broken link to block 1
  D: Chain is VALID
  {'Asha': -400, 'Ravi': 480, 'Meena': 20}
  ```
- **Result:** Confirmed. Tampering with an earlier block forces an attacker to re-mine not just the altered block, but every subsequent block in the chain. Even then, structural validity alone does not stop overspending without balance/signature rules.

---

### Experiment 5: Mining Difficulty (`exp5.py`)

- **Aim:** Measure how mining work (attempts and seconds) scales as leading-zero difficulty grows from `1` to `5`.
- **Prediction (written before running):** Because each extra leading hexadecimal zero reduces the probability of a valid hash by a factor of `1/16`, required attempts and runtime will grow sharply (roughly `16x` per difficulty step on average). Attempt counts will match across computers because hashing is deterministic (`index=9`, `transactions=[]`, `prev_hash="0"*64`, `nonce` starting at `0`), while elapsed seconds depend on CPU speed.
- **Run command:**
  ```powershell
  python exp5.py
  ```
- **Recorded Output:**
  ```text
  1 5 0.0
  2 198 0.005
  3 509 0.012
  4 38946 1.005
  5 467175 12.102
  ```
- **Result:** Confirmed. The deterministic attempt counts (`5`, `198`, `509`, `38946`, `467175`) match the lab reference exactly, while execution time scales to `12.102` seconds at difficulty `5` on this machine.

---

## Explanation of Chain Linking and Tampering

1. **How Chain Linking Works:**
   Each block computes its `hash` over `{"index", "transactions", "prev_hash", "nonce"}`. Because `prev_hash` is included inside the hashed body of block `i`, block `i`'s hash depends directly on block `i - 1`'s hash, which in turn depends on block `i - 2`'s hash, all the way back to Block `0`:
   ```text
   Block 0 (prev: 000000000000) --hash--> 000ffe5012ae
                                              |
                                              v
   Block 1 (prev: 000ffe5012ae) --hash--> 000f85dcfecd
                                              |
                                              v
   Block 2 (prev: 000f85dcfecd) --hash--> 00071a07b159
   ```
2. **Why Tampering Is Caught (Step-by-Step):**
   - **Content Check (`b["hash"] != block_hash(b)`):** Editing any transaction field (Step A) immediately changes `block_hash(b)`, mismatching the stored `b["hash"]`.
   - **Proof-of-Work Check (`not b["hash"].startswith("0" * DIFFICULTY)`):** Simply calling `block_hash(b)` (Step B) fixes the hash mismatch, but an unmined SHA-256 digest almost certainly fails the `"000"` prefix rule (`1 / 4096` chance).
   - **Link Check (`b["prev_hash"] != chain[i - 1]["hash"]`):** Re-mining Block 1 (Step C) finds a new `nonce` whose hash starts with `"000"`, which changes `chain[1]["hash"]`. Block 2 still stores the *old* Block 1 hash (`000f85dcfecd`), breaking the link at Block 2.
   - **Cascade Effect:** To produce a structurally valid chain after altering Block 1, every later block (Block 2, 3, ..., N) must also be re-mined (Step D). In a real network where honest nodes keep extending the longest valid chain, an attacker cannot out-compute the network to rewrite history.

---

## Student Challenges (`challenge.py`)

Run command:

```powershell
python challenge.py
```

### Challenge 1: Add Block 3 with Two Transactions and Validate

- **Implementation:** Deep-copied `chain` from `chain.py` and appended:
  ```python
  mine(3, [tx("Asha", "Meena", 10), tx("Ravi", "Asha", 15)], c1[-1]["hash"])
  ```
- **Prediction:** Mining Block 3 links it to Block 2's hash (`00071a07b159`), `validate` returns `"Chain is VALID"`, and balances update from `{'Asha': 50, 'Ravi': 30, 'Meena': 20}` to `{'Asha': 55, 'Ravi': 15, 'Meena': 30}` (still totaling `100`).
- **Recorded Output:**
  ```text
  === Challenge 1: Add block 3 with two transactions ===
  0 nonce 354 | 000000000000 -> 000ffe5012ae
  1 nonce 10736 | 000ffe5012ae -> 000f85dcfecd
  2 nonce 1003 | 000f85dcfecd -> 00071a07b159
  3 nonce 2411 | 00071a07b159 -> 0007cc8b9b08
  Validate: Chain is VALID
  Balances: {'Asha': 55, 'Ravi': 15, 'Meena': 30}
  ```

### Challenge 2: Delete Block 1 with `del chain[1]` and Explain the Message

- **Prediction:** Removing `chain[1]` shifts old Block 2 into list index `1`. Because old Block 2's `prev_hash` (`000f85dcfecd`) does not match `chain[0]["hash"]` (`000ffe5012ae`), `validate` will return `Block 1 INVALID: broken link to block 0`.
- **Recorded Output:**
  ```text
  === Challenge 2: Delete block 1 with del chain[1] ===
  0 nonce 354 | 000000000000 -> 000ffe5012ae
  2 nonce 1003 | 000f85dcfecd -> 00071a07b159
  Validate: Block 1 INVALID: broken link to block 0
  ```
- **Explanation:** `validate` loops with `for i, b in enumerate(chain):`, so `i` is the block's **list position**, not `b["index"]`. After `del c2[1]`, old Block 2 (`b["index"] == 2`) sits at list index `i = 1`. Its own hash and proof of work are intact, so it passes the first two checks, then fails `b["prev_hash"] != chain[0]["hash"]` because `000f85dcfecd != 000ffe5012ae`, returning `Block 1 INVALID: broken link to block 0`.

### Challenge 3 (Stretch): Reject Transactions That Spend More Than the Sender Has

- **Implementation (`validate_with_balances` in `challenge.py`):** Replays blocks and transactions in order while maintaining a running `bal` dictionary. After checking hash integrity, proof of work, and `prev_hash` linkage for each block, each transaction is checked for negative amounts and (for any sender other than `"SYSTEM"`) whether `amount > bal.get(sender, 0)`, updating `bal[sender]` and `bal[receiver]` immediately after each valid transaction so intra-block sequential spending is tracked accurately.
- **Prediction:** The base 3-block chain and Challenge 1's 4-block chain will still return `Chain is VALID`, whereas Experiment 4's re-mined tampered chain (`Asha -> Ravi: 500`), an overspending Block 3 (`Ravi -> Meena: 100` when Ravi has `30`), an unfunded unknown sender (`Kiran -> Meena: 10`), and a sequential intra-block overspend (`Asha` spends `40` then `20` out of `50`) will all be rejected with `insufficient funds`.
- **Recorded Output:**
  ```text
  === Challenge 3 (Stretch): Validate rejecting overspending ===
  1) Original 3-block chain: Chain is VALID
  2) 4-block valid chain: Chain is VALID
  3) Re-mined tampered chain (old validate): Chain is VALID
     Re-mined tampered chain (new validate): Block 1 INVALID: insufficient funds for Asha (has 100, tried to send 500)
  4) Block 3 overspend (Ravi sends 100, has 30): Block 3 INVALID: insufficient funds for Ravi (has 30, tried to send 100)
  5) Block 3 unknown sender (Kiran sends 10, has 0): Block 3 INVALID: insufficient funds for Kiran (has 0, tried to send 10)
  6) Block 3 sequential overspend (Asha sends 40 then 20, had 50): Block 3 INVALID: insufficient funds for Asha (has 10, tried to send 20)
  ```

---

## Check Your Understanding

1. **Why does changing one amount change the block's hash?**
   Because `transactions` is included in `body = {k: b[k] for k in ("index", "transactions", "prev_hash", "nonce")}` before calling `sha(json.dumps(body, sort_keys=True))`. Changing even one digit in an amount alters the serialized JSON input, triggering SHA-256's avalanche effect and producing a completely different hash.

2. **Which field links a block to the previous one?**
   `prev_hash`, which stores the SHA-256 `hash` of the preceding block (`chain[i - 1]["hash"]`).

3. **What does the nonce do?**
   The `nonce` is a counter incremented from `0` during mining (`mine()`) so that the block's hashed contents produce a digest starting with the required number of leading zeros (`"0" * difficulty`).

4. **After editing block 1, why is recalculating its hash not enough?**
   First, a single recalculated hash almost certainly does not satisfy the proof-of-work rule (`"000"` prefix), failing `no proof of work`. Second, even after re-mining block 1 to satisfy proof of work, block 2's `prev_hash` still contains block 1's old hash, failing `broken link to block 1`.

5. **Does a valid chain prove that every transaction is honest?**
   No. The base `validate()` only checks structural integrity (hash match, proof of work, and `prev_hash` linking). Without balance verification (added in Challenge 3) and cryptographic digital signatures (used in real blockchains to prove sender authorization), someone could still construct a structurally valid chain containing overspends or unauthorized transfers.
