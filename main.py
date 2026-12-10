import open3d as o3d

MODELS = {
    "bunny": o3d.data.BunnyMesh().path,
    "armadillo": o3d.data.ArmadilloMesh().path,
    "dragon": "data/dragon_recon/dragon_vrip.ply",
}

LEVELS = [0.50, 0.25, 0.10, 0.05]

for name, path in MODELS.items():
    mesh = o3d.io.read_triangle_mesh(path)
    original = len(mesh.triangles)
    print(name, original, "triangles")
    for level in LEVELS:
        simplified = mesh.simplify_quadric_decimation(int(original * level))
        print(f"  quadric {level:.0%}: {len(simplified.triangles)} triangles")
