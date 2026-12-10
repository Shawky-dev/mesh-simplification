import os
import statistics
import time
import open3d as o3d

os.environ["vblank_mode"] = "0"

GRID = 4
FRAMES = 60
REPEATS = 3


def open_window(meshes):
    window = o3d.visualization.Visualizer()
    window.create_window(width=800, height=600, visible=False)
    for mesh in meshes:
        window.add_geometry(mesh)
    return window


def with_normals(mesh):
    copy = o3d.geometry.TriangleMesh(mesh)
    copy.compute_vertex_normals()
    return copy


def frame_time(mesh):
    mesh = with_normals(mesh)
    step = mesh.get_axis_aligned_bounding_box().get_extent().max() * 1.2
    copies = []
    for row in range(GRID):
        for col in range(GRID):
            copies.append(o3d.geometry.TriangleMesh(mesh).translate((col * step, row * step, 0)))

    window = open_window(copies)
    camera = window.get_view_control()
    for _ in range(5):
        window.poll_events()
        window.update_renderer()

    measurements = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        for _ in range(FRAMES):
            camera.rotate(5, 0)
            window.poll_events()
            window.update_renderer()
        measurements.append((time.perf_counter() - start) / FRAMES * 1000)

    window.destroy_window()
    return statistics.median(measurements)


def screenshot(mesh, path):
    window = open_window([with_normals(mesh)])
    window.capture_screen_image(path, do_render=True)
    window.destroy_window()
