"""Generate a synthetic top-down 'traffic' video so the counter can be tested
without real footage. Prints the true number of vehicles that cross the line."""
import random
import sys

import cv2
import numpy as np

W, H, FPS, SECONDS = 640, 480, 25, 30
random.seed(7)
out = sys.argv[1] if len(sys.argv) > 1 else "sample_traffic.mp4"
vw = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
lanes = [140, 260, 380, 500]
LINE_Y = int(H * 0.6)
vehicles, spawned, crossed = [], 0, 0
for f in range(FPS * SECONDS):
    frame = np.full((H, W, 3), 90, np.uint8)
    for x in (200, 320, 440):
        cv2.line(frame, (x, 0), (x, H), (200, 200, 200), 1)
    if random.random() < 0.05:
        kind = random.choice([(22, 40), (40, 70), (50, 110)])
        lane = random.choice(lanes) - 40
        if all(abs(v["x"] - lane) > 5 or v["y"] > 150 for v in vehicles):
            vehicles.append({"x": lane + random.randint(-10, 10), "y": -kind[1],
                             "w": kind[0], "h": kind[1], "v": random.uniform(4, 7),
                             "c": tuple(random.randint(40, 255) for _ in range(3))})
            spawned += 1
    for v in vehicles:
        old_c = v["y"] + v["h"] / 2
        v["y"] += v["v"]
        if old_c < LINE_Y <= v["y"] + v["h"] / 2:
            crossed += 1
        cv2.rectangle(frame, (int(v["x"]), int(v["y"])),
                      (int(v["x"] + v["w"]), int(v["y"] + v["h"])), v["c"], -1)
    vehicles = [v for v in vehicles if v["y"] < H]
    vw.write(frame)
vw.release()
print(f"Wrote {out}; vehicles spawned: {spawned}; true crossings of the counting line: {crossed}")
