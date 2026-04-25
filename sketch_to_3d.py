#!/usr/bin/env python3
"""
sketch_to_3d.py — Hand-sketch multi-view → 3D wire mesh (CPU-only)

Draws on separate regions of one image (front, side, top views) and
reconstructs a simple 3D wire mesh via visual hull + marching cubes.

Usage:
    python sketch_to_3d.py sketch.jpg
    python sketch_to_3d.py sketch.jpg --views front side top
    python sketch_to_3d.py sketch.jpg --resolution 80 --show-steps
    python sketch_to_3d.py sketch.jpg --export out.obj

View names: front back side right top bottom
"""

import sys
import argparse
import numpy as np
import cv2
from skimage.measure import marching_cubes
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D   # noqa: F401
import trimesh


# ── 1. FIND SKETCH REGIONS ────────────────────────────────────────────────────

def detect_sketch_regions(gray, min_area_frac=0.015):
    """
    Locate each individual drawing on the page.
    Assumes dark marks on a light/white background.
    Returns list of (x, y, w, h), sorted top→bottom then left→right.
    """
    h, w = gray.shape

    # Adaptive threshold handles uneven lighting / paper colour
    binary = cv2.adaptiveThreshold(gray, 255,
                                   cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY_INV, 51, 10)

    # Dilate heavily so all strokes in one drawing merge into one blob
    dil = max(30, int(min(h, w) * 0.06))
    kernel = np.ones((dil, dil), np.uint8)
    dilated = cv2.dilate(binary, kernel)

    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)

    regions = []
    min_area = h * w * min_area_frac
    pad = dil // 2
    for cnt in contours:
        if cv2.contourArea(cnt) < min_area:
            continue
        x0, y0, rw, rh = cv2.boundingRect(cnt)
        x0 = max(0, x0 - pad)
        y0 = max(0, y0 - pad)
        rw = min(w - x0, rw + pad * 2)
        rh = min(h - y0, rh + pad * 2)
        regions.append((x0, y0, rw, rh))

    # Sort: top row first, left-to-right within each row
    regions.sort(key=lambda r: (r[1] // (h // 4), r[0]))
    return regions


# ── 2. EXTRACT SILHOUETTE ─────────────────────────────────────────────────────

def extract_silhouette(region_gray):
    """
    Turn a sketch crop into a filled binary silhouette.
    Handles open/sketchy lines by closing gaps before flood-filling.
    Returns bool array, True = inside the object.
    """
    h, w = region_gray.shape

    # Threshold marks
    binary = cv2.adaptiveThreshold(region_gray, 255,
                                   cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY_INV, 31, 8)

    # Close gaps between strokes (seal the outline)
    close_sz = max(9, int(min(h, w) * 0.07))
    if close_sz % 2 == 0:
        close_sz += 1
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE,
                                       (close_sz, close_sz))
    closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

    # Fill the largest external contour → solid silhouette
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)
    sil = np.zeros((h, w), np.uint8)
    if contours:
        largest = max(contours, key=cv2.contourArea)
        cv2.drawContours(sil, [largest], 0, 255, cv2.FILLED)

    # Fill any enclosed holes (flood-fill background from every border pixel)
    inv = cv2.bitwise_not(sil)
    flood = inv.copy()
    fmask = np.zeros((h + 2, w + 2), np.uint8)
    seeds = ([(0, x) for x in range(0, w, 4)] +
             [(h - 1, x) for x in range(0, w, 4)] +
             [(y, 0) for y in range(0, h, 4)] +
             [(y, w - 1) for y in range(0, h, 4)])
    for (ys, xs) in seeds:
        if flood[ys, xs] == 255:
            cv2.floodFill(flood, fmask, (xs, ys), 0)
    sil = cv2.bitwise_or(sil, flood)

    return sil > 0


# ── 3. VISUAL HULL (SPACE CARVING) ───────────────────────────────────────────
#
# Grid axes: grid[ix, iy, iz]
#   ix → X (left-right)   iy → Y (top-bottom)   iz → Z (front-back)
#
# Orthographic projections:
#   front/back  (look along Z):  sil[iy, ix]  → broadcast on Z axis
#   side/right  (look along X):  sil[iy, iz]  → broadcast on X axis
#   top/bottom  (look along Y):  sil[iz, ix]  → broadcast on Y axis

VIEW_AXIS = {
    'front': 'z', 'back':  'z',
    'side':  'x', 'right': 'x',
    'top':   'y', 'bottom':'y',
}

def compute_visual_hull(silhouettes, views, resolution=64):
    R = resolution
    grid = np.ones((R, R, R), dtype=bool)

    for sil, view in zip(silhouettes, views):
        s = cv2.resize(sil.astype(np.uint8) * 255, (R, R),
                       interpolation=cv2.INTER_LINEAR) > 127

        axis = VIEW_AXIS.get(view, 'z')
        if axis == 'z':
            # s[iy, ix] → s.T[ix, iy] → broadcast along iz
            grid &= s.T[:, :, np.newaxis]
        elif axis == 'x':
            # s[iy, iz] → broadcast along ix
            grid &= s[np.newaxis, :, :]
        elif axis == 'y':
            # s[iz, ix] → s.T[ix, iz] → broadcast along iy
            grid &= s.T[:, np.newaxis, :]

    return grid


# ── 4. VOXEL GRID → MESH ─────────────────────────────────────────────────────

def voxels_to_mesh(grid):
    from scipy.ndimage import gaussian_filter
    # Smooth the voxel field before marching cubes → cleaner surface
    smoothed = gaussian_filter(grid.astype(float), sigma=1.5)
    padded = np.pad(smoothed, 1, constant_values=0.0)
    verts, faces, _, _ = marching_cubes(padded, level=0.5)
    verts -= 1  # undo padding offset
    return verts, faces


# ── 5. VISUALISE ──────────────────────────────────────────────────────────────

def show_steps(img_gray, regions, silhouettes, view_names):
    n = len(regions)
    fig, axes = plt.subplots(2, n, figsize=(4 * n, 8))
    if n == 1:
        axes = axes.reshape(2, 1)
    for i, ((x, y, w, h), sil) in enumerate(zip(regions, silhouettes)):
        axes[0, i].imshow(img_gray[y:y+h, x:x+w], cmap='gray')
        axes[0, i].set_title(f'Region {i+1}: {view_names[i]}')
        axes[0, i].axis('off')
        axes[1, i].imshow(sil, cmap='gray')
        axes[1, i].set_title('Silhouette')
        axes[1, i].axis('off')
    plt.tight_layout()
    plt.show()


def show_wireframe(verts, faces, title='3D Wire Mesh', target_faces=80):
    mesh = trimesh.Trimesh(vertices=verts, faces=faces, process=True)

    # Aggressively decimate to a low-poly cardboard-model level mesh
    if len(mesh.faces) > target_faces:
        simple = mesh.simplify_quadric_decimation(face_count=target_faces)
    else:
        simple = mesh

    sv = np.array(simple.vertices)
    sf = np.array(simple.faces)
    print(f"  Display mesh: {len(sv)} verts, {len(sf)} faces")

    # Show every edge — clean and fully connected at this face count
    edge_set = set()
    for f in sf:
        for i in range(3):
            e = (min(f[i], f[(i+1) % 3]), max(f[i], f[(i+1) % 3]))
            edge_set.add(e)

    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')
    for a, b in edge_set:
        p, q = sv[a], sv[b]
        ax.plot([p[0], q[0]], [p[2], q[2]], [p[1], q[1]],
                'steelblue', lw=1.2)

    ax.set_title(title)
    ax.set_xlabel('X')
    ax.set_ylabel('Z (depth)')
    ax.set_zlabel('Y')
    ax.grid(True)
    plt.tight_layout()
    plt.show()


# ── 6. VIEW ASSIGNMENT ────────────────────────────────────────────────────────

DEFAULT_CYCLE = ['front', 'side', 'top']

def assign_views(regions, user_views, img_h):
    """
    If user provided --views, use those.
    Otherwise guess from layout:
      - Sort regions top→bottom, left→right
      - Assign front, side, top in that order
    """
    if user_views:
        views = list(user_views)
        while len(views) < len(regions):
            views.append(DEFAULT_CYCLE[len(views) % 3])
        return views[:len(regions)]

    # Auto: sort by row band then column
    return [DEFAULT_CYCLE[i % 3] for i in range(len(regions))]


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(
        description='Hand-sketch multi-view → 3D wire mesh (CPU-only)')
    ap.add_argument('image', help='Image file containing hand-drawn sketches')
    ap.add_argument('--views', nargs='+',
                    choices=list(VIEW_AXIS.keys()),
                    help='View name for each detected sketch region '
                         '(auto-assigned if omitted)')
    ap.add_argument('--resolution', type=int, default=64,
                    help='Voxel grid resolution (default 64)')
    ap.add_argument('--show-steps', action='store_true',
                    help='Show detected regions and silhouettes before mesh')
    ap.add_argument('--export', metavar='FILE',
                    help='Export mesh (e.g. output.obj / output.stl)')
    ap.add_argument('--faces', type=int, default=80,
                    help='Target face count for display mesh (default 80)')
    args = ap.parse_args()

    # Load
    img = cv2.imread(args.image)
    if img is None:
        sys.exit(f"Cannot read image: {args.image}")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    print(f"Loaded {args.image}  ({img.shape[1]}×{img.shape[0]})")

    # Step 1 — detect regions
    print("Detecting sketch regions …")
    regions = detect_sketch_regions(gray)
    if not regions:
        sys.exit("No sketch regions found. Is the background light and marks dark?")
    print(f"  Found {len(regions)} region(s)")

    views = assign_views(regions, args.views, img.shape[0])
    for i, (r, v) in enumerate(zip(regions, views)):
        print(f"  Region {i+1}: x={r[0]} y={r[1]} {r[2]}×{r[3]}  → view={v}")

    # Step 2 — silhouettes
    print("Extracting silhouettes …")
    silhouettes = []
    for i, (x, y, w, h) in enumerate(regions):
        sil = extract_silhouette(gray[y:y+h, x:x+w])
        pct = sil.sum() / sil.size * 100
        print(f"  Region {i+1} ({views[i]}): {pct:.1f}% filled")
        silhouettes.append(sil)

    if args.show_steps:
        show_steps(gray, regions, silhouettes, views)

    # Step 3 — visual hull
    R = args.resolution
    print(f"Computing visual hull at {R}³ …")
    grid = compute_visual_hull(silhouettes, views, R)
    occ = grid.sum()
    print(f"  Occupied voxels: {occ}/{grid.size} ({occ/grid.size*100:.1f}%)")
    if occ == 0:
        sys.exit("Visual hull is empty — check view assignments or silhouette quality.")

    # Step 4 — marching cubes
    print("Running marching cubes …")
    verts, faces = voxels_to_mesh(grid)
    print(f"  Mesh: {len(verts)} vertices, {len(faces)} faces")

    # Export
    if args.export:
        mesh = trimesh.Trimesh(vertices=verts, faces=faces, process=False)
        mesh.export(args.export)
        print(f"  Exported → {args.export}")

    # Display
    print("Displaying wire mesh (close window to exit) …")
    show_wireframe(verts, faces,
                   title=f'Sketch → 3D Wire Mesh  [{", ".join(views[:len(regions)])}]',
                   target_faces=args.faces)


if __name__ == '__main__':
    main()
