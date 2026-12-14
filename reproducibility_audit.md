# Final reproducibility consistency audit

This audit covers the supplied current six-notebook ESM_2 archive, the updated reproduction script and manifest, the archived run-level outputs, and the recorded independent native HOA verification. It does not constitute a new full optimizer benchmark or an interval certification of the conditional probability bounds.

## Archive integrity and executable protocol checks

Run from the repository root:

```bash
python reproduce.py --list
python reproduce.py --verify-archive
python audit_reproducibility.py
```

All six notebook names resolve, every Python code cell and both supporting modules pass syntax preflight, and **all 82 result files and four native-verification files pass the archived size and SHA-256 checks**. The current manifest contains 65 CSV files, one NPZ checkpoint file and 16 figures.

The executable archive audit reports the following checks:

- 4,320 translation-benchmark runs, 72 configurations of 60 runs.
- origin Sphere mean gaps D=0.219179588, R=1.54805595e-25; 115/120 HOA-R entries and within-region improvements.
- 8,000 entry tests, 6,000 interventions, 18,000 threshold runs, 600 collapse runs, 900 WCA runs and 1,200 mixed-box runs.
- 21 amplitude settings and 630 runs, with 30 runs per setting.
- centered 100,000-generation median G=0.128609007.
- shifted 100,000-generation median G=4.49527652, H=1.0615043, E=3.49963994.
- dimension secant slopes round to 0.0814 and 0.0420.
- 240 checkpoint populations; 59/60 late degree finite pairs, median endpoints -9.386814, -8.482648.
- 64 adaptive runs, 1,280 pre-update states, 16 independent forward runs with zero acceptances; maximum initial exit upper bound 3.23511482e-06.
- first-exit calibration: 48 checkpoint states, 4,000 draws and 200 blocks per state.
- recorded native Octave median 4.87259909e-26; pinned source identities present.

## Reproduction runner tests

The updated runner was used to execute notebooks 2, 4, 5 and 6 in a separate output directory populated with the required archived prerequisites. Each completed successfully. The separate consistency-check execution also ran all cells of notebook 3, selected fresh experimental cells from notebook 1, and notebook 1's derived summaries and source-arithmetic checks. The complete 100,000-generation and high-dimensional experiment suite was not independently rerun during the packaging update.

The archive-comparison command was tested both against an unchanged copy of the output directory and against the new outputs from the four downstream notebooks:

- Unchanged copy: 82 identical files.
- Downstream replay: 65 identical files, seven numerically equivalent files, nine figure-byte differences flagged for visual review, and one numerical file difference.
- The numerical difference was a single HOA-R generation-2,000 checkpoint row (run index 4) in `full_grid26.csv`. The archived log-base-10 bracket is approximately [-5.332105, -4.660976], compared with [-5.334136, -4.662617] on replay. The full-grid summary and first-exit summary pass the numerical comparison at the default tolerance. There is no change to the reported finite-pair counts or rounded summary results.
- The earlier fresh notebook-1 replay also found differences in extremely small one-dimensional HOA-R gaps, including the 2,000-generation median (about 3.58e-96 archived versus 1.07e-96 replayed). The archived results have been preserved unchanged rather than replaced by these reruns.
- The comparison command reports these differences instead of silently accepting them. It returns a nonzero exit code for a numerical difference or a missing output. Different PNG/PDF bytes are reported separately and do not establish a visual difference or equivalence.
- The runner was tested to reject writing into the supplied reference results directory.

## Scope and submission use

The numerical tables and figures in the manuscript and ESM_1 use the archived results, not the verification replays. The result manifest is an archive integrity record, whereas the comparison command is a numerical reproduction check. The checks establish the reported protocol counts and selected statistics, but do not assert exact equivalence across platforms or certify the mathematical probability brackets by directed rounding.

The archive includes the pinned upstream source records, independent native verification source script, recorded native CSV and native console log. The unmodified upstream `HOA_v2.m` is obtained separately according to the root README. For the actual notebook execution instructions and documented execution times, see `README.md` and `NOTEBOOK_RUNTIMES_AND_VERSIONS.md`.
