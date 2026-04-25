# sketch_to_3d.py — How It Works & How To Use It

Convert hand-drawn multi-view sketches on a single page into a 3D wire mesh.
No GPU required. Runs entirely on CPU.

---

## What It Does

You draw an object from multiple angles on one page (front, side, top views).
The script finds each drawing, extracts its silhouette, and uses those shapes
to carve a 3D volume — then surfaces it as a wire mesh you can rotate and export.

---

## How It Works

### Step 1 — Region Detection
Scans the image for distinct sketch areas using adaptive thresholding (handles
uneven lighting and off-white paper). Strokes are dilated into blobs so each
drawing becomes one connected region. Bounding boxes are sorted top→bottom,
left→right.

### Step 2 — Silhouette Extraction
For each region crop:
- Adaptive threshold isolates dark marks from background
- Morphological closing seals gaps between sketch lines (handles sketchy/open outlines)
- Largest external contour is filled to get a solid silhouette shape
- Interior holes are flood-filled from border pixels so the shape is fully solid

### Step 3 — Visual Hull (Space Carving)
Starts with a full cube of voxels (`resolution³`). For each view:
- The silhouette is resized to match the voxel grid
- Any voxel that doesn't project onto the silhouette is carved away

Projection axes (orthographic):
| View | Looks along | Projects onto |
|------|-------------|---------------|
| front / back | Z axis | XY plane |
| side / right | X axis | ZY plane |
| top / bottom | Y axis | XZ plane |

What survives carving is the **visual hull** — the tightest 3D shape consistent
with all the silhouettes.

### Step 4 — Marching Cubes
`skimage.measure.marching_cubes` converts the voxel volume into a triangle mesh
(vertices + faces).

### Step 5 — Wire Mesh Display
Unique edges are extracted from the triangle faces and drawn in a matplotlib 3D
plot. The window is interactive — click and drag to rotate.

---

## Setup

```bash
cd ~/LiTo-Surface_Light_Field_Tokenization
python3 -m venv .venv
source .venv/bin/activate
pip install opencv-python scikit-image trimesh
```

---

## Usage

```bash
source .venv/bin/activate

# Basic — auto-detects regions, assigns front / side / top in order
python sketch_to_3d.py sketch.jpg

# Specify which view each drawing represents (order: top→bottom, left→right)
python sketch_to_3d.py sketch.jpg --views front side top

# Show detected regions + silhouettes before the 3D mesh (good for debugging)
python sketch_to_3d.py sketch.jpg --show-steps

# Higher resolution voxel grid (better mesh, slower)
python sketch_to_3d.py sketch.jpg --resolution 96

# Export mesh to file
python sketch_to_3d.py sketch.jpg --export output.obj
python sketch_to_3d.py sketch.jpg --export output.stl

# Combine options
python sketch_to_3d.py sketch.jpg --views front side top --resolution 96 --show-steps --export out.obj
```

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `image` | *(required)* | Path to your sketch image |
| `--views` | auto | View name per region: `front` `back` `side` `right` `top` `bottom` |
| `--resolution` | `64` | Voxel grid size (64 = 64×64×64). Higher = finer mesh, slower |
| `--show-steps` | off | Display each region crop and its silhouette before the mesh |
| `--export FILE` | off | Save mesh as `.obj` or `.stl` (opens in Blender, MeshLab, FreeCAD) |

---

## Tips for Best Results

**Sketching:**
- Use dark pen/marker on white or light paper
- Leave clear white space between each view — the detector uses gaps to separate drawings
- Draw closed outlines where possible; gaps in lines reduce silhouette quality
- Include all three views (front, side, top) for a well-constrained 3D shape

**Page layout (auto-detection assumes this order):**

```
+-------------+-------------+
|             |             |
|  Front view |  Side view  |
|             |             |
+-------------+-------------+
|             |
|  Top view   |
|             |
+-------------+
```

**Debugging:**
- Use `--show-steps` to check if regions and silhouettes look right
- If silhouettes are patchy, your sketch lines may have large gaps — try drawing more closed shapes
- If only one region is detected when there should be more, the sketches may be too close together — add more white space between drawings

**Resolution:**
- `--resolution 48` — fast, rough mesh (good for quick tests)
- `--resolution 64` — default, good balance
- `--resolution 96` — smoother mesh, noticeably slower
- `--resolution 128` — high quality, takes a while on CPU

---

## Output

The wire mesh window is interactive:
- **Left-click drag** — rotate
- **Right-click drag / scroll** — zoom
- **Middle-click drag** — pan

Exported `.obj` files can be opened in:
- **Blender** — File → Import → Wavefront (.obj), then toggle Viewport Shading to Wireframe
- **MeshLab** — File → Import Mesh
- **FreeCAD** — File → Import

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `opencv-python` | Image loading, thresholding, morphology |
| `scikit-image` | Marching cubes algorithm |
| `trimesh` | Mesh export (.obj / .stl) |
| `numpy` | Array maths |
| `matplotlib` | 3D wire mesh display |
