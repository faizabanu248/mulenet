"""
MuleNet (Simple Version) - Mule Account Detector
================================================
A "mule account" is a bank account that criminals use to pass stolen
money along quickly, so the money is hard to trace.

What this program does:
  1. Creates fake bank accounts and transactions (no real data needed)
  2. Calculates simple behaviour numbers for each account
  3. Gives each account a risk score from 0 to 100
  4. Finds "mule rings" (groups of suspicious accounts sending money to each other)
  5. Prints a report

Only standard Python is used - no installs needed.
"""

import random

random.seed(42)  # same random numbers every run, so results are repeatable


# ---------------------------------------------------------------
# STEP 1: Create fake data
# ---------------------------------------------------------------
def create_accounts(normal_count=20, mule_count=5):
    normal = [f"ACC{i:03d}" for i in range(1, normal_count + 1)]
    mules = [f"MULE{i}" for i in range(1, mule_count + 1)]
    return normal, mules


def create_transactions(normal, mules):
    """Each transaction is a dictionary: sender, receiver, amount, hour."""
    transactions = []

    # Normal people: random payments at random times
    for _ in range(80):
        sender, receiver = random.sample(normal, 2)
        transactions.append({
            "sender": sender,
            "receiver": receiver,
            "amount": random.randint(100, 5000),
            "hour": random.randint(0, 72),
        })

    # Mule ring: stolen money arrives, then is passed on quickly
    hour = 10
    for victim in random.sample(normal, 4):
        amount = random.randint(20000, 50000)
        transactions.append({"sender": victim, "receiver": mules[0],
                             "amount": amount, "hour": hour})
        # Money hops from mule to mule within 1 hour, a small cut kept each time
        for i in range(len(mules) - 1):
            amount = int(amount * 0.95)
            hour += 1
            transactions.append({"sender": mules[i], "receiver": mules[i + 1],
                                 "amount": amount, "hour": hour})
        hour += 5

    return transactions


# ---------------------------------------------------------------
# STEP 2: Calculate behaviour features for each account
# ---------------------------------------------------------------
def calculate_features(accounts, transactions):
    features = {}
    for acc in accounts:
        money_in = sum(t["amount"] for t in transactions if t["receiver"] == acc)
        money_out = sum(t["amount"] for t in transactions if t["sender"] == acc)
        senders = {t["sender"] for t in transactions if t["receiver"] == acc}

        # How fast does money leave after it arrives?
        in_hours = [t["hour"] for t in transactions if t["receiver"] == acc]
        out_hours = [t["hour"] for t in transactions if t["sender"] == acc]
        if in_hours and out_hours:
            gaps = []
            for h_in in in_hours:
                later = [h for h in out_hours if h >= h_in]
                if later:
                    gaps.append(min(later) - h_in)
            avg_gap = sum(gaps) / len(gaps) if gaps else 99
        else:
            avg_gap = 99  # money never passed on

        # Pass-through ratio: money out / money in (close to 1 = suspicious)
        pass_through = money_out / money_in if money_in > 0 else 0

        features[acc] = {
            "money_in": money_in,
            "money_out": money_out,
            "pass_through": round(pass_through, 2),
            "avg_gap_hours": round(avg_gap, 1),
            "unique_senders": len(senders),
        }
    return features


# ---------------------------------------------------------------
# STEP 3: Give each account a risk score (simple rules)
# ---------------------------------------------------------------
def risk_score(f):
    score = 0
    reasons = []

    if 0.85 <= f["pass_through"] <= 1.05:
        score += 40
        reasons.append("passes on almost all money it receives")
    if f["avg_gap_hours"] <= 2:
        score += 30
        reasons.append("sends money out within 2 hours")
    if f["money_in"] > 50000:
        score += 20
        reasons.append("receives large amounts")
    if f["unique_senders"] >= 3 and f["money_in"] > 50000:
        score += 10
        reasons.append("money comes from many people")

    return min(score, 100), reasons


# ---------------------------------------------------------------
# STEP 4: Find mule rings (connected suspicious accounts)
# ---------------------------------------------------------------
def find_rings(flagged, transactions):
    # Link two flagged accounts if money moved between them
    links = {acc: set() for acc in flagged}
    for t in transactions:
        if t["sender"] in flagged and t["receiver"] in flagged:
            links[t["sender"]].add(t["receiver"])
            links[t["receiver"]].add(t["sender"])

    # Group connected accounts together (simple search)
    visited, rings = set(), []
    for start in flagged:
        if start in visited:
            continue
        group, to_visit = [], [start]
        while to_visit:
            acc = to_visit.pop()
            if acc not in visited:
                visited.add(acc)
                group.append(acc)
                to_visit.extend(links[acc])
        if len(group) >= 2:
            rings.append(sorted(group))
    return rings


# ---------------------------------------------------------------
# STEP 5: Run everything and print a report
# ---------------------------------------------------------------
def main():
    normal, mules = create_accounts()
    accounts = normal + mules
    transactions = create_transactions(normal, mules)
    features = calculate_features(accounts, transactions)

    print("=" * 60)
    print("        MuleNet - Mule Account Detection Report")
    print("=" * 60)
    print(f"Accounts checked: {len(accounts)}   Transactions: {len(transactions)}\n")

    THRESHOLD = 60
    flagged = []
    results = []
    for acc in accounts:
        score, reasons = risk_score(features[acc])
        results.append((score, acc, reasons))
        if score >= THRESHOLD:
            flagged.append(acc)

    print("Top risky accounts:")
    for score, acc, reasons in sorted(results, reverse=True)[:8]:
        status = "FLAGGED" if score >= THRESHOLD else "ok"
        print(f"  {acc:8} score {score:3}/100  [{status}]")
        for r in reasons:
            print(f"      - {r}")

    rings = find_rings(flagged, transactions)
    print(f"\nMule rings found: {len(rings)}")
    for i, ring in enumerate(rings, 1):
        print(f"  Ring {i}: {' -> '.join(ring)}")

    # Check how well it worked (we know the real answer because data is fake)
    caught = len(set(flagged) & set(mules))
    wrong = len(set(flagged) - set(mules))
    print(f"\nReal mules caught: {caught}/{len(mules)}")
    print(f"Innocent accounts wrongly flagged: {wrong}")


if __name__ == "__main__":
    main()
