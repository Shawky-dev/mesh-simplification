import functools
import os
import open3d as o3d
import quadric
import vertex_clustering
import vertex_decimation

PROJECT_FOLDER = os.path.dirname(os.path.abspath(__file__))

MODELS = {
    "bunny": o3d.data.BunnyMesh().path,
    "armadillo": o3d.data.ArmadilloMesh().path,
    "dragon": os.path.join(PROJECT_FOLDER, "data", "dragon_recon", "dragon_vrip.ply"),
}

LEVELS = [0.50, 0.25, 0.10, 0.05]

METHODS = {
    "Quadric": quadric.simplify,
    "Vertex clustering": vertex_clustering.simplify,
    "Vertex decimation": vertex_decimation.simplify,
}


@functools.cache
def load(name):
    if not os.path.exists(MODELS[name]):
        raise FileNotFoundError(f"{MODELS[name]} does not exist")
    mesh = o3d.io.read_triangle_mesh(MODELS[name])
    if not mesh.has_triangles():
        raise ValueError(f"{MODELS[name]} has no triangles")
    return mesh
