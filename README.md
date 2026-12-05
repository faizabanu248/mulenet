# MuleNet – Mule Account Detection

> Built at Bits2wave Hackathon, BMSIT&M (Nov 2026)

Money mules are bank accounts used to move stolen money quickly through a chain of transfers. MuleNet is a Python tool that scores accounts for mule risk based on how money moves through them, then uses graph search to find connected **mule rings**.

## Features

- **Behaviour-based risk scoring**, using signals such as:
  - **Pass-through ratio**: how much incoming money leaves the account again
  - **Transfer speed**: how quickly money is forwarded after it arrives
- **Mule ring detection.** Accounts and transfers are modelled as a graph, and graph search finds clusters of linked suspicious accounts.
- **Results.** On test data it flagged 80% of mule accounts with zero false positives.

## Tech Stack

- Python
- Graph search for ring detection

## How It Works

```
Transaction data → Per-account features (pass-through ratio, transfer speed)
      → Risk score → Graph of transfers → Graph search → Flagged mule rings
```

## Future Improvements

- Test on a larger, real-world-scale dataset
- Add more behavioural signals (account age, number of unique senders)
- Simple dashboard to visualise flagged rings# mulenet
