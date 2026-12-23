---
name: experiment-runner
description: "Run planned local-first training or evaluation with provenance and immutable run records. Use for Stage 2 execution; cloud launches need authorization."
---

# Experiment Runner

Execute approved experiments from immutable configuration to verified artifacts. For an existing job start with its state in 07 and the resumption checks in step 4. Reuse a valid smoke test for unchanged conditions.

## Inputs

- `docs/05_experiment_plan.md` — claim, run order, baselines, metrics, stop rules;
- `docs/06_result_tables.md` — result cells and provenance links to fill;
- `docs/07_experiment_tracker.md` — run history and deviations;
- `docs/04_methodology.md` and `docs/03_idea_report.md` — method and claims;
- project code, data contract, immutable configs, and environment description.

Formal comparisons require Gate B. A bounded exploratory pilot or smoke may run earlier with the question/decision in 03 and the minimum protocol in 05: inputs and access boundary, exploratory purpose, metric/readout, expected outputs, resource ceiling and stop rule. Read only the applicable method and result records; do not require the not-yet-decided full method or experiment matrix. Use the same registry and new run IDs, link the observed evidence back to 03, and preserve test-exposure consequences for later confirmatory work.

## Execution contract

Keep reusable dataset preparation in `data/`. Place model, training, evaluation and split-dependent transforms in `experiments/src/`. Keep launchers and aggregation commands thin in `experiments/scripts/`. For remote work, stage only authorized inputs independently of code. Record run paths in the registry. Put automatic diagnostic plots directly under `results/figures/` with the experiment ID in the filename. Preserve previously bound paths.

### 1. Discover

1. Read the project `AGENTS.md`, environment files, entry points, configs, tests, registry,
   data boundary, and expected outputs.
2. Detect the active project environment and, for resource-sensitive work, reuse an available
   project/environment detector or targeted read-only probes. Separate host inventory from
   process/container/scheduler allocation and runtime-usable resources; a visible GPU is not
   proof that the project framework can use it. Missing observations remain unknown, not unlimited.
   Do not assume a global Conda environment, reconfigure global package mirrors, or install into
   an unrelated interpreter.
3. Resolve the exact claim, config, dataset/split, baseline, metric, seed policy, cost limit,
   and stop condition for the next run.

### 2. Preflight

1. Create a new experiment ID and freeze the config; never edit a config tied to a reported run.
2. Validate imports, configuration parsing, data schema/shape/unit checks, split leakage,
   output/log/checkpoint paths, metric implementation, and available disk/memory/accelerator.
3. Record missing dependencies and proposed environment changes before applying them.
4. Distinguish static plausibility from runtime evidence. A lint, import, or compile pass is not
   proof that training or evaluation works.

For a resource-sensitive run, check effective CPU/worker limits, available process memory,
assigned accelerator memory and free space at the actual input, temporary and output locations.
Use the project smoke below to establish framework/device usability and measured cost; a hardware
listing alone does not establish feasibility. Probe only what the workload needs, without stress
tests or full environment dumps. Record the observations needed for the run, not a second hardware ledger.

### 3. Local smoke

Run the smallest meaningful authorized check first:

- tiny or synthetic sample where scientifically valid;
- one forward pass and backward pass when applicable;
- one metric calculation and aggregation-unit check;
- checkpoint save/load round-trip when a saved model is needed;
- expected exit code, log, structured metric, and artifact creation.

If local hardware cannot run the smoke, report the exact limitation and obtain authorization
before using remote or paid compute.

### 4. Recorded execution

For a local command without an existing scheduler/registry integration, use `scripts/run_recorded.py` to register STARTING/RUNNING before execution and preserve terminal status, stdout/stderr, config snapshot and output hashes. It refuses reused IDs and pre-existing output paths. Example (paths are project-relative except the resolved Skill script):

```text
python -B <skill-dir>/scripts/run_recorded.py run --project . --id EXP-001 --config experiments/configs/EXP-001.json --claim C1 --dataset-version <version-or-hash> --split <split-id> --seed 7 --code-revision <commit-or-code-hash> --expect results/data/EXP-001.json --timeout 600 -- python experiments/src/train.py --config experiments/configs/EXP-001.json
python -B <skill-dir>/scripts/run_recorded.py status --project . --id EXP-001
```

Use a timeout only when termination of this newly launched child is covered by the resource contract. It does not terminate remote jobs or descendant process trees. The status command reads the last recorded state and cannot prove liveness. The helper is not a scheduler or a scientific-result validator. Keep the existing scheduler when it already provides these guarantees; do not wrap a program that independently owns the same registry. Record package versions, hardware and checkpoint paths in addition to the helper's defaults.

The helper freezes the declared execution conditions in `state.json.run_metadata` before launching the child, and preserves them through completion. All values are strings matching the registry: `claim_id`, `config_path`, `config_sha256`, `dataset_version`, `split`, `seed`, `code_revision`, `environment`, `hardware`, `command`, `started_at`, `log_path`, and `result_path`. Original Claim attribution stays in the run record; associate additional claims through 03/08 without relabelling execution history. For deterministic work use `--seed not-applicable`, rather than inventing a seed.

At successful completion the helper freezes `output_hashes` and writes `result_sha256` and `state_path` when those registry columns exist. Strict result tables compare the registry labels with `run_metadata`, the terminal `ended_at`, current config bytes and the frozen primary result hash. External schedulers supply an equivalent terminal JSON with `experiment_id`, `status: COMPLETE`, `exit_code: 0`, `config_sha256`, `ended_at`, `run_metadata` and `output_hashes`; point `state_path` to it, or use the conventional `log_path/state.json`. A CSV hash alone does not verify run conditions. These declared version labels do not prove the actual code/data contents; retain the input fingerprints and project evaluation checks required by 01/05.

1. Before launch, check the approved destination, inputs, command, resource ceilings and recovery scope. For remote or paid work, confirm coverage of transfers and termination. Request only missing scope.
2. On resumption, reconcile the run ID, live job identity, state and the last handled event in 07. If they disagree, resolve the conflict before launching or retrying. Observe an active run through the existing supervisor at the agreed cadence.
3. Launch only a pending authorized run with its own immutable ID and config. Apply the same monitoring rules. For a terminal event follow 07, including any unverified outputs and failed runs.
4. Use the 06 batch command with `--strict`, the planned metrics and an `--expect-run` for each expected new run. Route historical evidence through the retrospective audit in 06.

### 5. Diagnose and recover

1. Diagnose from the traceback, logs, metrics, config, data, and resource evidence.
2. Propose the smallest causal repair. Do not blindly divide learning rate, increase epochs,
   change the split, or weaken evaluation until a target metric appears.
3. Before another attempt, check the cumulative fault count in 07, the applicable WORKFLOW limit and remaining budget. A repair that requires rerunning uses a new immutable config snapshot and ID linked to the failure. Correct a registry mismatch from the original evidence without relaunching.

### 6. Verify and hand off

- Verify expected artifacts, metric definitions, checkpoint readability, result-table agreement,
  and experiment-registry completeness.
- Before reusing a required checkpoint/prediction file or packaging a promised artifact, compare that selected file with its producing run's frozen hash. For this helper use `python -B <skill-dir>/scripts/run_recorded.py verify --project . --id EXP-001 --artifact <project-relative-file>`; repeat `--artifact` for other required files. It reads the helper's conventional `results/logs/<id>/state.json`; a custom scheduler state uses that scheduler's equivalent check. This read-only check rejects a missing, changed or undeclared output. It does not load the model, recompute metrics or verify unrelated large files during every table build. Record the producer ID/hash as the downstream input.
- Report what was statically checked, smoke-tested, and formally executed as separate evidence.
- Continue to Gate C only when protocol integrity holds; otherwise route to rerun, design repair,
  claim weakening, or Stage 1.

## Completion report

Link the run record for execution details. Report the run ID, claim, verified outcome,
material deviations or gaps, and next action. Keep scientific interpretation in 08.

## References

| File | Open when |
|---|---|
| `references/research-discipline.md` | Planning run order, project structure, or evidence discipline |
| `references/dl-failure-patterns.md` | Diagnosing training failures without blind tuning |
| `references/gpu-setup.md` | A user-authorized remote GPU path is actually required |
| `scripts/run_recorded.py` | A local command needs durable run identity, provenance and failure records |
| `scripts/validate.sh` | Checking a generated Bash monitor of its documented format; not a heartbeat/scheduler validator |
