# Experiment code and outputs

Use the existing project layout. Start with a few files and create packages only when the implementation needs them.

| Location | Responsibility |
|---|---|
| `data/` | General input checks, reusable preparation and its instructions |
| `experiments/configs/` | Versioned configuration for each distinct variant |
| `experiments/src/` | Model, dataset loader, transforms fitted within each training split, training and evaluation |
| `experiments/scripts/` | Thin entry points and table generation |
| `experiments/tests/` | Data, metric and reproducibility checks |
| `experiments/requirements.txt` | Project dependencies and versions |
| `experiments/registry/experiments.csv` | One row per run, including its state and result paths |
| `results/data/` and `results/tables/` | Immutable numerical outputs by run and traceable summaries |
| `results/logs/<experiment-id>/` | Run state, configuration snapshot and logs |
| `results/checkpoints/` | Model checkpoints identified by run when needed |
| `results/figures/` | Plot code, editable sources and exports together, e.g. `comparison.py` and `comparison.pdf`. Prefix diagnostics with the experiment ID. |

Freeze the inputs, configuration, split, seed, code, environment, hardware and success criteria before the run. Use a new experiment ID for each launch or retry. Preserve the evidence for earlier results.

For authorized remote work, transfer only the agreed code, configuration and dependency files under `experiments/`. Confirm dataset access separately. Record the remote staging location and its local mapping. Verify the identity, terminal status and hashes of returned outputs. Merge the approved run records through a single registry writer. Never replace the entire registry or results tree with a remote copy.
