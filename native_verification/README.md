# Native HOA verification

This focused verification uses GNU Octave 10.3.0 and the unmodified upstream MATLAB source to check the released radian HOA update. It runs three centered Sphere experiments with 30 dimensions, 30 particles and 500 generations.

1. Download the raw [HOA_v2.m at the pinned commit](https://github.com/DayoSun/The-Hiking-Optimization-Algorithm/blob/a780b58c574f5855fe588e6151ef6aa50a11426a/HOA_v2.m). Save it as `source/HOA_v2.m` inside this directory. The source is obtained separately and is not redistributed here.
2. From this directory, run `git hash-object source/HOA_v2.m` to check the source identity. The expected Git blob hash is `b43987bbf95b486aeb93dae49cc689c0cdc2720d`. The expected SHA-256 checksum is `c1c21c98324094fc1cc32f70316b80c5921256676f38a2328685acf9c99118b7`.
3. Preserve the supplied CSV, since the script writes the same filename. Run the following from this directory (not from the repository root):

   ```bash
   octave --no-gui --quiet verify_native_hoa.m
   ```

The script checks the computed radian speed table, verifies nonincreasing best fitness, and writes `native_hoa_sphere_runs.csv`. The supplied CSV and `native_run.log` are the recorded native evidence. The three seed values are 20261207, 20261208 and 20261209. Their median final gap is approximately 4.87e-26. GNU Octave uses its own random-number stream; this is an independent native check rather than a replay of Python draws.

See Section 6 of the root README for download commands for Linux/macOS and Windows PowerShell.
