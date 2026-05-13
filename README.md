# Bridge Deflection Measurement with AprilTag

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
