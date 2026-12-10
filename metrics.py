import numpy as np
import open3d as o3d

NUMBER_OF_POINTS = 100_000


def distances_between(mesh_a, mesh_b):
    point_cloud = mesh_a.sample_points_uniformly(NUMBER_OF_POINTS)
    points = np.asarray(point_cloud.points, dtype=np.float32)

    scene = o3d.t.geometry.RaycastingScene()
    scene.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(mesh_b))

    result = scene.compute_distance(o3d.core.Tensor(points))
    return result.numpy()


def shape_error(original, simplified):
    o3d.utility.random.seed(0)
    lost_detail = distances_between(original, simplified)
    added_junk = distances_between(simplified, original)
    size = np.linalg.norm(original.get_axis_aligned_bounding_box().get_extent())

    chamfer = (lost_detail.mean() + added_junk.mean()) / 2 / size
    hausdorff = max(lost_detail.max(), added_junk.max()) / size
    return chamfer, hausdorff
