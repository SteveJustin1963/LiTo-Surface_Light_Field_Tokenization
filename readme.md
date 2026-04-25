https://machinelearning.apple.com/research/lito

**LiTo: Surface Light Field Tokenization** is Apple's latest machine learning research publication, featured on their Machine Learning Research site at [https://machinelearning.apple.com/research/lito](https://machinelearning.apple.com/research/lito). Released in March 2026, this work introduces a novel approach to 3D object reconstruction and generation, specifically designed to handle realistic **view-dependent appearance** effects—like specular highlights, reflections, and Fresnel effects—that most existing methods struggle with.

### Overview and Title
The page presents the research paper titled **LiTo: Surface Light Field Tokenization**. "LiTo" appears to be derived from the core idea of tokenizing surface light fields into latent representations. The research focuses on creating high-fidelity 3D models from limited input (especially a single image), preserving not just shape but also how an object's appearance changes based on viewing angle and lighting.

Authors:  
- Jen-Hao Rick Chang*  
- Xiaoming Zhao*  
- Dorian Chan  
- Oncel Tuzel  

(* indicates equal contribution)  
All from Apple.

The paper is set for presentation at **ICLR 2026** (International Conference on Learning Representations) and is available on arXiv: [arXiv:2603.11047](https://arxiv.org/abs/2603.11047).

### Core Abstract and Key Idea
The full abstract from the page summarizes the contribution:

> "We propose a 3D latent representation that jointly models object geometry and view-dependent appearance. Most prior works focus on either reconstructing 3D geometry or predicting view-independent diffuse appearance, and thus struggle to capture realistic view-dependent effects. Our approach leverages that RGB-depth images provide samples of a surface light field. By encoding random subsamples of this surface light field into a compact set of latent vectors, our model learns to represent both geometry and appearance within a unified 3D latent space. This representation reproduces view-dependent effects such as specular highlights and Fresnel reflections under complex lighting. We further train a latent flow matching model on this representation to learn its distribution conditioned on a single input image, enabling the generation of 3D objects with appearances consistent with the lighting and materials in the input. Experiments show that our approach achieves higher visual quality and better input fidelity than existing methods."

In plain terms:
- Traditional 3D reconstruction methods often separate geometry (shape) from appearance (texture/color), and they typically handle only diffuse (non-shiny) materials well.
- LiTo creates a **unified latent space** (a compressed mathematical representation) that captures **both** shape and how the surface looks from different angles (view-dependent effects).
- It treats RGB-depth data (color + distance from camera) as partial samples of the object's **surface light field**—the light rays leaving every point on the object's surface in every direction.
- Instead of using full dense data, LiTo encodes **random subsamples** (sparse points) of this light field into a small set of latent vectors. This forces the model to learn a compact, generalizable representation.
- The result: the model can render realistic shiny/reflective surfaces, highlights that move correctly as you change viewpoint, and consistent lighting/materials even from just one input photo.

### How LiTo Works (Method Highlights)
1. **Surface Light Field Sampling**  
   RGB-depth images naturally sample the surface light field (color + depth = position + view direction + radiance).

2. **Tokenization into Latents**  
   Random points on the surface are selected and encoded into a fixed-size set of latent vectors. This "tokenization" creates a compact 3D-aware code that encodes both geometry and appearance together.

3. **Unified 3D Latent Space**  
   The latents represent the object in a continuous 3D space, allowing view-consistent rendering of effects like:
   - Specular highlights (shiny spots)
   - Fresnel reflections (stronger reflections at grazing angles)
   - Complex material behaviors under varied lighting

4. **Latent Flow Matching for Generation**  
   A flow-matching model (a type of generative model similar to diffusion but often more efficient) is trained on these latents. It learns the distribution of valid object latents conditioned on a single input image, enabling it to generate or reconstruct full 3D assets that match the input's lighting and materials.

This is distinct from methods that rely on separate neural radiance fields (NeRFs), Gaussian splats, or mesh + texture pipelines, which often fail on specular or transparent objects.

### Results and Comparisons
The research claims superior performance in:
- Visual quality (more realistic renderings)
- Input fidelity (how well the output matches the single input image)
- Handling view-dependent effects

Comparisons are made to prior works (e.g., TRELLIS, a related 3D generation method). The associated project page ([https://apple.github.io/ml-lito](https://apple.github.io/ml-lito)) includes interactive side-by-side demos and reconstruction examples showing LiTo's advantages on shiny/metallic objects.

### Additional Resources
- **Project page** (with visuals and interactive comparisons): https://apple.github.io/ml-lito
- **Code**: Available on GitHub at https://github.com/apple/ml-lito
- **arXiv paper**: Full PDF and HTML versions for technical details

This work is particularly relevant for applications like AR/VR content creation, gaming, e-commerce (3D product views), and potentially future Apple features involving spatial computing or Vision Pro-like experiences. It represents Apple's ongoing push into generative 3D AI, building on their expertise in efficient, high-quality models.

For the most up-to-date details, check the original page or the project site, as the research is very recent (released just days before your query).


//

No, unfortunately you **cannot** upload or use your own image directly on the public LiTo project page right now.

The official interactive experience at **https://apple.github.io/ml-lito** is limited to pre-loaded examples. It features:
- Static side-by-side comparisons (e.g., conditioning/single input image vs. LiTo output vs. prior methods like TRELLIS vs. ground truth where available).
- Clickable thumbnails that launch browser-based interactive 3D Gaussian Splatting (3DGS) viewers for those specific demo objects.
- You can rotate, zoom, and compare view-dependent effects (shiny highlights, reflections, etc.) on those preset reconstructions/generations.

There is **no upload button**, custom image input field, "try your own" demo, Gradio-style interface, or online playground for processing personal photos. Apple has not released any public web-based tool for that (as of March 2026).

### How to try it with your own image (local setup)
If you're comfortable with some technical setup, you **can** run LiTo locally using your own images, since the code is fully open-sourced:

1. Go to the GitHub repo: **https://github.com/apple/ml-lito**
2. Clone the repository (e.g., `git clone https://github.com/apple/ml-lito.git`)
3. Follow the README/setup instructions — it likely includes:
   - Installing dependencies (PyTorch, etc.)
   - Downloading pre-trained models/checkpoints (if provided)
   - Running inference scripts for single-image reconstruction or generation

   Most Apple ML research repos include demo/inference code that accepts custom inputs (often a single RGB image, sometimes with optional depth or multi-view if available). The paper explicitly describes the model working from a **single input image** for conditioning, so the code should support feeding your own photo (e.g., via command-line args like `--input path/to/your/image.jpg` or similar).

   Note: You'll need a decent GPU (e.g., NVIDIA with CUDA) for reasonable speed, as 3D latent models like this are compute-heavy. It may require RGB-only input or RGB + estimated depth (common in these pipelines).

If the README has a quick demo script or notebook for single-image runs, that's your easiest path to testing personal images.

### Alternatives / Future possibilities
- No Hugging Face Space, Replicate demo, or third-party online version has popped up yet (it's a very recent release from March 2026).
- Keep an eye on the project page or GitHub for updates—Apple sometimes adds lightweight web demos later, or the community might wrap it in Gradio/Streamlit for easier sharing.
- Similar open 3D-from-single-image tools (e.g., InstantMesh, TripoSR, or TRELLIS if you want comparisons) often have quick online demos where you can upload your photo right away.

If you run into setup issues or want help checking the latest README details, let me know—I can dig deeper! For now, stick to the interactive examples on the project page to get a feel for what LiTo can do.

//

No, unfortunately you **cannot** realistically run the full LiTo model to generate a high-quality 3D output (let alone a wire mesh version) without a GPU on current hardware setups.

Here's a clear breakdown of why, and what limited alternatives exist:

### Why LiTo requires a GPU (and can't easily run on CPU)
- LiTo is a modern generative 3D model using **PyTorch** (almost certainly), with components like:
  - A transformer-based or DiT-style flow-matching generator in latent space
  - Decoders for 3D Gaussians, meshes, radiance fields, etc.
  - Heavy operations: attention, sampling, rendering supervision, latent flow matching
- These are extremely compute-intensive — even inference (running on one image) typically needs 8–24 GB VRAM and takes minutes per object on a good GPU.
- The official GitHub repo (https://github.com/apple/ml-lito) does **not** mention CPU-only support, lightweight modes, or no-GPU inference. Apple ML research code rarely includes CPU fallbacks for heavy generative models like this.
- No community reports or forks (as of mid-March 2026) show successful CPU runs — it's simply too slow/unusable (hours or days per generation, or out-of-memory crashes even on high-end CPUs).
- Apple Silicon (M-series) has excellent unified memory and Metal acceleration, but LiTo isn't using MLX framework (which can run better on Apple CPU/GPU/Neural Engine) — it's standard PyTorch, so on non-Apple machines it's CUDA-only, and on Macs it might partially use MPS (Metal), but still GPU-dependent.

### About generating a "wire mesh" output
Good news: The model **does support mesh output** natively (not just Gaussians).
- From the arXiv paper (arXiv:2603.11047), LiTo includes a dedicated **mesh decoder** that produces explicit meshes (likely triangle meshes with vertices/faces).
- It trains this decoder with losses on mask, vertex positions, normals, SDF regularization, etc.
- So in principle, the code can output .obj-style meshes (vertices + faces), which you can then visualize as wireframe (just render edges instead of filled faces) in tools like MeshLab, Blender, or online viewers.

But this still requires running the full model → GPU needed.

### Can we write custom code to do "something similar" without GPU?
We can write **very simplified code** that approximates parts of the idea (e.g., single-image to basic 3D wire mesh), but it won't match LiTo's quality, view-dependent shine/reflections, or realism. Here's what is feasible on CPU (no deep learning required):

1. **Classic photogrammetry-style approach** (CPU-friendly, but needs multiple views ideally):
   - Use OpenCV + COLMAP to estimate sparse point cloud → Delaunay triangulation → wire mesh.
   - Single image → poor results (you'd need depth estimation first, e.g., MiDaS).

2. **Modern CPU-runnable single-image-to-mesh** (still approximate):
   - Use **instant-mesh** or **triposr** lightweight versions (some have CPU modes via ONNX or tiny models).
   - Or older methods like Pixel2Mesh / DISN (but quality is much lower than LiTo).

3. **Pure rule-based / geometry-from-silhouette** (very basic wire mesh, CPU-only):
   - If your input is a clean segmented object on white background, you can do visual hull / space carving to get a rough convex hull mesh, then wireframe it.

Example super-simple Python snippet (using libraries you can install on CPU):

```python
# pip install opencv-python numpy trimesh pillow requests
import cv2
import numpy as np
import trimesh
from PIL import Image
import requests
from io import BytesIO

# Load your image (replace with local path or URL)
url = "https://example.com/your-object.jpg"  # ← your image
response = requests.get(url)
img = Image.open(BytesIO(response.content))
img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

# Very naive: assume segmented foreground, get silhouette
gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
_, mask = cv2.threshold(gray, 30, 255, cv2.THRESH_BINARY)
contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

# Rough 2D convex hull → extrude to fake 3D wire cube (placeholder)
if contours:
    hull = cv2.convexHull(contours[0])
    points_2d = hull[:, 0, :].astype(float)
    
    # Fake extrusion to 3D (just for demo – not real shape)
    z_depth = 50
    points_3d = np.hstack([points_2d, np.zeros((len(points_2d), 1))])
    points_3d_back = np.hstack([points_2d, np.full((len(points_2d), 1), z_depth)])
    verts = np.vstack([points_3d, points_3d_back])
    
    # Dummy faces for a simple prism (not accurate)
    n = len(points_2d)
    faces = []
    for i in range(n):
        faces.append([i, (i+1)%n, (i+1)%n + n])
        faces.append([i, (i+1)%n + n, i + n])
    # Add front/back caps if wanted...

    mesh = trimesh.Trimesh(vertices=verts, faces=faces)
    mesh.show()               # Opens wireframe viewer
    mesh.export("fake_wire.obj")  # Save as .obj (open in MeshLab/Blender → wireframe mode)
```

This is toy-level — no real 3D shape understanding, no shine/reflections. To get closer to LiTo without GPU, you'd need a much lighter neural model (e.g. quantized ONNX version if someone ports it), but none exists yet for LiTo.

### Bottom line
- Full LiTo with mesh/wire output → **needs GPU** (best on NVIDIA or Apple Silicon with MPS).
- No public CPU-only version or wire-mesh-only lightweight fork exists yet.
- For true no-GPU wire mesh from image, use older/non-DL tools or very basic code like above — but expect low quality compared to LiTo's impressive results.

If you have access to any GPU (even cloud like Colab free tier, though slow), I can help guide you through running the official repo with your image. Let me know your setup!

//
**InstantMesh** (from Tencent ARC, released in 2024) is one of the leading open-source models for generating high-quality 3D meshes directly from a **single input image**. It produces textured .obj or .glb files with decent geometry and appearance in roughly 10–30 seconds on good hardware. It's feed-forward (no per-object optimization), using a multi-view diffusion model + sparse-view large reconstruction model (based on LRM architecture), and it outputs explicit meshes (not just point clouds or Gaussians).

Official repo: https://github.com/TencentARC/InstantMesh  
Demo (upload your image): https://huggingface.co/spaces/TencentARC/InstantMesh (very easy—no install needed, browser-based, generates mesh you can download).

### Can you run InstantMesh on CPU for mesh generation?
Unfortunately, **no practical CPU-only inference** exists for good results:
- The model relies heavily on PyTorch with transformer/diffusion components (multi-view generation + sparse reconstruction).
- Inference requires significant compute for the diffusion steps and transformer forward passes → even on high-end CPUs, it would be extremely slow (hours per image instead of seconds) or crash due to memory limits.
- Official repo and most forks (e.g., ComfyUI integration, Jupyter notebooks) assume GPU (CUDA or MPS on Apple Silicon). No official CPU mode, ONNX export, or quantized CPU-optimized version is provided.
- Community attempts (e.g., Colab notebooks, Kaggle) all push for GPU runtime; CPU runs fail or time out.
- Some snippets show `.cpu()` calls for loading checkpoints, but the heavy lifting (U-Net, transformer) stays GPU-bound in practice.

If you have **any GPU access** (even modest like GTX 1660 / RTX 3060 / Apple M1+ with MPS), it runs fine locally or via free Colab/Kaggle with GPU enabled. The Hugging Face Space above uses cloud GPUs, so you can try your own images there without local hardware.

### Best ways to explore InstantMesh right now (CPU-friendly options)
1. **Easiest: Use the public Hugging Face demo**  
   - Go to: https://huggingface.co/spaces/TencentARC/InstantMesh  
   - Upload any single image (object on neutral background works best; it has auto-background removal option).  
   - Adjust seed if you want variations.  
   - It generates a downloadable 3D mesh (.obj or .glb) with textures.  
   - View in browser (via built-in 3D viewer) or open in Blender/MeshLab/FreeCAD to see wireframe (just toggle to wireframe mode).  
   - Fully CPU-free for you — everything runs on their servers.

2. **If you want local but still no strong GPU**  
   - Use free cloud notebooks with GPU (instant but temporary):  
     - Search "InstantMesh Colab" or try forks like https://github.com/camenduru/InstantMesh-jupyter (open in Colab, switch to GPU runtime).  
     - Kaggle notebooks (e.g., search "InstantMesh Kaggle") often have one-click setups with GPU.  
   - These let you upload your image and download meshes without owning hardware.

3. **Pure CPU alternatives for single-image-to-mesh (lower quality but runnable locally without GPU)**  
   If you insist on no GPU/cloud at all, InstantMesh-like quality isn't feasible on CPU yet, but here are lighter/older options that output meshes and run entirely on CPU:
   - **Pixel2Mesh** or **DISN** (older neural methods) — some PyTorch implementations can force CPU, but quality is dated.
   - **MiDaS depth estimation + simple extrusion/meshing** (pure OpenCV/NumPy): Estimate depth map → point cloud → Poisson reconstruction or ball-pivoting for mesh. Slow but CPU-only.
   - **COLMAP + single-image hacks** (if you fake multi-view via rotation assumptions) — but needs clever scripting.
   - **TripoSR** (Stability AI, similar to InstantMesh) — has some lighter modes, but still GPU-preferred; check if any CPU fork exists.

   For a very basic CPU demo (as in our earlier toy code), you can extend that with MiDaS for better depth:

   ```python
   # pip install torch torchvision timm opencv-python trimesh numpy pillow requests
   # (MiDaS runs on CPU if no GPU)

   import cv2
   import numpy as np
   import torch
   import trimesh
   from PIL import Image
   import requests
   from io import BytesIO

   # Load MiDaS (small model for CPU speed)
   midas = torch.hub.load("intel-isl/MiDaS", "MiDaS_small")
   midas.eval()  # .to('cpu') implicit

   # Your image URL or local path
   url = "https://example.com/your-object.jpg"
   response = requests.get(url)
   img = Image.open(BytesIO(response.content))
   img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

   # Preprocess for MiDaS
   input_batch = torch.from_numpy(np.array(img)).float().permute(2,0,1).unsqueeze(0)

   with torch.no_grad():
       prediction = midas(input_batch)
       prediction = torch.nn.functional.interpolate(
           prediction.unsqueeze(1),
           size=img.size[::-1],
           mode="bicubic",
           align_corners=False,
       ).squeeze()

   depth = prediction.cpu().numpy()

   # Normalize depth, create point cloud (very rough)
   h, w = depth.shape
   fx, fy = w/2, h/2  # fake intrinsics
   x, y = np.meshgrid(np.arange(w), np.arange(h))
   z = depth / depth.max() * 100  # scale arbitrarily
   points = np.stack([(x - w/2)/fx * z, (y - h/2)/fy * z, z], axis=-1).reshape(-1,3)

   # Simple mesh via ball pivoting or just export points as .ply (view as wire in MeshLab)
   cloud = trimesh.points.PointCloud(points)
   cloud.export("rough_points.ply")  # Open in MeshLab → remesh to wire mesh

   # For actual mesh: use open3d or similar if installed, but keep CPU
   ```

   This is still toy-level — far from InstantMesh's quality (no good geometry/texture understanding).

### Recommendation
- For real mesh output from your own images → use the **Hugging Face InstantMesh demo** first (free, instant, no setup).
- If you like the results and have occasional GPU access → clone the GitHub repo and run locally.
- Pure CPU high-quality single-image-to-mesh isn't mature yet in 2026 — models like InstantMesh/LiTo are designed around GPU acceleration.

Let me know if you want setup help for Colab/Kaggle, or links to try similar tools like TripoSR/Unique3D (also have online demos)!

//

