# Chunaengjeon: recovering a 32-camera calibration and reconstructing a dance frame by frame

The missing calibration of a 32-camera volumetric capture recovered from the delivered meshes, checked against the images, and used to reconstruct a court dance with per-frame 3D Gaussian Splatting.

[Viewer](https://chunaengjeon-4d.vercel.app/) | [Pipeline code](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/tree/79c706a91df0796e0bd55019b7a401de031aab05/02_chunaengjeon-4d/pipeline) | [Reproducibility](reproducibility.md)

| At a glance | |
|---|---|
| **Heritage** | *Chunaengjeon*, a solo Korean court dance |
| **Data** | Volumetric capture with 32 cameras at 30 fps; per-frame textured meshes; no camera parameters |
| **Method** | Camera recovery by matching real images to renders of the mesh, depth lifting and PnP; per-frame 3D Gaussian Splatting with gsplat 1.5.3 |
| **Key result** | Reprojection residual 1.40–1.61 px; silhouette IoU 0.960 on pixels not used for the fit; 58,843 frames reconstructed |
| **Status** | Complete capture processed; no held-out views evaluated yet |

![The viewer: a per-frame Gaussian Splatting reconstruction of the dancer, front camera, with the capture and calibration summary (left), the selected movement (right) and the frame timeline.](media/4dgs-viewer.jpg)

## 1. Research problem

A volumetric capture of the dance was delivered as one textured mesh per frame, together with the video of the 32 capture cameras, but the export contained no camera parameters. Without them, the images cannot be used to optimise an image-based representation such as 3D Gaussian Splatting (3DGS), and the meshes cannot be checked against the images that produced them. The problem was therefore geometric: recover the intrinsics and poses of all 32 cameras from the delivered data, test whether they agree with the images, and only then reconstruct the performance.

## 2. Data and contribution

| Component | Source | Used here as |
|---|---|---|
| Video of 32 cameras, 2448 × 2048 px, 30 fps | Capture partner | Training and test images; chroma-key masks |
| Per-frame textured meshes, 2880 × 2880 textures | Capture partner | Calibration target and initialisation of the Gaussians |
| Nine sequences (court costume, practice clothes, marker suit) and calibration poses, about 844 GB | Capture partner | Reconstruction of all frames |

**Contribution.** Camera recovery and its checks; per-frame 3DGS training; a compact web sequence format and its players; annotation of the start and end frames of the 35 movement occurrences in the two slow sequences.

**Not part of this work.** The capture itself.

## 3. Technical methodology

**Coarse pose** ([`calibrate.py`](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/blob/79c706a91df0796e0bd55019b7a401de031aab05/02_chunaengjeon-4d/pipeline/calibrate.py)). The textured mesh of the first frame is rendered from a ring of virtual views. Each camera image is matched against these renders with SIFT, the matches are filtered with a RANSAC fundamental matrix, and the matched render pixels are lifted to 3D with the rendered depth. This turns the mesh into its own calibration target, with no marker or calibration object. A RANSAC PnP solution over a sweep of focal lengths gives a coarse pose.

**Refinement.** For eight frames spread over the sequence, the mesh is rendered again from the current estimate and matched again. All correspondences of one camera are pooled, because the cameras are static, and a calibration solves focal length, principal point and the first radial distortion coefficient. Three iterations were run for each camera.

**Checks** ([`verify_calib.py`](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/blob/79c706a91df0796e0bd55019b7a401de031aab05/02_chunaengjeon-4d/pipeline/verify_calib.py)). The mesh is rendered with the recovered cameras and its silhouette compared with the chroma-key mask of each image; the time offset between mesh and video frames is tested.

**Reconstruction** ([`train_frames.py`](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/blob/79c706a91df0796e0bd55019b7a401de031aab05/02_chunaengjeon-4d/pipeline/train_frames.py)). For every frame, 200,000 flat Gaussians are initialised on the mesh surface and optimised for 400 iterations against the 32 undistorted, chroma-keyed images, with an L1, SSIM and alpha loss. Each frame is written as a standard 3DGS PLY and quantised to about 3.4 MB for streaming.

![Recovered camera centres around the performer, and the reprojection residual of each camera after refinement.](media/camera_recovery.png)

## 4. Evaluation and findings

| Evaluation | Result | What it shows |
|---|---|---|
| Reprojection residual after refinement | 1.40–1.61 px per camera (mean 1.49), 21,872 inlier correspondences | Fit of the camera model to its own correspondences; not a held-out error |
| Silhouette agreement, 32 cameras at frame 1500 of a fast sequence | Mean IoU 0.960 | Consistency of cameras, mesh and images on pixels not used for the fit; not an independent test of geometric accuracy |
| Photometric fit of 3DGS on the training views | About 32 dB PSNR, against about 26.7 dB for the textured mesh | Fit to the images used for optimisation; neither novel-view quality nor geometric accuracy |
| Throughput | 58,843 frames over nine sequences | The pipeline ran on the complete capture |

![Five reconstructed frames of the fast sequence in court costume (source frames 2292 to 2532), rendered from the viewer's front camera.](media/4dgs-frames.jpg)

## 5. Limitations and reproducibility

- **No held-out views.** Training on a subset of cameras and rendering the excluded ones, at frames fixed in advance, is the evaluation still needed before any statement about novel-view quality.
- **No independent reference.** The meshes and the recovered cameras come from the same capture, so nothing here establishes absolute geometric accuracy.
- **Independent frames.** Each frame is optimised on its own; nothing constrains temporal consistency between frames.
- **Data access.** The raw capture is not public. The calibration files and code are published, and the 150-frame excerpt in the viewer is for viewing only, because a full slow sequence is 49–51 GB.

Commits, environment and commands are in [reproducibility.md](reproducibility.md).
