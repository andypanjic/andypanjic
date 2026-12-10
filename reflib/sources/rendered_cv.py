"""Visuals we render ourselves because no open-licensed originals exist: point-cloud registration (before/after ICP) and
as-built-vs-design deviation heatmaps. Inputs are public-domain / CC0 geometry already in the library (USGS lidar nodes,
Khronos/Poly Haven meshes); outputs are PNG + the perturbed PLY, released CC0 by us. Uses trimesh + numpy (+ Open3D if installed)."""
from __future__ import annotations
import io, logging
import numpy as np
from ..items import Candidate

SOURCE = "rendered_cv"
DOMAINS = ["cv"]
log = logging.getLogger("reflib.rendered")
RNG = np.random.default_rng(7)


def _icp(src, dst, iters=30):
    """Tiny point-to-point ICP with a KD-tree (scipy) for the illustration."""
    from scipy.spatial import cKDTree
    tree = cKDTree(dst); cur = src.copy(); T = np.eye(4)
    for _ in range(iters):
        d, idx = tree.query(cur); m = dst[idx]
        cs, cm = cur.mean(0), m.mean(0)
        H = (cur - cs).T @ (m - cm); U, _, Vt = np.linalg.svd(H); R = Vt.T @ U.T
        if np.linalg.det(R) < 0: Vt[-1] *= -1; R = Vt.T @ U.T
        t = cm - R @ cs; cur = (R @ cur.T).T + t
        Ti = np.eye(4); Ti[:3, :3] = R; Ti[:3, 3] = t; T = Ti @ T
    return cur, T, d


def _fig(panels, titles, px=1200):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(len(panels) * 4, 4), dpi=px / (len(panels) * 4))
    for i, (pts, cols, cmap) in enumerate(panels):
        ax = fig.add_subplot(1, len(panels), i + 1, projection="3d")
        sc = ax.scatter(pts[:, 0], pts[:, 1], pts[:, 2], c=cols, s=0.4, cmap=cmap, linewidths=0)
        if cmap: fig.colorbar(sc, ax=ax, shrink=0.5, pad=0.02, label="distance (m)")
        lo, hi = pts.min(0), pts.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2
        ax.set_xlim(c[0]-r, c[0]+r); ax.set_ylim(c[1]-r, c[1]+r); ax.set_zlim(c[2]-r, c[2]+r); ax.view_init(30, -60); ax.set_axis_off(); ax.set_title(titles[i], fontsize=9)
    fig.subplots_adjust(0, 0, 1, 0.92, 0.02); b = io.BytesIO(); fig.savefig(b, format="png"); plt.close(fig); return b.getvalue()


def _load_points(ctx, max_pts=60000):
    """Prefer a lidar LAZ already collected; else sample a collected mesh; else a synthetic building."""
    import trimesh
    for it in ctx.manifest.items:
        if it.format in ("laz", "las") and it.path:
            import laspy
            with laspy.open(str(ctx.out / it.path)) as f: p = f.read()
            xyz = np.vstack([p.x, p.y, p.z]).T
            if len(xyz) > max_pts: xyz = xyz[RNG.choice(len(xyz), max_pts, replace=False)]
            return xyz - xyz.mean(0), it
    for it in ctx.manifest.items:
        if it.format in ("glb", "gltf", "obj", "ply") and it.path:
            try:
                m = trimesh.load(str(ctx.out / it.path), force="mesh"); xyz, _ = trimesh.sample.sample_surface(m, max_pts)
                return np.asarray(xyz) - np.asarray(xyz).mean(0), it
            except Exception:  # noqa: BLE001
                continue
    # synthetic L-shaped building shell
    box = trimesh.creation.box((20, 12, 9)); box2 = trimesh.creation.box((10, 10, 6)); box2.apply_translation((12, 8, -1.5))
    xyz, _ = trimesh.sample.sample_surface(trimesh.util.concatenate([box, box2]), max_pts)
    return np.asarray(xyz), None


def collect(ctx):
    if ctx.remaining("cv") <= 0:
        return
    design, basis = _load_points(ctx)
    base_note = f"Geometry: {basis.title} ({basis.license})." if basis else "Geometry: synthetic L-shaped building shell."
    src_url = basis.source_url if basis else "https://github.com/andypanjic/andypanjic/blob/main/reflib/sources/rendered_cv.py"
    scale = (design.max(0) - design.min(0)).max()
    # 1) registration: rigid offset + noise, then ICP
    ang = np.deg2rad(12); R = np.array([[np.cos(ang), -np.sin(ang), 0], [np.sin(ang), np.cos(ang), 0], [0, 0, 1]])
    scan = (R @ design.T).T + np.array([0.08, -0.05, 0.03]) * scale + RNG.normal(0, 0.002 * scale, design.shape)
    aligned, T, resid = _icp(scan[::2], design)
    png = _fig([(np.vstack([design, scan]), np.r_[np.zeros(len(design)), np.ones(len(scan))], "coolwarm"),
                (np.vstack([design, aligned]), np.r_[np.zeros(len(design)), np.ones(len(aligned))], "coolwarm"),
                (aligned, resid, "viridis")],
               ["1. design (blue) vs scan (red)", "2. after ICP alignment", "3. residual distance per point"])
    yield Candidate(title="Point cloud registration: before / after ICP / residuals", domain="cv", subtype="point-cloud-registration", source_name="reflib (rendered)",
                    source_url=src_url + "#registration", license="CC0-1.0", author="reflib render pipeline", data=png, format="png", pattern="overlay", scale="building",
                    applies_to=["reality capture", "deviation detection"], notes="Three-panel registration storyboard rendered from open geometry. " + base_note,
                    attribution_text="Rendered by reflib from open geometry; CC0. " + base_note)
    # 2) deviation heatmap: as-built = design with a local bulge + settlement; colour = signed distance to design
    from scipy.spatial import cKDTree
    asbuilt = design.copy(); c = design[RNG.integers(len(design))]; r = 0.18 * scale
    w = np.exp(-np.sum((asbuilt - c) ** 2, 1) / (2 * (r / 2) ** 2)); asbuilt += (w * 0.015 * scale)[:, None] * np.array([0, 0, 1])
    asbuilt[:, 2] -= 0.004 * scale * (asbuilt[:, 0] - asbuilt[:, 0].min()) / scale
    d, _ = cKDTree(design).query(asbuilt); sign = np.sign(asbuilt[:, 2] - design[:, 2] + 1e-9); dev = d * sign
    png2 = _fig([(design, "#8899aa", None), (asbuilt, dev, "RdBu_r")], ["design model (sampled)", "as-built deviation from design (signed, m)"])
    yield Candidate(title="Deviation heatmap: as-built vs design (signed distance)", domain="cv", subtype="deviation-heatmap", source_name="reflib (rendered)",
                    source_url=src_url + "#deviation-3d", license="CC0-1.0", author="reflib render pipeline", data=png2, format="png", pattern="heatmap", scale="building",
                    applies_to=["deviation detection", "reality capture"], notes="Scan-to-BIM style deviation colouring (diverging red/blue, zero = on design). " + base_note,
                    attribution_text="Rendered by reflib from open geometry; CC0. " + base_note)
    # 3) plan-view deviation (top-down) as a 2D heatmap: the format most QA reports use
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(5, 4), dpi=240); ax = fig.add_subplot(111)
    h = ax.hexbin(asbuilt[:, 0], asbuilt[:, 1], C=dev, gridsize=45, cmap="RdBu_r", vmin=-abs(dev).max(), vmax=abs(dev).max())
    fig.colorbar(h, label="deviation (m)"); ax.set_aspect("equal"); ax.set_axis_off(); ax.set_title("Plan-view deviation (hex-binned)", fontsize=9)
    b = io.BytesIO(); fig.savefig(b, format="png", bbox_inches="tight"); plt.close(fig)
    yield Candidate(title="Deviation heatmap: plan view, hex-binned", domain="cv", subtype="deviation-heatmap", source_name="reflib (rendered)", source_url=src_url + "#deviation-plan",
                    license="CC0-1.0", author="reflib render pipeline", data=b.getvalue(), format="png", pattern="heatmap", scale="building",
                    applies_to=["deviation detection"], notes="2D QA-report style: top-down hex bins coloured by signed deviation. " + base_note,
                    attribution_text="Rendered by reflib; CC0. " + base_note)
