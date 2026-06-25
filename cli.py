"""
Entry point — reads the synthetic GRC inputs from dataset/, builds the prioritised
risk register, and runs the gap analysis. Wire this up once the riskreg/ functions
are implemented and their contract tests pass.

Usage:
    python cli.py
    python cli.py --data dataset --out outputs

It writes:
    outputs/risk_register.csv   — the prioritised register
    outputs/risk_register.md    — the same, as a markdown table
    outputs/gap_analysis.md     — missing/partial controls on high-criticality assets,
                                  grouped by NIST CSF function and ISO 27001 Annex A

The scoring model lives in riskreg/register.py and dataset/data_dictionary.md.
"""
from __future__ import annotations

import argparse
import csv
import os

from riskreg import (
    load_inventory,
    load_threats,
    load_controls,
    build_register,
    gap_analysis,
)


def main() -> None:
    ap = argparse.ArgumentParser(description="Security risk register & gap analysis")
    ap.add_argument("--data", default="dataset", help="folder with the input CSVs")
    ap.add_argument("--out", default="outputs", help="folder to write reports to")
    args = ap.parse_args()

    inventory = load_inventory(os.path.join(args.data, "asset_inventory.csv"))
    threats = load_threats(os.path.join(args.data, "threats.csv"))
    controls = load_controls(os.path.join(args.data, "controls.csv"))

    register = build_register(inventory, threats, controls)
    gaps = gap_analysis(inventory, controls)

    os.makedirs(args.out, exist_ok=True)

    # TODO (learner): write register to CSV + markdown, and a grouped gap_analysis.md,
    # then summarise the top risks/gaps and turn the gaps into ROADMAP.md.
    reg_csv = os.path.join(args.out, "risk_register.csv")
    with open(reg_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["rank", "threat", "affected_asset", "risk_score"])
        for rank, row in enumerate(register, 1):
            writer.writerow([rank, row["threat"], row["affected_asset"], row["risk_score"]])

    print(f"Wrote {reg_csv} ({len(register)} risks).")
    print(f"Found {len(gaps)} control gaps on high-criticality assets.")
    print("Top 5 risks:")
    for rank, row in enumerate(register[:5], 1):
        print(f"  {rank}. {row['risk_score']:>6}  {row['threat']}  [{row['affected_asset']}]")


if __name__ == "__main__":
    main()
