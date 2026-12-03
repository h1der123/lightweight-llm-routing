# ICSIE reproducibility release v2

This release accompanies *Lightweight Query Complexity Estimation for Cost-Efficient LLM Routing: A Simulation Study*. It is a synthetic simulation, not a real-LLM experiment.

## Reproduce

Tested with Python 3.13.5, NumPy 2.3.5, and Matplotlib 3.10.8. Run from this directory in a clean environment:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell (instead): .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python verify.py
```

`verify.py` imports `revised.py`, which regenerates `revised_results.json`, then independently calculates split/assignment/frontier diagnostics and regenerates `diagnostics.json` and `revised_figure.png`. The original `experiment.py` provides templates, generation and feature extraction; its legacy `split` field is ignored by the revised experiment. Do not use its legacy main routine to reproduce the revised paper. Seeds: 2026 and 1–30; group split shuffle: seed+900; difficulty shuffle: seed+800; family fold shuffle: 5. Family IDs are zero-based. The results file includes test costs, expected success and excess, positive-part budget violations, thresholds and tier counts; fold indices in JSON are 0–3, manuscript folds 1–4. The diagnostics file includes test assignment differences for ablations, fixed-tier means, per-scenario tier counts, and calibration-only query-blind weights. `SHA256SUMS.txt` records the exact supplied files.

## Publish to the existing repository

The archive has NOT been pushed to GitHub. In your own clone of https://github.com/h1der123/lightweight-llm-routing, copy this release directory (without `.venv` or `__pycache__`) to `releases/icsie-v2/`, then run:

```bash
git add releases/icsie-v2
git commit -m "Add verified ICSIE simulation revision v2"
git tag -a icsie-v2 -m "ICSIE simulation revision v2"
git push origin HEAD
git push origin icsie-v2
git rev-parse HEAD
```

Alternatively, upload these files through GitHub's Add file > Upload files interface, commit them, and create the tag in Releases. After confirming the commit/tag exists publicly, replace the manuscript's statement that the revision has not been publicly archived with the permanent commit or release URL. Do not cite the previous archive's commit as the new release. Keep this release's checksum in the paper or supplement.
