def simplify(mesh, level):
    result = mesh.simplify_quadric_decimation(int(len(mesh.triangles) * level))
    return result.remove_unreferenced_vertices()
