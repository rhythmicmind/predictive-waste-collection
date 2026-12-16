# Predictive Waste Collection

IoT-driven predictive waste collection under missing telemetry and flood disruption: a Zanzibar pilot design.

**Research guide:** Prof. Manoj Kumar | IIT Madras Zanzibar

## Status
This repository is a reconstructed starter simulation inspired by the research project. It is not the original paper implementation, a field deployment, or a reproduction of published results. The underlying CV lists an accepted, unpublished workshop paper; this repository does not establish its publication status.

## Overview
Missing fill-level observations can cause urgent waste bins to be overlooked; flooded roads can make collection routes infeasible. This prototype compares a trend-based fill predictor with a last-observed baseline, using the same closure-aware routing policy. A perfect-information reference uses held-out actual fill levels.

## Quick start
Requires Python 3.10+; no external dependencies.

```bash
python -m unittest discover -s tests -v
python -m src.experiment --seeds 30
```

The experiment exports `results/runs.csv` and `results/summary.csv`. Use `--output` to choose another directory.

## Architecture

```mermaid
flowchart TD
  A[Synthetic bin telemetry] --> B[Available-reading trend forecast]
  C[Synthetic road network] --> D[Remove disrupted edges]
  D --> E[Dijkstra shortest paths]
  B --> F[Priority-distance greedy routing]
  E --> F
  F --> G[Budget-feasible collection stops and depot return]
  G --> H[Evaluation against held-out fill levels]
```

## Results
810 method evaluations: 3 missingness levels × 3 closure probabilities × 30 seeds × 3 methods. All nine automated tests passed locally when packaging the starter.

Representative scenario (30% telemetry loss, 20% closure probability):

| Metric | Last observed | Predictive | Perfect information |
|---|---:|---:|---:|
| Mean urgent recall | 46.88% | 71.62% | 84.33% |
| Fill MAE (percentage points) | 10.56 | 4.24 | 0.00 |
| Mean urgent bins served | 3.63 | 5.67 | 6.63 |
| Mean travel (grid units) | 18.13 | 20.93 | 21.67 |

These are simulated results only. Higher coverage comes with higher average travel; no claim of distance reduction is made. Perfect information is not a guaranteed optimal solution. See [methodology](docs/methodology.md) for assumptions and metric definitions.

## Repository layout
- `src/simulation.py`: synthetic scenarios, prediction, shortest paths and routing.
- `src/experiment.py`: deterministic benchmark runner.
- `tests/`: automated tests.
- `results/`: raw and aggregated benchmark outputs.
- `data/README.md`: data provenance and limitations.
- `docs/methodology.md`: experimental design and limitations.
- `.github/workflows/tests.yml`: continuous integration.

## Next steps
Integrate permitted real bin telemetry and road topology, evaluate spatially correlated disruptions and nonrandom missingness, model vehicle capacity and service times, compare with stronger routing baselines, and validate against operational requirements. No real-world deployment or navigation is supported by this starter.
