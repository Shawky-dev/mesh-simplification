import csv
import os
import matplotlib.pyplot as plt
import models

RESULTS = "Results"
COLORS = {
    "Quadric": "#257de0",
    "Vertex clustering": "#f47230",
    "Vertex decimation": "#00b894",
}
TEXT = "#191919"
MUTED = "#666666"
GRID_LINES = "#e5e5e5"
LEVEL_TICKS = [level * 100 for level in models.LEVELS]

plt.rcParams.update({
    "font.size": 9,
    "text.color": TEXT,
    "axes.labelcolor": TEXT,
    "axes.edgecolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

with open(os.path.join(RESULTS, "results.csv")) as file:
    rows = list(csv.DictReader(file))


def rows_for(model_name, method):
    return [row for row in rows if row["model"] == model_name and row["method"] == method]


def line_chart(column, y_label, title, file_name, log_scale=False, show_original=False):
    figure, axes = plt.subplots(1, len(models.MODELS), figsize=(10, 3.2))

    for axis, model_name in zip(axes, models.MODELS):
        for method, color in COLORS.items():
            points = rows_for(model_name, method)
            x = [float(row["level"]) * 100 for row in points]
            y = [float(row[column]) for row in points]
            axis.plot(x, y, color=color, linewidth=1.5, marker="o", markersize=5, label=method)

        if show_original:
            original = rows_for(model_name, "Original")[0]
            axis.axhline(float(original[column]), color=MUTED, linewidth=1, linestyle="--", label="Original")

        axis.set_title(model_name.capitalize())
        axis.set_xscale("log")
        axis.set_xticks(LEVEL_TICKS)
        axis.set_xticklabels([f"{tick:.0f}%" for tick in LEVEL_TICKS])
        axis.minorticks_off()
        axis.invert_xaxis()
        axis.set_xlabel("Triangles kept")
        if log_scale:
            axis.set_yscale("log")
        axis.grid(True, color=GRID_LINES, linewidth=0.8)
        axis.set_axisbelow(True)

    axes[0].set_ylabel(y_label)
    axes[0].legend(frameon=False)
    figure.suptitle(title)
    figure.tight_layout()
    figure.savefig(os.path.join(RESULTS, file_name), dpi=200)
    plt.close(figure)


def comparison_grid(model_name):
    columns = ["Original"] + [f"{level:.0%}" for level in models.LEVELS]
    figure, axes = plt.subplots(len(COLORS), len(columns), figsize=(10, 6))
    original = rows_for(model_name, "Original")[0]

    for row_index, method in enumerate(COLORS):
        images = [original] + rows_for(model_name, method)
        for col_index, row in enumerate(images):
            axis = axes[row_index][col_index]
            axis.imshow(plt.imread(os.path.join(RESULTS, "screenshots", row["name"] + ".png")))
            axis.set_xticks([])
            axis.set_yticks([])
            for spine in axis.spines.values():
                spine.set_visible(False)
            if row_index == 0:
                axis.set_title(columns[col_index])
            if col_index == 0:
                axis.set_ylabel(method)
            axis.set_xlabel(f"{int(row['triangles'])} triangles", color=MUTED, fontsize=8)

    figure.suptitle(f"{model_name.capitalize()}: each method at each level")
    figure.tight_layout()
    figure.savefig(os.path.join(RESULTS, f"grid_{model_name}.png"), dpi=200)
    plt.close(figure)


line_chart("chamfer_percent", "Chamfer distance (% of model size)", "Average shape error", "chamfer.png", log_scale=True)
line_chart("hausdorff_percent", "Hausdorff distance (% of model size)", "Worst-case shape error", "hausdorff.png", log_scale=True)
line_chart("seconds", "Simplification time (s)", "Time to simplify", "time.png")
line_chart("file_kb", "File size (KB, binary PLY)", "File size", "file_size.png", show_original=True)
line_chart("frame_ms", "Frame time (ms, 16 copies)", "Rendering time per frame", "frame_time.png", show_original=True)

for model_name in models.MODELS:
    comparison_grid(model_name)
