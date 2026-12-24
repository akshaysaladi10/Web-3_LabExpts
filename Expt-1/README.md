# Experiment 1: Compare Web 1.0, Web 2.0 and Web3 Architectures

**Aim:** To compare the three web architectures (Web 1.0, Web 2.0, and Web3) by building and executing a small example of each.

- **Web 1.0:** `Browser -> Web Server -> Static HTML files`
- **Web 2.0:** `Browser -> Web Server -> Application Logic -> Database`
- **Web3:** `Browser + Wallet -> RPC Node -> Smart Contract -> Blockchain`

## Files in This Folder

- `web1/index.html` — Static HTML notice board for Part A (Web 1.0).
- `web2/app.py` — Flask + SQLite message board application for Part B (Web 2.0).
- `web2/msg.db` — SQLite database storing the persisted messages (`hi`, `Hello Web 2.0`).
- `web3/MessageBoard.sol` — Solidity smart contract for Part C (Web 3.0 in Remix IDE).
- `screenshots/` — Captured browser screenshots for Parts A, B, and C.

---

## Part A: Web 1.0

Run locally from `web1/`:

```powershell
python -m http.server
```

Open `http://localhost:8000` in a browser:

![Part A - Web 1.0 Notice Board](screenshots/part_a_web1.png)

---

## Part B: Web 2.0

Install Flask and run locally from `web2/`:

```powershell
python -m pip install flask
python app.py
```

Open `http://localhost:5000`, post two messages (`hi` and `Hello Web 2.0`), then stop (`Ctrl + C`) and restart `python app.py` to confirm persistence via `msg.db`:

![Part B - Web 2.0 Posting Messages](screenshots/part_b_web2_post.png)

![Part B - Web 2.0 Persisted After Restart](screenshots/part_b_web2_persisted.png)

---

## Part C: Web 3.0 (`MessageBoard.sol` on Remix IDE)

1. **Compile in Remix IDE (`solc 0.8.34`, zero errors):**

![Part C - Remix Compile](screenshots/part_c_remix_compile.png)

2. **Deploy on `Remix VM (Osaka)` & Post `"Hello Web3"` (Account 1: `0x5B38Da6a701c568545dCfcB03FcB875f56beddC4`):**

![Part C - Remix Post](screenshots/part_c_remix_post.png)

3. **Read `messages(0)`:**
   - `0: address: sender 0x5B38Da6a701c568545dCfcB03FcB875f56beddC4`
   - `1: string: text Hello Web3`

![Part C - Read messages(0)](screenshots/part_c_remix_messages0.png)

4. **Switch to Account 2 (`0xAb8483F64d9C6d1EcF9b849Ae677dD3315835cb2`), Post `"Hello from Account 2"` & Read `messages(1)`:**
   - `0: address: sender 0xAb8483F64d9C6d1EcF9b849Ae677dD3315835cb2`
   - `1: string: text Hello from Account 2`

![Part C - Read messages(1)](screenshots/part_c_remix_messages1.png)

---

## Comparison

| Parameter | Web 1.0 | Web 2.0 | Web3 |
| :--- | :--- | :--- | :--- |
| **Content** | Static | Dynamic | Dynamic |
| **Data storage** | Server files | Central database | Blockchain, often with IPFS for large files |
| **Backend logic** | Little or none | Application server | Smart contracts |
| **Identity** | Usually anonymous | Password or OAuth | Wallet and digital signature |
| **Control** | Site owner | Platform company | Distributed, though admin keys may exist |
| **Speed** | Fast | Fast, scales well | Slower, waits for confirmation |
| **Cost to write** | Not applicable | Usually free to the user | Gas fee |
| **Examples** | Early personal sites | YouTube, Facebook | Uniswap, ENS |
