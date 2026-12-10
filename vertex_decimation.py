import numpy as np
import open3d as o3d
import pyvista as pv


def simplify(mesh, level):
    vertices = np.asarray(mesh.vertices)
    triangles = np.asarray(mesh.triangles)
    faces = np.hstack([np.full((len(triangles), 1), 3), triangles])

    result = pv.PolyData(vertices, faces).decimate_pro(1 - level)

    new_triangles = result.faces.reshape(-1, 4)[:, 1:]
    return o3d.geometry.TriangleMesh(
        o3d.utility.Vector3dVector(result.points),
        o3d.utility.Vector3iVector(new_triangles),
    )
