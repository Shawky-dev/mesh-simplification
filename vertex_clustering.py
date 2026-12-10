def simplify(mesh, level):
    target = int(len(mesh.triangles) * level)
    low = 0.0
    high = max(mesh.get_axis_aligned_bounding_box().get_extent())
    best_mesh = None
    best_miss = float("inf")

    for _ in range(20):
        cell_size = (low + high) / 2
        result = mesh.simplify_vertex_clustering(cell_size)
        triangles = len(result.triangles)

        if triangles > target:
            low = cell_size
        else:
            high = cell_size

        miss = abs(triangles - target)
        if miss < best_miss:
            best_mesh = result
            best_miss = miss

    return best_mesh.remove_unreferenced_vertices()
