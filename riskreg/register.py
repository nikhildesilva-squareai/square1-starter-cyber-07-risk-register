"""
The risk-register engine — pure functions, no I/O beyond reading the provided CSVs.
These operate on plain dicts/lists so they're fast, testable, and deterministic. The
contract tests in tests/test_riskreg.py pin down the exact behaviour; make them pass,
then use these from cli.py to produce the prioritised register and the gap report.

Scoring model (documented in dataset/data_dictionary.md):
    base       = likelihood * impact
    coverage   = mean control effectiveness for the affected asset
                 (implemented=1.0, partial=0.5, missing=0.0; no controls -> 0.0)
    residual   = base * (1 - 0.6 * coverage)
    risk_score = round(residual * (1 + 0.10 * (criticality - 3)), 2)

A GAP is any control whose status is missing/partial on a high-criticality asset
(criticality >= 4).
"""
from __future__ import annotations

import csv

# Status -> control effectiveness weight.
STATUS_WEIGHT = {"implemented": 1.0, "partial": 0.5, "missing": 0.0}
COVERAGE_BUYDOWN = 0.60
CRITICALITY_TILT = 0.10
HIGH_CRITICALITY = 4


def load_inventory(path: str) -> dict:
    """Load asset_inventory.csv into a dict keyed by asset name.

    Each value is the asset's row as a dict, with `criticality` cast to int.

    Example:
      load_inventory("dataset/asset_inventory.csv")["Customer Database"]["criticality"] -> 5

    TODO:
      - read the CSV (csv.DictReader)
      - return {asset_name: {..row.., "criticality": int(criticality)}}
    """
    raise NotImplementedError("Implement load_inventory")


def load_threats(path: str) -> list:
    """Load threats.csv into a list of dicts, with likelihood/impact cast to int.

    TODO:
      - read the CSV
      - cast `likelihood` and `impact` to int on each row
    """
    raise NotImplementedError("Implement load_threats")


def load_controls(path: str) -> list:
    """Load controls.csv into a list of dicts.

    Leave the raw `status` strings as-is here — normalisation (trim + lower-case)
    happens in control_coverage / gap_analysis so messy values are handled in one
    place.

    TODO:
      - read the CSV into a list of dicts
    """
    raise NotImplementedError("Implement load_controls")


def control_coverage(asset: str, controls: list) -> float:
    """Return the mean control effectiveness for one asset (0.0 if it has none).

    Normalise each status (strip + lower-case) before looking up its weight, so
    values like " Partial " score correctly. An asset with no matching control rows
    must return 0.0 (worst case) — not raise.

    TODO:
      - select controls whose protects_asset == asset
      - map each normalised status to STATUS_WEIGHT
      - return the mean, or 0.0 if there are none
    """
    raise NotImplementedError("Implement control_coverage")


def risk_score(likelihood: int, impact: int, coverage: float, criticality: int) -> float:
    """Compute the residual risk score for one threat.

    base = likelihood * impact
    residual = base * (1 - COVERAGE_BUYDOWN * coverage)
    score = round(residual * (1 + CRITICALITY_TILT * (criticality - 3)), 2)

    TODO:
      - implement the three lines above and return the rounded score
    """
    raise NotImplementedError("Implement risk_score")


def build_register(inventory: dict, threats: list, controls: list) -> list:
    """Score every threat and return the prioritised register (highest risk first).

    Each entry should carry at least the threat, the affected asset, and its
    risk_score. Sort descending by risk_score.

    TODO:
      - for each threat, look up the asset's criticality and control coverage
      - compute risk_score and collect a row
      - return the list sorted by risk_score, descending
    """
    raise NotImplementedError("Implement build_register")


def gap_analysis(inventory: dict, controls: list) -> list:
    """Return the control gaps: missing/partial controls on high-criticality assets.

    A gap is a control whose normalised status is "missing" or "partial" AND whose
    protected asset has criticality >= HIGH_CRITICALITY. Each returned gap should
    keep enough context to act on it — at least the control, the asset, the status,
    and the framework mapping (nist_csf, iso_27001_annex_a).

    TODO:
      - normalise each control's status
      - keep controls that are missing/partial on a criticality>=4 asset
      - return them (with their framework mapping intact)
    """
    raise NotImplementedError("Implement gap_analysis")
