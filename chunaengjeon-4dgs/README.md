# Chunaengjeon: recovering a 32-camera calibration and reconstructing a dance frame by frame

[Open the viewer](https://chunaengjeon-4d.vercel.app/) | [Pipeline code](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/tree/79c706a91df0796e0bd55019b7a401de031aab05/02_chunaengjeon-4d/pipeline) | [Reproducibility](reproducibility.md)

## Research problem

A volumetric capture of *Chunaengjeon*, a solo Korean court dance, was delivered as one textured mesh per frame, together with the video of the 32 capture cameras. The export contained no camera parameters. Without them, the images cannot be used to optimise an image-based representation such as 3D Gaussian Splatting (3DGS), and the delivered meshes cannot be checked against the images that produced them. The problem was therefore geometric:

- recover the intrinsics and poses of all 32 cameras from the delivered data;
- test whether they agree with the images;
- only then reconstruct the performance.

## Data and contribution

The capture was carried out by a capture partner within a collaborative project:

- 32 cameras at 2448 × 2048 pixels and 30 frames per second;
- per-frame textured meshes with 2880 × 2880 textures;
- nine sequences in court costume, practice clothes and a marker suit, plus calibration poses;
- about 844 GB of raw data.

I did not take part in the capture. I developed the camera recovery and its checks, the per-frame 3DGS training, the compact web sequence format and its players. I also annotated the start and end frames of the 35 movement occurrences in the two slow sequences.

## Technical methodology

**Camera recovery** ([`calibrate.py`](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/blob/79c706a91df0796e0bd55019b7a401de031aab05/02_chunaengjeon-4d/pipeline/calibrate.py)) turns the mesh into its own calibration target.

1. **Coarse pose.** I rendered the textured mesh of the first frame from a ring of virtual views, matched each real camera image against these renders with SIFT, and filtered the matches with a RANSAC fundamental matrix. I then lifted the matched render pixels to 3D with the rendered depth. This gives 2D–3D correspondences without any marker or calibration object. A RANSAC PnP solution over a sweep of focal lengths gives a coarse pose.
2. **Refinement.** For eight frames spread over the sequence, the mesh is rendered again from the current estimate and matched again. All correspondences of one camera are pooled, because the cameras are static. A camera calibration then solves focal length, principal point and the first radial distortion coefficient. Three such iterations were run for each of the 32 cameras.

**Checks** ([`verify_calib.py`](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/blob/79c706a91df0796e0bd55019b7a401de031aab05/02_chunaengjeon-4d/pipeline/verify_calib.py), `check_calib.py`):

- The mesh is rendered with the recovered cameras, and its silhouette is compared with the chroma-key mask of each image.
- The time offset between mesh frames and video frames is tested.

**Reconstruction** ([`train_frames.py`](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/blob/79c706a91df0796e0bd55019b7a401de031aab05/02_chunaengjeon-4d/pipeline/train_frames.py)):

- For every frame, 200,000 flat Gaussians are initialised on the mesh surface.
- They are optimised (400 iterations by default) against the 32 undistorted, chroma-keyed images, with an L1, SSIM and alpha loss, using gsplat 1.5.3.
- The output is a standard 3DGS PLY per frame.
- [`pack_sequence.py`](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/blob/79c706a91df0796e0bd55019b7a401de031aab05/02_chunaengjeon-4d/pipeline/pack_sequence.py) quantises each frame to about 3.4 MB for streaming in the browser.

![Recovered camera centres around the performer, and the reprojection residual of each camera after refinement.](media/camera_recovery.png)

## Evaluation and findings

| Check | Result | What it shows |
|---|---|---|
| Reprojection residual after refinement | 1.40–1.61 px per camera (mean 1.49), on 21,872 inlier correspondences | How well the camera model fits its own correspondences; not a held-out error |
| Silhouette agreement, all 32 cameras at frame 1500 of a fast sequence | mean IoU 0.960 | Consistency of cameras, mesh and images, measured on pixels not used for the fit; it depends on the partner's mesh and is not an independent test of geometric accuracy |
| Photometric fit of 3DGS, training views | about 32 dB PSNR, against about 26.7 dB for the textured mesh from the same views | Fit to the 32 images used for optimisation; not novel-view quality and not geometric accuracy |
| Throughput | 58,843 frames over nine sequences, archived as PLY and web packages | The pipeline ran on the complete capture |

The same calibration is shared by all nine sequences, and `check_calib.py` tests by silhouette whether a camera set fits a given sequence. The public viewer carries a 150-frame excerpt, because a full slow sequence is 49–51 GB.

![Silhouette check: the mesh rendered with the recovered cameras over each of the 32 images at frame 1500, with the IoU of each camera.](media/silhouette-check.png)

## Limitations and reproducibility

- **No held-out views.** No camera was held out. Training on a subset of cameras and rendering the excluded ones, at frames fixed in advance, is the evaluation still needed before any statement about novel-view quality.
- **No independent reference.** The meshes and the recovered cameras come from the same capture, so no measurement here establishes absolute geometric accuracy.
- **Independent frames.** Each frame is optimised on its own. This is a sequence of static reconstructions, not a deformation model or a dynamic Gaussian representation, and nothing constrains temporal consistency between frames.
- **Data access.** The raw capture is not public. The calibration files and code are published, and the excerpt is for viewing only.

Commits, environment and commands are listed in [reproducibility.md](reproducibility.md).
