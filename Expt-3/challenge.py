import copy
from chain import DIFFICULTY, block_hash, mine, tx, validate as base_validate, show, balances, chain as base_chain


def validate_with_balances(chain):
    """Validate hash integrity, proof of work, block links, and sender balances."""
    bal = {}
    for i, b in enumerate(chain):
        if b["hash"] != block_hash(b):
            return f"Block {i} INVALID: contents do not match hash"
        if not b["hash"].startswith("0" * DIFFICULTY):
            return f"Block {i} INVALID: no proof of work"
        if i > 0 and b["prev_hash"] != chain[i - 1]["hash"]:
            return f"Block {i} INVALID: broken link to block {i - 1}"
        for t in b["transactions"]:
            sender, receiver, amount = t["from"], t["to"], t["amount"]
            if amount < 0:
                return f"Block {i} INVALID: negative amount from {sender}"
            if sender != "SYSTEM":
                available = bal.get(sender, 0)
                if amount > available:
                    return (
                        f"Block {i} INVALID: insufficient funds for {sender} "
                        f"(has {available}, tried to send {amount})"
                    )
                bal[sender] = available - amount
            bal[receiver] = bal.get(receiver, 0) + amount
    return "Chain is VALID"


def run_challenge_1():
    print("=== Challenge 1: Add block 3 with two transactions ===")
    c1 = copy.deepcopy(base_chain)
    b3_txs = [tx("Asha", "Meena", 10), tx("Ravi", "Asha", 15)]
    c1.append(mine(3, b3_txs, c1[-1]["hash"]))
    show(c1)
    print("Validate:", base_validate(c1))
    print("Balances:", balances(c1))
    return c1


def run_challenge_2():
    print("\n=== Challenge 2: Delete block 1 with del chain[1] ===")
    c2 = copy.deepcopy(base_chain)
    del c2[1]
    show(c2)
    print("Validate:", base_validate(c2))


def run_challenge_3(valid_4block_chain):
    print("\n=== Challenge 3 (Stretch): Validate rejecting overspending ===")
    print("1) Original 3-block chain:", validate_with_balances(base_chain))
    print("2) 4-block valid chain:", validate_with_balances(valid_4block_chain))

    # Case 3: Experiment 4's re-mined tampered chain (Asha sends 500 with only 100)
    tampered = copy.deepcopy(base_chain)
    tampered[1]["transactions"][0]["amount"] = 500
    tampered[1] = mine(1, tampered[1]["transactions"], tampered[0]["hash"])
    tampered[2] = mine(2, tampered[2]["transactions"], tampered[1]["hash"])
    print("3) Re-mined tampered chain (old validate):", base_validate(tampered))
    print("   Re-mined tampered chain (new validate):", validate_with_balances(tampered))

    # Case 4: Overspend in block 3 (Ravi has 30, tries to send 100)
    overspend = copy.deepcopy(base_chain)
    overspend.append(mine(3, [tx("Ravi", "Meena", 100)], overspend[-1]["hash"]))
    print("4) Block 3 overspend (Ravi sends 100, has 30):", validate_with_balances(overspend))

    # Case 5: Unknown sender with 0 balance tries to spend
    zero_bal = copy.deepcopy(base_chain)
    zero_bal.append(mine(3, [tx("Kiran", "Meena", 10)], zero_bal[-1]["hash"]))
    print("5) Block 3 unknown sender (Kiran sends 10, has 0):", validate_with_balances(zero_bal))

    # Case 6: Intra-block sequential overspend (Asha has 50: sends 40, then tries to send 20)
    intra_overspend = copy.deepcopy(base_chain)
    intra_overspend.append(
        mine(3, [tx("Asha", "Meena", 40), tx("Asha", "Ravi", 20)], intra_overspend[-1]["hash"])
    )
    print(
        "6) Block 3 sequential overspend (Asha sends 40 then 20, had 50):",
        validate_with_balances(intra_overspend),
    )


if __name__ == "__main__":
    c1 = run_challenge_1()
    run_challenge_2()
    run_challenge_3(c1)
