"""Cover chart for the sanity-layer article. Numbers come from `python3 sanity_layer.py` (seed 7)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

layers = ["Range checks", "+ Cross-field\ninvariants", "+ Repeat check"]
caught_x1 = [33, 61, 78]   # catch rate, generator noise x1
caught_x3 = [33, 78, 86]   # catch rate, generator noise x3
false_x3 = [0.0, 47.1, 47.1]  # false alarms on clean records, noise x3 (941 of 1,999)

x = np.arange(len(layers))
w = 0.26
fig, ax = plt.subplots(figsize=(12, 6.2), dpi=100)
b1 = ax.bar(x - w, caught_x1, w, color="#2E5A88", label="Errors caught, clean data (noise ×1)")
b2 = ax.bar(x, caught_x3, w, color="#7FA4CB", label="Errors caught, noisy data (noise ×3)")
b3 = ax.bar(x + w, false_x3, w, color="#C8553D", label="False alarms on clean records, noisy data (×3)")

for bars in (b1, b2, b3):
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 1.5, f"{h:.0f}%", ha="center", va="bottom",
                fontsize=13, fontweight="bold")

ax.set_ylim(0, 100)
ax.set_xticks(x, layers, fontsize=12)
ax.set_ylabel("Share of records flagged (%)", fontsize=12)
ax.set_title("Catch rate goes up with noise. So do false alarms. Report both.", fontsize=14, pad=14)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, fontsize=10.5, loc="upper left")
fig.text(0.01, 0.01, "Source: sanity_layer.py, seed 7, 1,800 injected errors per run. Synthetic test, not a general rate.",
         fontsize=10, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig("catch-rate-vs-false-alarms.png")
print("wrote catch-rate-vs-false-alarms.png")
