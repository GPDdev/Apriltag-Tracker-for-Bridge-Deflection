# Bridge Deflection Measurement with AprilTag

<div align="center"><img alt="Python 3.9+" src="https://img.shields.io/badge/Python-3.9%2B-3776ab"> <img alt="OpenCV" src="https://img.shields.io/badge/Tracking-OpenCV-527342"> <img alt="Apache 2.0" src="https://img.shields.io/badge/License-Apache_2.0-blue"></div>

[Requirements](#requirements) / [Run an experiment](#run-an-experiment) / [Read the results](#read-the-results) / [License](#license)

A Python tool for measuring bridge midspan deflection from smartphone videos using AprilTag tracking.

This project was built for a bridge model sensing task. It detects an AprilTag in video frames, tracks its center position, and converts pixel displacement into real-world displacement in millimeters. The tool is designed for bridge deflection experiments using a fixed smartphone camera.

## Features

- Detects a target AprilTag from video
- Tracks the tag center across frames
- Computes vertical displacement relative to a zero frame
- Converts pixel displacement to millimeters using a fixed scale
- Exports results to CSV
- Generates displacement plots
- Handles missed detections without crashing
- Supports smoothing and interpolation for cleaner displacement curves

## Use Case

This tool is intended for experiments where:

- a bridge model is loaded statically or dynamically
- an AprilTag is attached near the bridge midspan
- a smartphone records the bridge from a fixed side view
- the program extracts displacement from the recorded video

Typical applications include:

- static load-deflection calibration
- dynamic deflection measurement
- weight-deflection analysis
- bridge sensing demonstrations

## Requirements

- Python 3.9+
- OpenCV
- NumPy
- Pandas
- Matplotlib
- pupil-apriltags

Install dependencies with:

```bash
pip install opencv-python numpy pandas matplotlib pupil-apriltags
```

## Run an experiment

Record the bridge from a fixed side view. Include a few unloaded frames in which the marker is still and all four corners are visible. Supply your own video and edit the constants at the top of [track_apriltag_video.py](track_apriltag_video.py).

| Setting | What to check |
| --- | --- |
| `VIDEO_PATH` | Path to the recording. Relative paths resolve from the working directory. |
| `TAG_FAMILY`, `TARGET_TAG_ID` | Family and numeric ID of the tag attached to the bridge. |
| `TAG_SIZE_MM` | Physical side length of the detected square, in millimeters. |
| `ZERO_FRAME_INDEX` | Zero-based index of a clear, unloaded frame. |
| `SMOOTH_WINDOW` | Number of frames in the centered moving average. |

```bash
python track_apriltag_video.py
```

The script divides the tag side length by the mean of its four edge lengths in pixels at the reference frame. It uses this scale for the rest of the recording. Positive displacement means the tag moved **down** in the image.

## Read the results

- `apriltag_displacement_center_only.csv` records detection status, timestamps, center and corner coordinates, raw displacement and processed series.
- `apriltag_displacement_center_only.png` compares the raw, smoothed and interpolated-then-smoothed traces.

If all millimeter values are missing, check the selected reference frame first. The script calibrates on that exact frame. A successful detection later in the video cannot set the missing scale. Check `found` and the raw `disp_center_y_mm` column before treating a point on an interpolated curve as a measurement.

## Contributing

For a tracking issue, include the tag family, frame index, and a short shareable clip that reproduces the problem.

## License

[Apache License 2.0](LICENSE).
