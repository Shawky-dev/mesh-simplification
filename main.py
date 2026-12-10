import open3d as o3d

MODELS = {
    "bunny": o3d.data.BunnyMesh(),
    "armadillo": o3d.data.ArmadilloMesh(),
    "knot": o3d.data.KnotMesh(),
}

for name, dataset in MODELS.items():
    mesh = o3d.io.read_triangle_mesh(dataset.path)
    print(name, len(mesh.vertices), "vertices,", len(mesh.triangles), "triangles")
