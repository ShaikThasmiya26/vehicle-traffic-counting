"""Create the results chart used in the README from results_events.csv."""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

events = sys.argv[1] if len(sys.argv) > 1 else "results_events.csv"
out = sys.argv[2] if len(sys.argv) > 2 else "images/counts_per_interval.png"

df = pd.read_csv(events)
table = df.groupby(["interval", "type"]).size().unstack(fill_value=0)
ax = table.plot(kind="bar", stacked=True, figsize=(7, 4), rot=0)
ax.set_xlabel("Interval start (seconds)")
ax.set_ylabel("Vehicles counted")
ax.set_title("Vehicles counted per 10-second interval")
for i, total in enumerate(table.sum(axis=1)):
    ax.text(i, total + 0.2, str(total), ha="center")
plt.tight_layout()
plt.savefig(out, dpi=150)
