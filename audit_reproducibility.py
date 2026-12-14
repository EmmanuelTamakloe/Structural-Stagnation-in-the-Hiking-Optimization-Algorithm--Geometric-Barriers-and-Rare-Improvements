"""Check protocol grids and selected manuscript statistics in the final archived results."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

from reproduce import ROOT, ORDER, load_manifest, verify_archive, preflight

RESULTS = ROOT / "results"


def require(condition, message):
    if not bool(condition):
        raise AssertionError(message)


def csv(name):
    return pd.read_csv(RESULTS / name)


def groups(df, keys, n_groups, n_per):
    counts = df.groupby(keys, dropna=False).size()
    require(len(counts) == n_groups and (counts == n_per).all(),
            f"Unexpected group counts for {keys}: {counts.to_dict()}")


def values(df, key, expected):
    require(set(df[key].unique()) == set(expected), f"Unexpected values in {key}")


def close(actual, expected, rtol=1e-8, atol=0):
    np.testing.assert_allclose(actual, expected, rtol=rtol, atol=atol)


def main():
    manifest = load_manifest()
    require(verify_archive(manifest), "Archive integrity check failed")
    preflight()
    x = csv("benchmark_runs.csv")
    groups(x, ["method", "function", "dimension", "shift"], 72, 60)
    values(x, "dimension", [10, 30])
    values(x, "shift", [-2, 0, 2])
    print("PASS: 4,320 translation-benchmark runs, 72 configurations of 60 runs.")

    x = csv("origin_runs.csv")
    q = x.query("d==30 and t==500")
    groups(q, ["function", "method"], 8, 30)
    values(q, "function", ["F1", "F4", "F9", "F10"])
    for f in ["F1", "F4", "F9", "F10"]:
        means = q[q.function == f].groupby("method").final_gap.mean()
        require(means["HOA-code"] < means["HOA-paper"], f"Origin comparison {f}")
    r = q.query("method=='HOA-code'")
    require((r.first_entry >= 0).sum() == 115, "Reference sublevel entry count")
    require((r.inside_accepted > 0).sum() == 115, "Within-region improvements")
    sphere = q.query("function=='F1'").groupby("method").final_gap.mean()
    print(f"PASS: origin Sphere mean gaps D={sphere['HOA-paper']:.9g}, R={sphere['HOA-code']:.9g}; 115/120 HOA-R entries and within-region improvements.")

    x = csv("absorption_entry_runs.csv")
    groups(x, ["method", "d"], 8, 1000)
    entered = x.query("method=='HOA-paper' and entered==1")
    require(len(entered) == 1139 and (entered.within_accepts == 0).all(), "Degree entrant test")
    x = csv("floor_ablation_runs.csv")
    groups(x, ["method", "d"], 12, 500)
    for name in ("threshold_runs.csv", "uniform_threshold_runs.csv"):
        groups(csv(name), ["method", "u"], 30, 300)
    groups(csv("collapse_trap_runs.csv"), ["method", "d"], 6, 100)
    groups(csv("wca_operator_runs.csv"), ["C", "d"], 9, 100)
    x = csv("mixed_box.csv")
    require(len(x) == 6 and (x.runs == 200).all(), "Mixed-box protocol")
    print("PASS: 8,000 entry tests, 6,000 interventions, 18,000 threshold runs, 600 collapse runs, 900 WCA runs and 1,200 mixed-box runs.")

    x = csv("velocity_scaling_runs.csv")
    groups(x, ["d", "C"], 15, 30)
    for d in (300, 1000):
        for C in (3, 6, 12):
            a = csv(f"new_experiments/centered_d{d}_C{C}.csv")
            require(len(a[a.t == 2000]) == 30, "High-dimensional velocity protocol")
            values(a, "d", [d])
            values(a, "C", [C])
    a = csv("new_experiments/amplitude_ci.csv")
    require(len(a) == 21 and (a.n == 30).all(), "Amplitude summary")
    values(a, "d", [1, 5, 10, 30, 100, 300, 1000])
    print("PASS: 21 amplitude settings and 630 runs, with 30 runs per setting.")

    for domain, n, N in [("centered", 30, 30), ("shifted", 60, 40)]:
        x = csv(f"new_experiments/{domain}_d30_C6.csv")
        groups(x, ["t"], 7, n)
        values(x, "t", [0, 200, 500, 2000, 10000, 30000, 100000])
        values(x, "d", [30])
        values(x, "N", [N])
        final = x[x.t == 100000]
        if domain == "shifted":
            require((final.inc_resolved_after_2000 > 0).sum() == 8, "Shifted long-horizon improvements")
            print(f"PASS: shifted 100,000-generation median G={final.gap.median():.9g}, H={final.envelope_H.median():.9g}, E={(final.gap-final.envelope_H).median():.9g}.")
        else:
            print(f"PASS: centered 100,000-generation median G={final.gap.median():.9g}.")
    x = csv("new_experiments/trend_diagnostics.csv").query("axis=='dimension'")
    close(np.round(x.secant_loglog.to_numpy(), 4), [0.0814, 0.0420])
    print("PASS: dimension secant slopes round to 0.0814 and 0.0420.")

    x = csv("conditional_sampling_runs.csv")
    groups(x, ["method", "t"], 4, 60)
    values(x, "draws", [100000])
    require(x.query("method=='HOA-paper' and t==2000").incumbent_gain_gt_1e12.sum() == 4, "Late gain count")
    with np.load(RESULTS / "checkpoint_states.npz", allow_pickle=False) as z:
        require(len(z.files) == 12, "Checkpoint array count")
        for model in ["HOA-paper", "HOA-code"]:
            for t in [200, 2000]:
                require(z[f"{model}{t}x"].shape == (60, 40, 30), "Population shape")
                require(z[f"{model}{t}b"].shape == (60, 1, 30), "Leader shape")
                require(z[f"{model}{t}f"].shape == (60, 40), "Fitness shape")
                close(np.sum((z[f"{model}{t}x"]+1.9)**2, axis=-1), z[f"{model}{t}f"], rtol=1e-10, atol=1e-14)
    x = csv("rare_boundary_convolution.csv")
    groups(x, ["model", "t", "K"], 8, 12)
    values(x, "K", [64, 256])
    values(x, "run", range(0, 60, 5))
    x = csv("full_grid26.csv")
    groups(x, ["model", "t"], 4, 60)
    values(x, "K", [256])
    late = x.query("model=='HOA-paper' and t==2000")
    finite = np.isfinite(late.log10_lower) & np.isfinite(late.log10_upper)
    require(finite.sum() == 59, "Expected 59 finite late degree brackets")
    print(f"PASS: 240 checkpoint populations; 59/60 late degree finite pairs, median endpoints {late.loc[finite,'log10_lower'].median():.6f}, {late.loc[finite,'log10_upper'].median():.6f}.")

    x = csv("dynamic_trajectory_runs.csv")
    groups(x, ["method", "domain", "d"], 16, 4)
    groups(csv("dynamic_trajectory_generations.csv"), ["method", "domain", "d", "run"], 64, 20)
    x = csv("dynamic_extended_validation.csv")
    require(len(x) == 16 and (x[["changes", "accepts", "hits"]] == 0).all().all(), "Forward validation")
    print(f"PASS: 64 adaptive runs, 1,280 pre-update states, 16 independent forward runs with zero acceptances; maximum initial exit upper bound {x.exit_U.max():.9g}.")
    x = csv("exit_calibration26.csv")
    groups(x, ["domain", "d"], 4, 12)
    values(x, "one_n", [4000])
    values(x, "exit_n", [200])
    require((x.exit_hits/x.exit_n <= x.exit_upper).all(), "First-exit comparison")
    print("PASS: first-exit calibration: 48 checkpoint states, 4,000 draws and 200 blocks per state.")
    groups(csv("new_experiments/source_semantics_runs.csv"), ["function", "style"], 8, 30)

    pins = json.loads((ROOT / "source_pins.json").read_text(encoding="utf-8"))
    require(len(pins) == 2, "Pinned source file inventory")
    hoa = next(p for p in pins if p["display_title"] == "HOA_v2.m")
    require(hoa["sha"] == "b43987bbf95b486aeb93dae49cc689c0cdc2720d", "Upstream blob pin")
    require("a780b58c574f5855fe588e6151ef6aa50a11426a/" in hoa["display_url"], "Upstream commit pin")
    x = pd.read_csv(ROOT / "native_verification/native_hoa_sphere_runs.csv")
    require(len(x) == 3 and set(x.seed) == {20261207, 20261208, 20261209}, "Native seed grid")
    values(x, "d", [30])
    values(x, "N", [30])
    values(x, "generations", [500])
    close(x.final_gap.to_numpy(), [2.0434941628470405e-26, 5.5458497759291924e-26, 4.8725990888333301e-26])
    print(f"PASS: recorded native Octave median {x.final_gap.median():.9g}; pinned source identities present.")
    print("All selected archive protocol checks passed. This audit does not independently rerun the entire optimizer suite or certify probability bounds.")


if __name__ == "__main__":
    main()
