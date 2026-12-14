# Notebook inventory and execution provenance

The current reproducibility package uses the following six filenames, in execution order.

| Order | Notebook | Role |
| ---: | --- | --- |
| 1 | `HOA_Main_Experiments_1.ipynb` | Core benchmarks, geometry and intervention tests, source arithmetic, long-horizon and high-dimensional runs, and derived summaries. |
| 2 | `HOA_Rare_Improvement_2.ipynb` | Conditional probability and checkpoint convolution calculations. |
| 3 | `HOA_Adaptive_Trajectories_3.ipynb` | Adaptive trajectories and independent forward validation. |
| 4 | `HOA_Extended_Validation_4.ipynb` | Full checkpoint-grid calculation, first-exit calibration, and trajectory checks. |
| 5 | `HOA_Clipping_Validation_5.ipynb` | Clipping-aware probability validation. |
| 6 | `HOA_Figure_Generation_6.ipynb` | Publication figures. |

## Execution environment

The archived expanded-validation workflow recorded Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, and pandas 2.2.3. The later consistency-check environment used these versions and Matplotlib 3.10.8. The `requirements.txt` file identifies dependencies rather than a complete historical environment lock.

The native source verification used GNU Octave 10.3.0. Its console output is retained in `native_verification/native_run.log`.

## Measured consistency-check execution times

The following are elapsed seconds measured during a separate consistency audit of the current notebooks, using one particular execution environment. They are not optimizer runtime benchmarks.

| Notebook | Measured scope | Elapsed seconds |
| --- | --- | ---: |
| 1 | Selected fresh benchmark, entry, ablation, mixed-box and origin-centered cells | 93.6 |
| 1 | Separate derived-summary and arithmetic-check cells using archived run-level results | 5.8 |
| 2 | All cells, using archived prerequisites | 28.3 |
| 3 | All cells, including independent forward validation | 175.7 |
| 4 | All cells, using archived prerequisites and the checkpoint outputs | 36.0 |
| 5 | All cells | 0.1 |
| 6 | All cells, using numerical results | 7.9 |

The complete notebook 1, including the 100,000-generation runs and all high-dimensional continuations, was **not** independently rerun in this audit. Historical runtimes for the full core notebook and the other legacy notebook executions are not available from the notebook metadata.

The checks and times above document which portions were actually executed. Runtime depends on hardware, software versions, and the selected output workload. The accompanying `reproducibility_audit.md` records the archived results and protocol checks.

## Revised command-line runner validation

The revised runner executed notebooks 2, 4, 5 and 6 against a separate copy of the required archived outputs, with elapsed times of 23.3, 29.3, 1.6 and 6.8 seconds, respectively. In addition to syntax preflight and archive checksum verification, the runner was tested on an identical archive copy and on the regenerated outputs. The complete notebook 1 was not rerun during this packaging update. The validation of notebook 3 described above remains a separate full execution check.
