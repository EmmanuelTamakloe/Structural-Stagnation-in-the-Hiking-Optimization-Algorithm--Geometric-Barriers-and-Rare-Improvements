"""Run the six numbered HOA notebooks and verify or compare published outputs."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time
from collections import Counter

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "results"
DEFAULT_OUTPUT = ROOT / "regenerated_results"
MANIFEST_PATH = ROOT / "result_manifest.json"
ORDER = (
    "HOA_Main_Experiments_1.ipynb",
    "HOA_Rare_Improvement_2.ipynb",
    "HOA_Adaptive_Trajectories_3.ipynb",
    "HOA_Extended_Validation_4.ipynb",
    "HOA_Clipping_Validation_5.ipynb",
    "HOA_Figure_Generation_6.ipynb",
)


def notebook(number: int) -> Path:
    return ROOT / ORDER[number - 1]


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_manifest() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 2 or manifest.get("reference_directory") != "results":
        raise ValueError("Use the updated result_manifest.json (schema version 2).")
    if manifest.get("notebook_order") != list(ORDER):
        raise ValueError("The manifest notebook order does not match this runner.")
    files = manifest.get("files")
    if not isinstance(files, dict) or not files:
        raise ValueError("The manifest has no result files.")
    for name, record in files.items():
        path = Path(name)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Invalid manifest path: {name}")
        if record.get("comparison") not in {"numeric", "figure"}:
            raise ValueError(f"Invalid comparison policy for {name}")
    return manifest


def preflight() -> None:
    for number, name in enumerate(ORDER, 1):
        path = ROOT / name
        if not path.is_file():
            raise FileNotFoundError(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        for cell_number, cell in enumerate(data["cells"], 1):
            if cell["cell_type"] == "code":
                compile("".join(cell["source"]), f"{name}:cell{cell_number}", "exec")
        print(f"{number}. {name}")
    for name in ("dynamic_experiments.py", "extended_experiments.py"):
        path = ROOT / name
        compile(path.read_text(encoding="utf-8"), str(path), "exec")
    print("Notebook and supporting-module preflight passed.", flush=True)


def run_notebook(path: Path) -> None:
    """Execute notebook cells in a fresh interpreter, preserving their namespace."""
    import matplotlib
    matplotlib.use("Agg")
    from IPython.display import display
    data = json.loads(path.read_text(encoding="utf-8"))
    namespace = {"__name__": "__main__", "display": display}
    for i, cell in enumerate(data["cells"], 1):
        if cell["cell_type"] == "code":
            print(f"{path.name}: cell {i}", flush=True)
            exec(compile("".join(cell["source"]), f"{path.name}:cell{i}", "exec"), namespace)
    print(f"Completed {path.name}", flush=True)


def verify_archive(manifest: dict) -> bool:
    """Check byte integrity of published results and separately archived native evidence."""
    entries = [(ARCHIVE / name, record) for name, record in manifest["files"].items()]
    for name, record in manifest.get("native_verification", {}).items():
        path = Path(name)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Invalid native-verification path: {name}")
        entries.append((ROOT / path, record))
    counts = Counter()
    for path, record in entries:
        if not path.is_file():
            status = "missing"
        elif path.stat().st_size != record["bytes"] or sha256(path) != record["sha256"]:
            status = "checksum mismatch"
        else:
            status = "verified"
        counts[status] += 1
        if status != "verified":
            print(f"{status}: {path.relative_to(ROOT)}")
    print(f"Archive verification: {dict(counts)}")
    return not (counts["missing"] or counts["checksum mismatch"])


def compare_numeric(fresh: Path, archived: Path, *, rtol: float, atol: float) -> None:
    import numpy as np
    import pandas as pd
    if fresh.suffix == ".csv":
        f = pd.read_csv(fresh)
        a = pd.read_csv(archived)
        pd.testing.assert_index_equal(f.columns, a.columns)
        if f.shape != a.shape:
            raise AssertionError(f"shape mismatch: {f.shape} vs {a.shape}")
        for col in f.columns:
            x, y = f[col], a[col]
            if (pd.api.types.is_integer_dtype(x) and pd.api.types.is_integer_dtype(y)) or (
                pd.api.types.is_bool_dtype(x) and pd.api.types.is_bool_dtype(y)
            ):
                pd.testing.assert_series_equal(x, y, check_dtype=False, check_exact=True)
            elif pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
                np.testing.assert_allclose(x.to_numpy(), y.to_numpy(), rtol=rtol,
                                           atol=atol, equal_nan=True, err_msg=f"Column: {col}")
            else:
                pd.testing.assert_series_equal(x, y, check_dtype=False, check_exact=True)
    elif fresh.suffix == ".npz":
        with np.load(fresh, allow_pickle=False) as x, np.load(archived, allow_pickle=False) as y:
            if set(x.files) != set(y.files):
                raise AssertionError("NPZ array keys differ")
            for key in x.files:
                if np.issubdtype(x[key].dtype, np.inexact) and np.issubdtype(y[key].dtype, np.inexact):
                    np.testing.assert_allclose(x[key], y[key], rtol=rtol, atol=atol,
                                               equal_nan=True, err_msg=f"Array: {key}")
                else:
                    np.testing.assert_array_equal(x[key], y[key], err_msg=f"Array: {key}")
    else:
        raise ValueError(f"Unsupported numerical format: {fresh.suffix}")


def compare_results(target: Path, manifest: dict, *, rtol: float, atol: float) -> bool:
    """Report numerical agreement separately from figure-byte agreement."""
    if not verify_archive(manifest):
        print("Reference archive is incomplete or altered; comparison stopped.")
        return False
    counts = Counter()
    for name, record in manifest["files"].items():
        fresh, archived = target / name, ARCHIVE / name
        if not fresh.is_file() or fresh.stat().st_size == 0:
            status = "missing or empty"
        elif sha256(fresh) == record["sha256"]:
            status = "identical"
        elif record["comparison"] == "figure":
            # Figure rendering and PDF metadata can vary across environments.
            # A differing file is not asserted to be visually equivalent.
            status = "figure differs (review)"
        else:
            try:
                compare_numeric(fresh, archived, rtol=rtol, atol=atol)
                status = "numerically equivalent"
            except (AssertionError, ValueError, OSError, KeyError, TypeError) as exc:
                status = "numerical difference"
                print(f"  Detail: {str(exc).splitlines()[:5]}")
        counts[status] += 1
        print(f"{status:25s} {name}")
    print(f"Comparison summary (rtol={rtol:g}, atol={atol:g}): {dict(counts)}")
    print("Figure differences require separate visual review; numerical differences are not silently waived.")
    return not (counts["numerical difference"] or counts["missing or empty"])


def safe_output(value: str | None) -> Path:
    target = (Path(value).expanduser() if value is not None else DEFAULT_OUTPUT)
    if not target.is_absolute():
        target = ROOT / target
    target = target.resolve()
    protected = (ARCHIVE.resolve(), (ROOT / "native_verification").resolve())
    for path in protected:
        if target == path or target in path.parents or path in target.parents:
            raise ValueError("Choose a separate output directory; do not overwrite the published archive or native verification.")
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--notebook", type=int, choices=range(1, 7),
                       help="Run one numbered notebook with any prerequisites already in the output folder.")
    modes.add_argument("--verify-archive", action="store_true", help="Verify published result and native-file checksums.")
    modes.add_argument("--compare", action="store_true", help="Compare generated outputs with the verified results/ archive.")
    modes.add_argument("--list", action="store_true", help="List the six notebooks and perform a syntax preflight.")
    modes.add_argument("--_child", type=int, choices=range(1, 7), help=argparse.SUPPRESS)
    parser.add_argument("--output", help="Separate output directory (default: regenerated_results/). Relative paths are rooted in this repository.")
    parser.add_argument("--rtol", type=float, default=1e-8, help="Relative numerical comparison tolerance.")
    parser.add_argument("--atol", type=float, default=0.0, help="Absolute numerical comparison tolerance.")
    args = parser.parse_args()
    os.chdir(ROOT)
    try:
        if args._child is not None:
            # The parent always supplies HOA_RESULTS_DIR when invoking a child.
            if "HOA_RESULTS_DIR" not in os.environ:
                raise ValueError("Execute the runner without its private child option.")
            run_notebook(notebook(args._child))
            return 0
        if args.list:
            preflight()
            return 0
        manifest = load_manifest()
        if args.verify_archive:
            return 0 if verify_archive(manifest) else 1
        target = safe_output(args.output)
        if any(not math.isfinite(t) or t < 0 for t in (args.rtol, args.atol)):
            raise ValueError("Comparison tolerances must be finite and nonnegative.")
        if args.compare:
            return 0 if compare_results(target, manifest, rtol=args.rtol, atol=args.atol) else 1
        preflight()
        if args.notebook is None and target.exists() and any(target.iterdir()):
            raise ValueError(f"{target} is not empty. Choose a new output folder for a complete clean run.")
        target.mkdir(parents=True, exist_ok=True)
        env = os.environ.copy()
        env.update(HOA_RESULTS_DIR=str(target), MPLBACKEND="Agg", PYTHONUNBUFFERED="1")
        start = time.monotonic()
        for number in ([args.notebook] if args.notebook is not None else range(1, 7)):
            print(f"=== Notebook {number}: {ORDER[number - 1]} ===", flush=True)
            subprocess.run([sys.executable, str(Path(__file__).resolve()), "--_child", str(number)],
                           cwd=ROOT, env=env, check=True)
        if args.notebook is None:
            missing = [name for name in manifest["files"]
                       if not (target / name).is_file() or (target / name).stat().st_size == 0]
            if missing:
                raise RuntimeError(f"Missing or empty expected outputs: {missing}")
            print(f"All {len(manifest['files'])} expected result files generated in {target}.")
        print(f"Elapsed seconds: {time.monotonic() - start:.1f}")
        return 0
    except (OSError, ValueError, RuntimeError, KeyError, SyntaxError, subprocess.CalledProcessError) as exc:
        print(f"Reproduction error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
