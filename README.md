# Lightweight Query Complexity Estimation for Cost-Efficient LLM Routing
Reproduction package for the simulation study. No external LLM calls, benchmark observations or paid inference are used. All probabilities and costs are synthetic assumptions.

## Run
Use Python 3 (standard library only). In this directory run:

```sh
python experiment.py
python extended.py
```

The first script produces queries.csv, results.csv, sensitivity.csv and summary.json. The second produces multiseed.csv and extended_summary.json. Logs from the verification run are included. The supplied extended_summary.json and multiseed.csv matched the regenerated files byte for byte.

The authors should review the code, assumptions and results before publication. No license or public repository is asserted; agree on publication permissions before uploading.
