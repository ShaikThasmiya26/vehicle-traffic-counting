"""Vehicle detection and traffic counting from recorded video.

Pipeline: frame -> background subtraction (MOG2) -> noise cleanup ->
contour detection -> centroid tracking -> count vehicles crossing a line
-> export counts per time interval to CSV / Excel.
"""
import argparse
import math

import cv2
import numpy as np
import pandas as pd


class CentroidTracker:
    """Very small nearest-centroid tracker."""

    def __init__(self, max_distance=60, max_missing=8):
        self.next_id = 0
        self.objects = {}  # id -> (centroid, missing_frames)
        self.max_distance = max_distance
        self.max_missing = max_missing

    def update(self, centroids):
        assigned, used = {}, set()
        for oid, (old, _) in list(self.objects.items()):
            best, best_d = None, self.max_distance
            for i, c in enumerate(centroids):
                if i in used:
                    continue
                d = math.dist(old, c)
                if d < best_d:
                    best, best_d = i, d
            if best is None:
                cen, miss = self.objects[oid]
                if miss + 1 > self.max_missing:
                    del self.objects[oid]
                else:
                    self.objects[oid] = (cen, miss + 1)
            else:
                used.add(best)
                self.objects[oid] = (centroids[best], 0)
                assigned[oid] = centroids[best]
        for i, c in enumerate(centroids):
            if i not in used:
                self.objects[self.next_id] = (c, 0)
                assigned[self.next_id] = c
                self.next_id += 1
        return assigned


def classify(area, small, large):
    if area < small:
        return "bike"
    if area < large:
        return "car"
    return "truck"


def run(video, line_pos, min_area, interval_s, out_prefix, show, manual_count, snapshot=None):
    cap = cv2.VideoCapture(video)
    if not cap.isOpened():
        raise SystemExit(f"Cannot open video: {video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    line_y = int(height * line_pos)

    subtractor = cv2.createBackgroundSubtractorMOG2(history=200, varThreshold=40, detectShadows=True)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    tracker = CentroidTracker()
    prev_y, counted, events = {}, set(), []
    frame_no = 0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame_no += 1
        mask = subtractor.apply(frame)
        _, mask = cv2.threshold(mask, 200, 255, cv2.THRESH_BINARY)  # drop shadows
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.dilate(mask, kernel, iterations=2)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        boxes = [cv2.boundingRect(c) for c in contours if cv2.contourArea(c) >= min_area]
        centroids = [(x + w // 2, y + h // 2) for x, y, w, h in boxes]
        areas = {c: w * h for c, (x, y, w, h) in zip(centroids, boxes)}

        for oid, c in tracker.update(centroids).items():
            if oid in prev_y and oid not in counted:
                p = prev_y[oid]
                if (p < line_y <= c[1]) or (p >= line_y > c[1]):  # crossed the line
                    counted.add(oid)
                    events.append({
                        "time_s": round(frame_no / fps, 2),
                        "vehicle_id": oid,
                        "type": classify(areas.get(c, 0), min_area * 3, min_area * 9),
                    })
            prev_y[oid] = c[1]

        if show or (snapshot and frame_no == total_frames // 2):
            for x, y, w, h in boxes:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.line(frame, (0, line_y), (frame.shape[1], line_y), (0, 0, 255), 2)
            cv2.putText(frame, f"Count: {len(events)}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            if snapshot and frame_no == total_frames // 2:
                cv2.imwrite(snapshot, frame)
            if show:
                cv2.imshow("Traffic counting", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    cap.release()
    cv2.destroyAllWindows()

    df = pd.DataFrame(events, columns=["time_s", "vehicle_id", "type"])
    duration = frame_no / fps
    df["interval"] = (df["time_s"] // interval_s * interval_s).astype(int) if len(df) else []
    summary = (df.groupby(["interval", "type"]).size().unstack(fill_value=0)
               if len(df) else pd.DataFrame())
    if len(summary):
        summary["total"] = summary.sum(axis=1)

    df.to_csv(f"{out_prefix}_events.csv", index=False)
    with pd.ExcelWriter(f"{out_prefix}_summary.xlsx") as xw:
        df.to_excel(xw, sheet_name="events", index=False)
        summary.to_excel(xw, sheet_name=f"per_{interval_s}s")

    print(f"Video length: {duration:.1f}s | vehicles counted: {len(df)}")
    if len(summary):
        print(summary)
    if manual_count:
        acc = 100 * (1 - abs(len(df) - manual_count) / manual_count)
        print(f"Manual count: {manual_count} | accuracy: {acc:.1f}%")
    return len(df)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video")
    p.add_argument("--line", type=float, default=0.6, help="counting line position (0-1 of frame height)")
    p.add_argument("--min-area", type=int, default=400)
    p.add_argument("--interval", type=int, default=10, help="summary interval in seconds")
    p.add_argument("--out", default="results")
    p.add_argument("--show", action="store_true", help="display video window")
    p.add_argument("--manual-count", type=int, help="manually counted vehicles, to check accuracy")
    p.add_argument("--snapshot", help="save an annotated mid-video frame to this image path")
    a = p.parse_args()
    run(a.video, a.line, a.min_area, a.interval, a.out, a.show, a.manual_count, a.snapshot)
