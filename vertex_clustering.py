def simplify(mesh, level):
    target = int(len(mesh.triangles) * level)
    low = 0.0
    high = max(mesh.get_axis_aligned_bounding_box().get_extent())
    best = None
    for _ in range(20):
        size = (low + high) / 2
        result = mesh.simplify_vertex_clustering(size)
        if len(result.triangles) > target:
            low = size  # too many triangles: cells must grow
        else:
            high = size  # too few triangles: cells must shrink
        if best is None or abs(len(result.triangles) - target) < abs(len(best.triangles) - target):
            best = result
    return best
