def simplify(mesh, level):
    return mesh.simplify_quadric_decimation(int(len(mesh.triangles) * level))
