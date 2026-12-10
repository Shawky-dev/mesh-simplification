import open3d as o3d

MODELS = {
    "bunny": o3d.data.BunnyMesh().path,
    "armadillo": o3d.data.ArmadilloMesh().path,
    "dragon": "data/dragon_recon/dragon_vrip.ply",
}

for name, path in MODELS.items():
    mesh = o3d.io.read_triangle_mesh(path)
    print(name, len(mesh.vertices), "vertices,", len(mesh.triangles), "triangles")
