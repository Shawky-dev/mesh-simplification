import functools
import open3d as o3d

MODELS = {
    "bunny": o3d.data.BunnyMesh().path,
    "armadillo": o3d.data.ArmadilloMesh().path,
    "dragon": "data/dragon_recon/dragon_vrip.ply",
}

LEVELS = [0.50, 0.25, 0.10, 0.05]


@functools.cache
def load(name):
    return o3d.io.read_triangle_mesh(MODELS[name])


def quadric(mesh, level):
    return mesh.simplify_quadric_decimation(int(len(mesh.triangles) * level))
