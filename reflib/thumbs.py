"""400px PNG thumbnails for every item. Source preview first; otherwise render by format."""
from __future__ import annotations
import io
import json
import logging
import subprocess
from pathlib import Path

from PIL import Image

log = logging.getLogger("reflib.thumbs")
RASTER = {"png", "jpg", "jpeg", "gif", "tif", "tiff", "webp", "bmp"}
MESH = {"glb", "gltf", "obj", "stl", "off", "3mf", "dae"}
POINTS = {"las", "laz", "pcd", "xyz", "pts"}
DIAGRAM = {"bpmn", "mmd", "drawio", "excalidraw", "excalidrawlib"}


class CannotRender(Exception):
    pass


def _fit(img: Image.Image, px: int) -> Image.Image:
    img = img.convert("RGBA")
    img.thumbnail((px, px), Image.LANCZOS)
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    bg.alpha_composite(img)
    return bg.convert("RGB")


def from_bytes(b: bytes, px: int) -> Image.Image:
    return _fit(Image.open(io.BytesIO(b)), px)


def from_svg(path: Path, px: int) -> Image.Image:
    import cairosvg
    png = cairosvg.svg2png(url=str(path), output_width=px * 2)
    return from_bytes(png, px)


def from_pdf(path: Path, px: int, page: int = 0) -> Image.Image:
    import fitz  # PyMuPDF
    doc = fitz.open(str(path))
    pg = doc[min(page, len(doc) - 1)]
    zoom = (px * 2) / max(pg.rect.width, pg.rect.height)
    pix = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    return from_bytes(pix.tobytes("png"), px)


def _mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def from_mesh(path: Path, px: int) -> Image.Image:
    """Matplotlib wire/face render via trimesh (no GPU needed). Good enough for a thumbnail."""
    import numpy as np
    import trimesh
    scene = trimesh.load(str(path), force="scene")
    mesh = scene.to_geometry() if hasattr(scene, "to_geometry") else trimesh.util.concatenate(tuple(scene.geometry.values()))
    if isinstance(mesh, trimesh.PointCloud) or not hasattr(mesh, "faces") or len(mesh.faces) == 0:
        return from_points_array(np.asarray(mesh.vertices), px)
    if len(mesh.faces) > 60000:
        mesh = mesh.simplify_quadric_decimation(60000) if hasattr(mesh, "simplify_quadric_decimation") else mesh
    v, f = mesh.vertices, mesh.faces
    plt = _mpl()
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(4, 4), dpi=px / 4)
    ax = fig.add_subplot(111, projection="3d")
    tri = v[f]
    normals = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = normals / np.where(n == 0, 1, n)
    light = np.array([0.4, -0.6, 0.7]); light /= np.linalg.norm(light)
    shade = 0.35 + 0.65 * np.clip(normals @ light, 0, 1)
    colors = np.stack([shade * 0.78, shade * 0.80, shade * 0.85, np.ones_like(shade)], axis=1)
    coll = Poly3DCollection(tri, facecolors=colors, edgecolors="none")
    ax.add_collection3d(coll)
    lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2 or 1
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.view_init(elev=25, azim=-60); ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1)
    buf = io.BytesIO(); fig.savefig(buf, format="png"); plt.close(fig)
    return from_bytes(buf.getvalue(), px)


def from_points_array(xyz, px: int, colors=None, max_pts: int = 150_000) -> Image.Image:
    import numpy as np
    xyz = np.asarray(xyz, dtype=float)
    if len(xyz) == 0:
        raise CannotRender("empty point set")
    if len(xyz) > max_pts:
        idx = np.random.default_rng(0).choice(len(xyz), max_pts, replace=False)
        xyz = xyz[idx]; colors = None if colors is None else np.asarray(colors)[idx]
    plt = _mpl()
    fig = plt.figure(figsize=(4, 4), dpi=px / 4)
    ax = fig.add_subplot(111, projection="3d")
    c = colors if colors is not None else xyz[:, 2]
    ax.scatter(xyz[:, 0], xyz[:, 1], xyz[:, 2], c=c, s=0.3, cmap=None if colors is not None else "viridis", linewidths=0)
    lo, hi = xyz.min(0), xyz.max(0); ctr = (lo + hi) / 2; r = (hi - lo).max() / 2 or 1
    ax.set_xlim(ctr[0] - r, ctr[0] + r); ax.set_ylim(ctr[1] - r, ctr[1] + r); ax.set_zlim(ctr[2] - r, ctr[2] + r)
    ax.view_init(elev=35, azim=-60); ax.set_axis_off(); fig.subplots_adjust(0, 0, 1, 1)
    buf = io.BytesIO(); fig.savefig(buf, format="png"); plt.close(fig)
    return from_bytes(buf.getvalue(), px)


def from_pointcloud(path: Path, px: int) -> Image.Image:
    import numpy as np
    ext = path.suffix.lower().lstrip(".")
    if ext in ("las", "laz"):
        import laspy
        with laspy.open(str(path)) as f:
            pts = f.read()
        xyz = np.vstack([pts.x, pts.y, pts.z]).T
        colors = None
        if all(hasattr(pts, k) for k in ("red", "green", "blue")):
            rgb = np.vstack([pts.red, pts.green, pts.blue]).T.astype(float)
            if rgb.max() > 0:
                colors = rgb / (65535.0 if rgb.max() > 255 else 255.0)
        return from_points_array(xyz, px, colors)
    if ext == "ply":
        import trimesh
        m = trimesh.load(str(path))
        if hasattr(m, "faces") and len(m.faces):
            return from_mesh(path, px)
        cols = getattr(m, "colors", None)
        cols = np.asarray(cols)[:, :3] / 255.0 if cols is not None and len(cols) else None
        return from_points_array(np.asarray(m.vertices), px, cols)
    import numpy as np
    arr = np.loadtxt(str(path), usecols=(0, 1, 2), max_rows=400_000)
    return from_points_array(arr, px)


def from_geojson(path: Path, px: int) -> Image.Image:
    plt = _mpl()
    gj = json.loads(path.read_text())
    feats = gj.get("features", [gj]) if gj.get("type") != "FeatureCollection" else gj["features"]
    fig = plt.figure(figsize=(4, 4), dpi=px / 4); ax = fig.add_subplot(111)

    def draw(geom, kind):
        t = geom["type"]; cs = geom["coordinates"]
        if t == "Point": ax.plot(cs[0], cs[1], "o", ms=2, color="#c0392b")
        elif t == "MultiPoint": [draw({"type": "Point", "coordinates": c}, kind) for c in cs]
        elif t == "LineString": ax.plot([p[0] for p in cs], [p[1] for p in cs], lw=0.8, color="#2c3e50")
        elif t == "MultiLineString": [draw({"type": "LineString", "coordinates": c}, kind) for c in cs]
        elif t == "Polygon":
            ring = cs[0]; ax.fill([p[0] for p in ring], [p[1] for p in ring], fc="#aab7c4", ec="#2c3e50", lw=0.5, alpha=0.9)
        elif t == "MultiPolygon": [draw({"type": "Polygon", "coordinates": c}, kind) for c in cs]
        elif t == "GeometryCollection": [draw(g, kind) for g in geom["geometries"]]

    for f in feats:
        g = f.get("geometry") if "geometry" in f else f
        if g: draw(g, f.get("properties", {}))
    ax.set_aspect("equal"); ax.set_axis_off(); fig.subplots_adjust(0.02, 0.02, 0.98, 0.98)
    buf = io.BytesIO(); fig.savefig(buf, format="png"); plt.close(fig)
    return from_bytes(buf.getvalue(), px)


def from_diagram(path: Path, px: int) -> Image.Image:
    """Headless render via Node + Playwright (see reflib/render/render_diagram.mjs)."""
    script = Path(__file__).parent / "render" / "render_diagram.mjs"
    out = path.with_suffix(path.suffix + ".render.png")
    r = subprocess.run(["node", str(script), str(path), str(out), str(px * 2)], capture_output=True, text=True, timeout=180)
    if r.returncode != 0 or not out.exists():
        raise CannotRender(f"diagram render failed: {r.stderr[-400:]}")
    img = from_bytes(out.read_bytes(), px)
    out.unlink(missing_ok=True)
    return img


def render(path: Path, px: int) -> Image.Image:
    ext = path.suffix.lower().lstrip(".")
    if ext in RASTER: return from_bytes(path.read_bytes(), px)
    if ext == "svg": return from_svg(path, px)
    if ext == "pdf": return from_pdf(path, px)
    if ext in MESH: return from_mesh(path, px)
    if ext in POINTS or ext == "ply": return from_pointcloud(path, px)
    if ext in ("geojson", "json"): return from_geojson(path, px)
    if ext in DIAGRAM: return from_diagram(path, px)
    if ext == "ifc": return from_ifc(path, px)
    raise CannotRender(f"no renderer for .{ext}")


def from_ifc(path: Path, px: int) -> Image.Image:
    """IFC -> mesh via ifcopenshell if installed; otherwise CannotRender (source preview is used instead)."""
    try:
        import ifcopenshell, ifcopenshell.geom  # noqa
    except ImportError as e:
        raise CannotRender("ifcopenshell not installed") from e
    import numpy as np, trimesh
    f = ifcopenshell.open(str(path))
    s = ifcopenshell.geom.settings(); s.set(s.USE_WORLD_COORDS, True)
    meshes = []
    for prod in f.by_type("IfcProduct"):
        if not prod.Representation or prod.is_a("IfcOpeningElement"): continue
        try:
            sh = ifcopenshell.geom.create_shape(s, prod)
        except Exception:
            continue
        v = np.array(sh.geometry.verts).reshape(-1, 3); fc = np.array(sh.geometry.faces).reshape(-1, 3)
        if len(fc): meshes.append(trimesh.Trimesh(v, fc, process=False))
    if not meshes: raise CannotRender("no geometry in IFC")
    tmp = path.with_suffix(".tmp.glb"); trimesh.util.concatenate(meshes).export(str(tmp))
    try: return from_mesh(tmp, px)
    finally: tmp.unlink(missing_ok=True)


def make_thumb(file_path: Path | None, preview: bytes | None, dest: Path, px: int) -> bool:
    """Write dest PNG. Prefer the source preview bytes; fall back to rendering the file. False if impossible."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        if preview:
            from_bytes(preview, px).save(dest, "PNG", optimize=True); return True
        if file_path and file_path.exists():
            render(file_path, px).save(dest, "PNG", optimize=True); return True
    except Exception as e:  # noqa: BLE001
        log.warning("thumb failed for %s: %s", file_path or dest, e)
    return False
