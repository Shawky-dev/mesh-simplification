# Mesh simplification comparison

Code on GitHub: https://github.com/Shawky-dev/mesh-simplification

This project simplifies three Stanford scans (Bunny, Armadillo, Dragon) with three methods and compares how well each keeps the shape. It's for Topic 14, "3D Mesh Optimization for Real-Time Rendering".

The methods are quadric error decimation and vertex clustering from Open3D, and vertex decimation from PyVista/VTK. Each one runs at 50%, 25%, 10% and 5% of the original triangles. Vertex clustering only takes a grid cell size, so `vertex_clustering.py` binary searches the cell size until the triangle count matches the target. That way all three are compared at the same counts.

## Files

```
main.py               the app
models.py             model list, levels, method list, loading
quadric.py            quadric error decimation
vertex_clustering.py  vertex clustering + the cell size search
vertex_decimation.py  vertex decimation
metrics.py            Chamfer and Hausdorff distance
render.py             frame time and screenshots
benchmark.py          runs everything, writes Results/results.csv
charts.py             makes the charts in Results/
```

## Setup

You need Python 3.12 (Open3D 0.20 doesn't support newer versions yet) and [uv](https://docs.astral.sh/uv/).

```
uv venv --python 3.12
uv pip install -r requirements.txt
```

Tested with open3d 0.20.0, pyvista 0.49.3 (vtk 9.7.2) and matplotlib 3.11.2.

Open3D downloads the Bunny and Armadillo by itself on the first run. The Dragon has to be downloaded once:

```
mkdir -p data
curl -L -o data/dragon_recon.tar.gz https://graphics.stanford.edu/pub/3Dscanrep/dragon/dragon_recon.tar.gz
tar -xzf data/dragon_recon.tar.gz -C data
```

In the submission zip the Dragon is already in `Assets/dragon_recon/`. Copy that folder into `Source_Code/data/` instead of downloading it.

## Running the app

```
uv run python main.py
```

Pick a model, method and level on the right, or type your own percentage (0.01 to 100). The original shows on the left and the simplified mesh on the right, with the triangle counts, time and error under the controls. You can switch to edges only to see the triangles, open your own .ply/.obj/.stl/.off/.gltf/.glb file, and export the result.

## Reproducing the results

```
uv run python benchmark.py
uv run python charts.py
```

The benchmark takes a few minutes. It runs every model, method and level plus each original (39 rows) and records triangles, file size, time, Chamfer, Hausdorff and frame time in `Results/results.csv`. The charts and comparison grids end up in `Results/`.

Shape error samples 100,000 points on each surface and measures their exact distance to the other surface, in both directions. Chamfer is the average, Hausdorff the worst point, both as a percentage of the model's bounding box diagonal. Frame time draws 16 copies of the mesh and takes the median of three 60-frame averages, with vsync off (`vblank_mode=0`).

I ran it on an AMD Ryzen 5 5600H with 13 GB RAM on Arch Linux. Frame times come from the integrated Radeon GPU, since that's the default OpenGL device on this laptop.

## Credits and licenses

- Open3D (MIT) for loading, two of the methods, distances and rendering
- PyVista (MIT) and VTK (BSD 3-Clause) for vertex decimation
- Matplotlib (PSF-based license) and NumPy (BSD 3-Clause)
- The models come from the Stanford 3D Scanning Repository, free for research use with credit to the Stanford Computer Graphics Laboratory. They aren't included here.

## AI usage

I built this with Claude Code (Claude Opus 5.5) as a pair programmer. It proposed and explained each step and I approved it before anything was changed. I tested the app and made the design calls, like swapping the Knot model for the Dragon, adding the edge view, custom percentages, a third method and import/export. It also helped track down bugs (the crash at 0%, unused vertices left by quadric) and drafted this README.

## Limitations

Hausdorff reacts to single outliers. The Dragon scan has 151 loose pieces, many of them stray triangles, and losing one can set the worst-case error by itself (the jumps to about 0.96%).

Each time is from a single run, so small timings like the Bunny's are noisy.

Frame times depend on the GPU, and `vblank_mode` only works on Mesa drivers.

The distance metrics don't see shading, so a mesh can score well and still look faceted.

Below about 0.1% the methods can't hit the same triangle counts anymore, so they aren't directly comparable there.
