# Security Risk Register & Gap Analysis — Square 1 AI starter

**Part of [Square 1 AI](https://square1-tutor.vercel.app) · Cybersecurity · Project 7.**

✅ **Data included.** The dataset is committed in [`dataset/`](dataset/) and is the **same standardized dataset every learner uses** — so results are comparable. It is 100% synthetic and Square 1-owned (no third-party or personal data). You can also download it as a single file from the project page on Square 1.

🛡️ **Defensive & self-contained.** The core task runs offline on the included synthetic data (or a bundled local app on `127.0.0.1`) — no live targets, cloud, or network needed, and **no answer key ships**. All techniques are for **authorized testing on the provided material only**. The named heavy tool is a **stretch goal**.

MIT licensed — fork it, build on it, put it in your portfolio.

---

# Security Risk Register & Gap Analysis — starter

Starter for Square 1 AI **Cybersecurity · Project 7**. Turn three GRC spreadsheets into a
**prioritised risk register**, a **gap analysis** against NIST CSF and ISO 27001, and a
short **remediation roadmap** — the way a GRC analyst prepares for an audit.

> This is a **desk exercise on provided synthetic artifacts**. Nothing here connects to the
> internet, a real company, or any live framework instance. The data describes a fictitious
> company, *Northwind Trading Co.*, and is **synthetic, Square 1-owned, free** to use.

## Setup
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
The tool itself is **pure Python stdlib** — `requirements.txt` only pulls in `pytest` to run
the contract tests.

## The data
The data ships in `dataset/`: `asset_inventory.csv` (asset, type, owner, data_classification,
criticality), `threats.csv` (threat, affected_asset, likelihood, impact), and `controls.csv`
(control mapped to a NIST CSF function **and** an ISO 27001 Annex A reference, with status
`implemented`/`partial`/`missing`). See `dataset/data_dictionary.md` for the fields, the
scoring model, and the dirt you must handle.

## Your task
Three tests define the contract — they fail until you implement the stubs in `riskreg/`:
```bash
pytest -q
```
- `test_load_inventory` — load the asset inventory into rows keyed by asset, with
  `criticality` as an int.
- `test_risk_score` — compute the residual risk score from likelihood, impact, control
  coverage, and criticality (implemented = 1.0, partial = 0.5, missing = 0.0; coverage buys
  down up to 60%; criticality tilts ±10% per step from the mid).
- `test_gap_analysis_flags_missing_controls` — flag `missing`/`partial` controls on
  high-criticality assets as gaps (and **not** implemented controls or low-criticality ones).

Then run the tool end to end:
```bash
python cli.py                  # reads dataset/, writes the register + gap report
```
1. **Score** every threat and rank them into a prioritised register (CSV + markdown). Mind
   the dirt: ranking by raw `likelihood × impact` is **wrong** — coverage and criticality
   reorder the list.
2. **Analyse the gaps** — list missing/partial controls on high-criticality assets, grouped
   by NIST CSF function and ISO 27001 Annex A reference.
3. **Write `ROADMAP.md`** — sequence the top gaps by risk reduction vs effort, for the board.

Full brief, rubric, and references are on your Square 1 project page. MIT licensed.
