# 🚗 Vehicle Detection and Traffic Counting from Video

**What the title means**

- **Vehicle Detection**: finding the moving vehicles in each video frame using computer vision.
- **Traffic Counting**: tracking each detected vehicle and counting it once when it crosses a virtual line on the road, then grouping the counts by vehicle type and time interval.
- **from Video**: the input is an ordinary recorded video, with no special sensors or hardware. The output is a table of numbers (CSV / Excel) that can be used for traffic analysis.

---

## Project Overview

Traffic counts help city planners, road authorities and businesses understand how busy a road is, when peak hours occur and what mix of vehicles uses it. Counting by hand is slow and error-prone.

This project automates it. It reads a traffic video frame by frame, separates moving vehicles from the static road, tracks them across frames and counts each vehicle when it crosses a counting line. Results are exported to CSV and Excel, with a per-interval summary by vehicle type.

**How it works**

1. Read the video frame by frame with OpenCV.
2. Separate moving vehicles from the background using **MOG2 background subtraction**.
3. Clean the mask: threshold out shadows, morphological opening, dilation.
4. Find vehicle contours and take their bounding boxes and centroids.
5. Track centroids across frames with a **nearest-centroid tracker**.
6. Count a vehicle **once**, when its centroid crosses the counting line.
7. Label each vehicle as bike / car / truck by bounding-box area (a size heuristic).
8. Export an events table and a per-interval summary to `results_events.csv` and `results_summary.xlsx`.

## Objectives

- Detect moving vehicles in recorded traffic video.
- Count each vehicle exactly once as it crosses a configurable line.
- Classify vehicles roughly by size (bike / car / truck).
- Summarise traffic by time interval and vehicle type.
- Export results as CSV and Excel for further analysis.
- Measure accuracy against a manual count.

## Technologies Used

| Area | Tools |
|---|---|
| Language | Python 3 |
| Computer vision | OpenCV (MOG2 background subtraction, contours, morphology) |
| Data handling | NumPy, pandas |
| Export | CSV, Excel (openpyxl) |
| Charts | Matplotlib (results chart only) |

## Project Structure

```
vehicle-traffic-counting/
├── vehicle_counter.py        # Main pipeline: detect, track, count, export
├── make_sample_video.py      # Generates a synthetic test video with known ground truth
├── make_figures.py           # Builds the results chart from results_events.csv
├── images/
│   ├── annotated_frame.png   # Example frame with detections and counting line
│   └── counts_per_interval.png
├── requirements.txt
└── README.md
```

Running the counter creates `results_events.csv` and `results_summary.xlsx`; these, and any `.mp4` files, are git-ignored.

## How to Run

```bash
git clone https://github.com/ShaikThasmiya26/vehicle-traffic-counting.git
cd vehicle-traffic-counting
pip install -r requirements.txt

# optional: generate a synthetic test video (prints the true crossing count)
python make_sample_video.py sample_traffic.mp4

# count vehicles; --manual-count prints accuracy against your own count
python vehicle_counter.py sample_traffic.mp4 --interval 10 --manual-count 30

# with a real video, show the live window and move the line (0-1 of frame height)
python vehicle_counter.py road.mp4 --line 0.6 --show
```

**Options:** `--line`, `--min-area`, `--interval`, `--out`, `--show`, `--manual-count`, `--snapshot` (save an annotated frame).

## Result & Visualization

Tested on a 30-second synthetic video in which **30 vehicles** cross the counting line.

| Metric | Value |
|---|---|
| Vehicles counted | **27** |
| Manual / true count | 30 |
| Accuracy | **90%** |

**Detection and counting line** (green boxes are detected vehicles, red line is the counting line):

![Annotated frame](images/annotated_frame.png)

**Counts per 10-second interval:**

![Counts per interval](images/counts_per_interval.png)

| Interval start (s) | Car | Truck | Total |
|---|---|---|---|
| 0 | 2 | 2 | 4 |
| 10 | 6 | 7 | 13 |
| 20 | 3 | 7 | 10 |

## Key Findings

- The pipeline counted **27 of 30** vehicles (90% accuracy) on the sample video. It undercounts rather than overcounts.
- **Traffic was busiest between 10 and 20 seconds** (13 vehicles), the kind of peak-period view the per-interval summary is built to show.
- **Missed vehicles are low-contrast ones.** Background subtraction only partly detects vehicles whose colour is close to the road, so they can be split or dropped. The example frame shows one vehicle with only part of its body boxed.
- **Vehicle-type labels are the weakest part.** The box-area heuristic labelled 16 vehicles as trucks, 11 as cars and none as bikes, even though the video contains small vehicles. Detection boxes are enlarged by the dilation step, which pushes vehicles into a larger size class.
- Counting each vehicle once, at a line, avoids double counting without needing a complex tracker.

## Limitations

- Works best with a fixed camera and a clear view of the road.
- Vehicles that overlap heavily can merge into a single detection.
- Vehicle type is a size heuristic, not a trained classifier.
- Evaluated on synthetic video only; real-world footage (lighting, shadows, weather) has not been tested yet.

## Future Improvements

- Replace background subtraction with a trained detector such as **YOLO** for accurate detection and real vehicle-type classification.
- Use a stronger tracker such as **SORT / DeepSORT** to handle occlusion and overlapping vehicles.
- Test on real road footage and report accuracy across lighting and weather conditions.
- Support **two-way traffic** with separate counts per direction.
- Estimate **vehicle speed** from tracked movement.
- Add a **dashboard** (e.g. Streamlit) to upload a video and view live counts and charts.

## Author

**Shaik Thasmiya** 

computer vision and data enthusiast who builds practical, well-documented projects that turn raw video into data people can act on.

🔗 GitHub: [@ShaikThasmiya26](https://github.com/ShaikThasmiya26)
