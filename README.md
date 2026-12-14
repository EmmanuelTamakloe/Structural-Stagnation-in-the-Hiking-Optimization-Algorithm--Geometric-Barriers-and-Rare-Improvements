# Structural Stagnation in the Hiking Optimization Algorithm: Geometric Barriers and Rare Improvements

**Authors:** Jie Zhou, Weiqiang Dong, and Emmanuel Tamakloe

This repository provides Supplementary material 2 (ESM_2) for the manuscript. It contains the Python implementations, computational experiments, numerical results, checkpoint populations, validation routines, and figure-generation code that support the main article and Supplementary material 1 (ESM_1). A separate native GNU Octave verification checks the released HOA implementation.

## 1. Repository contents

| File | Purpose |
| --- | --- |
| `HOA_Main_Experiments_1.ipynb` | Benchmark comparisons, translation tests, absorption and envelope diagnostics, velocity interventions, long-horizon runs, and source-arithmetic checks. |
| `HOA_Rare_Improvement_2.ipynb` | Conditional improvement probabilities and checkpoint convolution brackets. |
| `HOA_Adaptive_Trajectories_3.ipynb` | Conditional hazard analysis, evolving-population diagnostics, and independent forward validation. |
| `HOA_Extended_Validation_4.ipynb` | First-exit calibration, the full checkpoint-grid audit, and trajectory consistency checks. |
| `HOA_Clipping_Validation_5.ipynb` | Numerical validation of the projected affine proposal law and probability brackets. |
| `HOA_Figure_Generation_6.ipynb` | Generation of the long-horizon, velocity/probability, and adaptive-hazard figure panels. |
| `dynamic_experiments.py` | Supporting functions for adaptive trajectory and conditional probability calculations. |
| `extended_experiments.py` | Supporting functions for full-grid and first-exit validation. |
| `requirements.txt` | Python package dependencies. |
| `source_pins.json` | Pinned upstream source identities and checksums. |
| `SOURCE_PROVENANCE.md` | Source audit, pinned commits, and retrieval details. |
| `NOTEBOOK_RUNTIMES_AND_VERSIONS.md` | Notebook roles, execution environment, and recorded runtime provenance. |
| `audit_reproducibility.py`, `reproducibility_audit.md` | Executable archive protocol checks and their recorded results. |
| `reproduce.py` | Command-line execution of the numbered notebooks, archive verification, and numerical comparison. |
| `result_manifest.json` | SHA-256 hashes and sizes of the archived numerical outputs, figures, and recorded native verification files. |
| `results/` | Archived numerical results, checkpoint populations, and generated figures. |
| `native_verification/` | Native GNU Octave verification script and its recorded numerical results. |

The two supporting Python modules must remain in the same directory as the notebooks. The main article and ESM_1 provide the mathematical results, proofs, and interpretation of the experiments.

## 2. Installation

The Python experiments use synthetic benchmark functions and require no external datasets. MATLAB or GNU Octave is not required to run the Python notebooks.

Use Python 3.11 or later (Python 3.12 was used for the validation). Install the dependencies from the repository root:

```bash
python -m pip install -r requirements.txt
```

A virtual environment is recommended. A validated computational environment used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, and Matplotlib 3.10.8. The requirements file lists the necessary packages rather than claiming to reconstruct every historical execution environment exactly.

Launch Jupyter from the repository root:

```bash
jupyter notebook
```

## 3. Notebook execution order

**Run the six notebooks in the order indicated by the final number in each filename (1–6).** Execute all cells from top to bottom, using a fresh kernel for each notebook. Complete each notebook before proceeding to the next.

| Order | Notebook | Role in the workflow |
| ---: | --- | --- |
| 1 | `HOA_Main_Experiments_1.ipynb` | Generate the core experimental results, checkpoint populations, and long-horizon outputs. |
| 2 | `HOA_Rare_Improvement_2.ipynb` | Calculate conditional improvement probabilities and convolution brackets from the checkpoint data. |
| 3 | `HOA_Adaptive_Trajectories_3.ipynb` | Generate adaptive trajectory results and independent forward-validation outputs. |
| 4 | `HOA_Extended_Validation_4.ipynb` | Extend the checkpoint calculation to all 240 states and perform first-exit calibration and trajectory checks. |
| 5 | `HOA_Clipping_Validation_5.ipynb` | Check the clipping-aware probability calculations. |
| 6 | `HOA_Figure_Generation_6.ipynb` | Assemble publication figures from the generated results. |

Notebook 1 produces the inputs needed by subsequent analyses. Notebook 4 uses outputs from notebooks 1–3, and notebook 6 uses the results of the earlier notebooks. Do not skip the earlier notebooks when reproducing the workflow from scratch.

### Reproducing the results independently

The default output directory is `results/`. The notebooks create their output directories as needed. To preserve the supplied results, use a separate output directory for a fresh run.

On Linux or macOS, start Jupyter as follows:

```bash
export HOA_RESULTS_DIR=regenerated_results
jupyter notebook
```

On Windows PowerShell:

```powershell
$env:HOA_RESULTS_DIR = "regenerated_results"
jupyter notebook
```

Use the same output directory for all six notebooks. If Jupyter is already running, restart its server and kernels after changing the environment variable. No archived numerical results are needed as external inputs when the complete workflow is run in order.

Keep `RUN_NEW_FULL = True` in notebook 1 to regenerate the long-horizon and high-dimensional trajectories. Setting it to `False` requires the corresponding trajectory files to be present in the selected output directory.

The full workflow includes 100,000-generation experiments, high-dimensional runs, and conditional probability computations. Runtime depends on the hardware and software environment.

### Command-line reproduction (alternative to Jupyter)

The supplied runner follows exactly the same numbered execution order. It runs each notebook in a fresh Python process, with an independent output directory. From the repository root:

```bash
python reproduce.py --list
python reproduce.py
```

The first command lists the notebook names and checks the Python cell syntax. The second executes notebooks 1–6 and writes the outputs to `regenerated_results/`. The runner refuses to start a complete experiment in a nonempty output directory or overwrite the archived `results/` or `native_verification/` folders.

To use a different output folder, run:

```bash
python reproduce.py --output fresh_results
```

To rerun only one notebook, specify its number and use an output directory containing any prerequisite outputs:

```bash
python reproduce.py --notebook 6 --output fresh_results
```

### Verify and compare the results

The archive includes 82 result files (65 CSVs, one NPZ checkpoint file, and 16 PNG/PDF figure files) plus four native-verification files. The checksums in the manifest identify these original archived bytes. The included Git attributes preserve those bytes during checkout, including on systems with automatic line-ending conversion.

```bash
python reproduce.py --verify-archive
python audit_reproducibility.py
```

The first command checks the archived file sizes and SHA-256 hashes against `result_manifest.json`. The second checks selected numerical protocols, run counts, checkpoint shapes, and reported numerical quantities. These checks do not rerun the optimizer.

After generating new outputs, use:

```bash
python reproduce.py --compare --output regenerated_results
```

This compares generated CSVs and NPZ arrays with the verified `results/` archive. The default numerical tolerances are relative tolerance `1e-8` and absolute tolerance `0`. Reported numerical differences should be investigated in context, especially for very small gaps and probability calculations; tolerances can be changed explicitly with `--rtol` and `--atol`. Figures are checked for presence and byte identity, with differing figure files flagged separately for visual review rather than assumed equivalent. Missing or empty outputs and numerical differences cause a nonzero exit status. Exact byte equality is not required for numerical agreement.

The complete archived result set is retained in `results/`. No separate `reference_results/` directory is required.

## 4. Numerical results

The principal numerical outputs are listed below. Wildcards denote related run-level and summary files. Run-level results and checkpoint populations support the subsequent diagnostic calculations.

| Analysis | Principal files in the results directory |
| --- | --- |
| Benchmark translation and paired comparisons | `benchmark_runs.csv`, `benchmark_summary.csv`, `paired_translation.csv`, `one_dimensional.csv` |
| Origin-centered benchmarks and absorbing-sublevel entries | `origin_runs.csv`, `origin_summary.csv`, `origin_trace.csv` |
| Local absorption and velocity-floor intervention | `absorption_entry_runs.csv`, `absorption_entry_summary.csv`, `velocity_floor_results.csv`, `floor_ablation.csv`, `floor_ablation_runs.csv`, `intervention_paired.csv` |
| Threshold, clipping, and envelope diagnostics | `threshold_*.csv`, `uniform_threshold_*.csv`, `sweep_face_*.csv`, `drift_*.csv`, `envelope_control_*.csv`, `degree_support_geometry.csv` |
| Additional geometric and operator diagnostics | `mixed_box.csv`, `collapse_trap_runs.csv`, `wca_operator_*.csv` |
| Velocity-amplitude intervention and bootstrap intervals | `velocity_scaling_*.csv`, `new_experiments/amplitude_ci.csv` |
| Long-horizon experiments and scaling diagnostics | `new_experiments/horizon_summary.csv`, `new_experiments/long_run_diagnostics.csv`, `new_experiments/trend_diagnostics.csv`, and the underlying trajectory CSV files |
| Released-source arithmetic check in Python | `new_experiments/source_semantics_runs.csv` |
| Conditional probability calculations | `conditional_sampling_*.csv`, `checkpoint_bounds_*.csv`, `checkpoint_states.npz`, `rare_boundary_checkpoints.csv`, `rare_boundary_checkpoint_summary.csv`, `rare_boundary_convolution.csv`, `rare_boundary_convolution_summary.csv` |
| Full checkpoint-grid analysis | `full_grid26.csv`, `full_grid26_summary.csv` |
| Adaptive hazards and independent forward validation | `dynamic_trajectory_generations.csv`, `dynamic_trajectory_runs.csv`, `dynamic_trajectory_summary.csv`, `dynamic_extended_validation.csv` |
| First-exit calibration | `exit_calibration26.csv`, `exit_calibration26_summary.csv` |

For the main article, use the full numerical summaries in the following table. These contain the results supporting the final manuscript tables.

| Main article | Source files |
| --- | --- |
| Table 2: Origin-centered benchmarks | `origin_summary.csv`, `origin_runs.csv` |
| Table 3: Origin-centered Sphere entry counts | `origin_summary.csv` |
| Table 4: Velocity-amplitude intervention | `velocity_scaling_summary.csv`, `new_experiments/amplitude_ci.csv` |
| Table 5: Long-horizon behavior | `new_experiments/horizon_summary.csv` |
| Table 6: Irreversible error decomposition | `drift_summary.csv` |
| Table 7: Conditional improvement probability brackets | `full_grid26_summary.csv` |
| Table 8: First-exit calibration | `exit_calibration26_summary.csv` |

Some notebook-generated convenience tables retain earlier diagnostic layouts. In particular, the complete velocity-amplitude results extend to dimensions 300 and 1,000, and the final checkpoint probability table uses the full `K=256` convolution audit.

## 5. Figures

Figures 1–3 of the main manuscript are theoretical schematics drawn directly in LaTeX using TikZ. No numerical figure-generation notebook is needed for those figures.

All other figures used in the main article and ESM_1 are generated by the notebooks.

| Figure | Output filename | Notebook |
| --- | --- | --- |
| Main Figure 4 | `long_horizon_scaling.pdf` | 6 |
| Figure S1 | `translation_curves.png` | 1 |
| Figure S2 | `envelope_diagnostics.png` | 1 |
| Figure S3 | `mechanism_diagnostics.png` | 1 |
| Figure S4 | `adaptive_hazard_audit.pdf` | 6 |

Generated figures are stored in the selected output directory. The notebooks may also produce additional diagnostic plots and alternative figure formats.

## 6. Native GNU Octave verification

The main experiments are Python implementations of two HOA update conventions. The separate native verification uses the unmodified released MATLAB source file `HOA_v2.m` in GNU Octave. It checks the radian speed table and runs the original update on centered Sphere.

This verification is independent of the Python experiments. It uses GNU Octave's own random-number stream, not the Python random draws.

### 6.1 Obtain the original HOA_v2.m

The original source is pinned to the following upstream Git commit:

```text
a780b58c574f5855fe588e6151ef6aa50a11426a
```

Download [HOA_v2.m from the pinned upstream commit](https://github.com/DayoSun/The-Hiking-Optimization-Algorithm/blob/a780b58c574f5855fe588e6151ef6aa50a11426a/HOA_v2.m). On GitHub, use the raw-file download option to save the actual MATLAB source, rather than the HTML page.

The upstream source is obtained separately and should not be modified. If the file is not already present, create a `source/` subdirectory inside `native_verification/` and save the downloaded file there under its original name.

The directory should have the following structure:

```text
native_verification/
├── verify_native_hoa.m
├── native_hoa_sphere_runs.csv
├── native_run.log
└── source/
    └── HOA_v2.m
```

The procedure below assumes the verification files are stored in the `native_verification/` folder of the repository. The script and the `source/` directory must share the same parent directory.

Alternatively, download the pinned file from a terminal. From the repository root, on Linux or macOS:

```bash
cd native_verification
mkdir -p source
curl -fL "https://raw.githubusercontent.com/DayoSun/The-Hiking-Optimization-Algorithm/a780b58c574f5855fe588e6151ef6aa50a11426a/HOA_v2.m" -o source/HOA_v2.m
```

On Windows PowerShell, from the repository root:

```powershell
Set-Location native_verification
New-Item -ItemType Directory -Force source | Out-Null
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/DayoSun/The-Hiking-Optimization-Algorithm/a780b58c574f5855fe588e6151ef6aa50a11426a/HOA_v2.m" -OutFile "source/HOA_v2.m"
```

### 6.2 Verify the source identity

From inside `native_verification/`, if Git is installed, check the downloaded source's Git blob hash:

```bash
git hash-object source/HOA_v2.m
```

The expected Git blob hash is:

```text
b43987bbf95b486aeb93dae49cc689c0cdc2720d
```

The expected SHA-256 checksum of the source file is:

```text
c1c21c98324094fc1cc32f70316b80c5921256676f38a2328685acf9c99118b7
```

The SHA-256 checksum can also be calculated using Python:

```bash
python -c "import hashlib; from pathlib import Path; print(hashlib.sha256(Path('source/HOA_v2.m').read_bytes()).hexdigest())"
```

If the checksum differs, retrieve the original raw file at the pinned commit before running the verification.

### 6.3 Run the verification

Install GNU Octave and make the `octave` command available in your terminal. The recorded native experiment used **GNU Octave 10.3.0**.

From inside the `native_verification/` directory, run:

```bash
octave --no-gui --quiet verify_native_hoa.m
```

The script loads the original `source/HOA_v2.m`, checks its radian speed table, and executes three centered 30-dimensional Sphere runs with the domain `[-100,100]^30`, 30 particles, and 500 generations. It verifies that the best objective value is nonincreasing.

The script writes `native_hoa_sphere_runs.csv` in the current directory. **Preserve the supplied CSV before rerunning the script**, since the new execution overwrites that filename. An independent native run can also be performed in a copy of the verification directory.

### 6.4 Recorded native results

The recorded experiment found a computed zero-speed mode at integer angle 11 radians.

| Seed | Dimension | Particles | Generations | Final objective gap |
| ---: | ---: | ---: | ---: | ---: |
| 20261207 | 30 | 30 | 500 | 2.0434941628470405e-26 |
| 20261208 | 30 | 30 | 500 | 5.5458497759291924e-26 |
| 20261209 | 30 | 30 | 500 | 4.8725990888333301e-26 |

The median final objective gap is approximately 4.87e-26. These results are reported in the main article and ESM_1.

Different GNU Octave versions or machine arithmetic may produce slightly different numerical results. This focused native check complements the broader Python-based comparisons and is not a native implementation of every Python experiment.

## 7. Implementation conventions and reproducibility

- **HOA-D** denotes the degree interpretation of HOA with sweep factors 1–3. It appears as `HOA-paper` in some CSV files.
- **HOA-R** denotes the released radian convention with sweep factors 1–2. It appears as `HOA-code` in some CSV files.
- The notebooks specify the seeds, dimensions, population sizes, evaluation budgets, and experimental settings.
- Small floating-point differences can occur across computational environments, particularly for objective gaps near zero and very small probability brackets.
- The probability brackets are numerically evaluated bounds, not directed-rounding or interval-arithmetic certificates.

The pinned upstream HOA source is used for the implementation audit and native verification. The inspected binary derivative is identified in `source_pins.json`; it is not required for running these Python experiments or the native Sphere verification.

## 8. Citation

If you use these materials, please cite the accompanying article:

Jie Zhou, Weiqiang Dong, and Emmanuel Tamakloe. *Structural Stagnation in the Hiking Optimization Algorithm: Geometric Barriers and Rare Improvements.*
