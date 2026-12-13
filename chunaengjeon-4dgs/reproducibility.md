# Reproducibility: Chunaengjeon

## 1. Source and version

[Digital-Heritage-Portfolio](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio), folder `02_chunaengjeon-4d/`, commit `79c706a91df0796e0bd55019b7a401de031aab05`.

| Path | Content |
|---|---|
| `pipeline/calibrate.py` | Camera recovery: renders, SIFT matching, depth lift, PnP over a focal sweep, refinement with distortion |
| `pipeline/verify_calib.py`, `pipeline/check_calib.py` | Silhouette IoU per camera, overlay sheet, mesh and video time offset |
| `pipeline/train_frames.py` | Per-frame 3DGS optimisation; reports the mean masked PSNR over the training views |
| `pipeline/pack_sequence.py`, `pipeline/player.py`, `pipeline/viewer_local_folder.html` | Web sequence format (`.gsq`) and players |
| `pipeline/calib/cameras.json` | K, distortion, world-to-camera matrix, residual and inlier count for each of the 32 cameras (OpenCV convention) |
| `pipeline/calib/calib_log.txt` | Log of the coarse stage and the three refinement iterations of every camera |

## 2. What can be checked from public files

The calibration results can be checked from the published files alone:

- the per-camera residuals and inlier counts in `cameras.json`;
- the iteration log in `calib_log.txt`;
- the figure [media/camera_recovery.png](media/camera_recovery.png), drawn from `cameras.json` by [make_case_figures.py](../.github/scripts/make_case_figures.py).

The 32 final residuals range from 1.40 to 1.61 px, with 21,872 inlier correspondences in total.

The silhouette IoU (0.960) and the PSNR values come from runs on the raw capture. They are reported as recorded in the earlier portfolio and cannot be re-run from public data.

The earlier portfolio's test suite checks the `.gsq` format and the dance database; it does not test the calibration.

## 3. Running the code

The pipeline ran on Windows with an NVIDIA GPU, Python 3.10, CUDA 12.4, PyTorch 2.4.1 and gsplat 1.5.3, as pinned in `pipeline/requirements.txt`. Running it requires the raw capture, which is not public (see below).

```bash
python calibrate.py                     # writes calib/cameras.json
python verify_calib.py 1500             # silhouette IoU per camera at one frame
SEQ=H_fast python train_frames.py --start 1 --end 3594 --out <dir> --iters 400 --points 200000
python pack_sequence.py <ply_dir> <out_dir>
```

**Seeds.** The initial surface sample of each frame is seeded with the frame number. The order in which views are visited during optimisation is not seeded, so a re-run is not guaranteed to reproduce the PLYs bit for bit.

## 4. Data and rights

- **Recording.** The performance was recorded within a collaborative project; the capture partner provided the equipment and environment.
- **Raw capture.** The raw data (about 844 GB) and the full sequences (49–51 GB each for the slow sequences) are not published.
- **Web excerpt and stills.** These are for viewing; any other reuse requires permission.
- **Calibration and code.** The camera parameters and code are released under the licences of the source repository.
