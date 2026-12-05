# Vehicle Detection and Traffic Counting from Video

Counts vehicles in recorded traffic video using Python and OpenCV, and exports
the counts (by vehicle type and time interval) to CSV and Excel.

## How it works
1. Read the video frame by frame (OpenCV).
2. Separate moving vehicles from the background with MOG2 background subtraction.
3. Clean the mask (threshold out shadows, morphological opening, dilation).
4. Find vehicle contours and take their bounding boxes and centroids.
5. Track centroids across frames with a simple nearest-centroid tracker.
6. Count a vehicle once when its centroid crosses the counting line.
7. Label each vehicle as bike / car / truck by bounding-box area (a rough size heuristic).
8. Export an events table and a per-interval summary to `results_events.csv` and `results_summary.xlsx`.

## Setup
```bash
pip install -r requirements.txt
```

## Usage
```bash
# optional: generate a synthetic test video (prints the true crossing count)
python make_sample_video.py sample_traffic.mp4

# count vehicles; --manual-count prints accuracy against your own count
python vehicle_counter.py sample_traffic.mp4 --interval 10 --manual-count 30

# with a real video, show the live window and move the line (0-1 of frame height)
python vehicle_counter.py road.mp4 --line 0.6 --show
```

Options: `--line`, `--min-area`, `--interval`, `--out`, `--show`, `--manual-count`.

## Results
On the synthetic sample video (30 s, 30 vehicles crossing the line) the counter
found 27 vehicles, about 90% accuracy. Misses come from low-contrast vehicles
that background subtraction only partly detects.

## Limitations
- Works best with a fixed camera and a clear view of the road.
- Vehicles that overlap heavily can merge into one detection.
- Vehicle type uses a box-size heuristic, not a trained classifier.

## Possible improvements
Use a trained detector (e.g. YOLO) and a stronger tracker (e.g. SORT) to improve accuracy.
