"""Contract tests — fail against the starter stubs; make them pass.

These test the pure register/gap functions on tiny in-test rows. No big dataset is
read and no files are written. Keep the scoring model in sync with
dataset/data_dictionary.md.
"""
import csv

from riskreg import load_inventory, risk_score, gap_analysis


def test_load_inventory(tmp_path):
    # A 2-row inventory written to a temp CSV; criticality must come back as int.
    p = tmp_path / "inv.csv"
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["asset", "type", "owner", "data_classification", "criticality"])
        w.writerow(["Customer Database", "database", "Data Platform", "restricted", "5"])
        w.writerow(["Office Wi-Fi", "network", "IT", "internal", "2"])

    inv = load_inventory(str(p))
    assert set(inv.keys()) == {"Customer Database", "Office Wi-Fi"}
    assert inv["Customer Database"]["criticality"] == 5         # cast to int
    assert inv["Customer Database"]["data_classification"] == "restricted"
    assert inv["Office Wi-Fi"]["criticality"] == 2


def test_risk_score():
    # base = 5*5 = 25. Full coverage (1.0) buys down 60% -> 10.0. Criticality 5 tilts
    # +20% -> 12.0.
    assert risk_score(5, 5, 1.0, 5) == 12.0
    # No coverage, mid criticality (3): residual == base, no tilt.
    assert risk_score(4, 3, 0.0, 3) == 12.0
    # Partial-ish coverage 0.5 on base 16, low criticality 2 (-10%):
    # 16 * (1 - 0.6*0.5) = 11.2 ; * 0.9 = 10.08
    assert risk_score(4, 4, 0.5, 2) == 10.08
    # Coverage must lower risk: more coverage -> strictly smaller score.
    assert risk_score(5, 5, 1.0, 3) < risk_score(5, 5, 0.0, 3)


def test_gap_analysis_flags_missing_controls():
    inventory = {
        "Customer Database": {"asset": "Customer Database", "criticality": 5},
        "Public Marketing Site": {"asset": "Public Marketing Site", "criticality": 2},
    }
    controls = [
        # missing control on a HIGH-criticality asset -> a gap
        {"control": "Database encryption", "nist_csf": "Protect",
         "iso_27001_annex_a": "A.8.24", "protects_asset": "Customer Database",
         "status": "missing"},
        # partial control (messy case/whitespace) on a HIGH-criticality asset -> a gap
        {"control": "Access recertification", "nist_csf": "Identify",
         "iso_27001_annex_a": "A.5.18", "protects_asset": "Customer Database",
         "status": " Partial "},
        # implemented control on a high-criticality asset -> NOT a gap
        {"control": "Activity monitoring", "nist_csf": "Detect",
         "iso_27001_annex_a": "A.8.16", "protects_asset": "Customer Database",
         "status": "implemented"},
        # missing control on a LOW-criticality asset -> NOT a gap
        {"control": "WAF", "nist_csf": "Protect",
         "iso_27001_annex_a": "A.8.20", "protects_asset": "Public Marketing Site",
         "status": "missing"},
    ]

    gaps = gap_analysis(inventory, controls)
    flagged = {g["control"] for g in gaps}
    assert flagged == {"Database encryption", "Access recertification"}
    # framework mapping must survive so the report can group by it
    assert all("nist_csf" in g and "iso_27001_annex_a" in g for g in gaps)
