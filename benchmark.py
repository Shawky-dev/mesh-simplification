import csv
import os
import time
import open3d as o3d
import metrics
import models
import render

RESULTS = "Results"
MESHES = os.path.join(RESULTS, "meshes")
SCREENSHOTS = os.path.join(RESULTS, "screenshots")


def measure(model_name, method, level, original, mesh, seconds):
    name = f"{model_name}_{method.lower().replace(' ', '_')}_{round(level * 100)}"
    mesh_path = os.path.join(MESHES, name + ".ply")
    o3d.io.write_triangle_mesh(mesh_path, mesh)
    render.screenshot(mesh, os.path.join(SCREENSHOTS, name + ".png"))
    chamfer, hausdorff = metrics.shape_error(original, mesh)

    return {
        "name": name,
        "model": model_name,
        "method": method,
        "level": level,
        "triangles": len(mesh.triangles),
        "file_kb": round(os.path.getsize(mesh_path) / 1024, 1),
        "seconds": round(seconds, 3),
        "chamfer_percent": round(chamfer * 100, 5),
        "hausdorff_percent": round(hausdorff * 100, 5),
        "frame_ms": round(render.frame_time(mesh), 2),
    }


os.makedirs(MESHES, exist_ok=True)
os.makedirs(SCREENSHOTS, exist_ok=True)
rows = []

for model_name in models.MODELS:
    original = models.load(model_name)
    rows.append(measure(model_name, "Original", 1.0, original, original, 0.0))
    print(rows[-1])

    for method, simplify in models.METHODS.items():
        for level in models.LEVELS:
            start = time.perf_counter()
            simplified = simplify(original, level)
            seconds = time.perf_counter() - start
            rows.append(measure(model_name, method, level, original, simplified, seconds))
            print(rows[-1])

with open(os.path.join(RESULTS, "results.csv"), "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
