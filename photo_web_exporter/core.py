"""Resize/compress photos with social-media presets.

Uses Pillow when available. Planning (dry-run) works without it.
Originals are never modified; exports are new files.
"""
from __future__ import annotations
from pathlib import Path

# name -> (width, height, mode)  mode: "crop" exact size, "fit" long-edge limit
PRESETS = {
    "instagram-portrait": (1080, 1350, "crop"),
    "instagram-square":   (1080, 1080, "crop"),
    "instagram-landscape":(1080, 566,  "crop"),
    "web":                (1920, 1920, "fit"),
    "web-small":          (1200, 1200, "fit"),
    "thumbnail":          (800, 800,   "fit"),
}
EXTS = {".jpg",".jpeg",".png",".webp"}

def target_size(w,h,preset,allow_upscale=False):
    """Output (width,height) for a source size under a preset."""
    pw,ph,mode = PRESETS[preset]
    if mode=="crop":
        return (pw,ph) if (allow_upscale or (w>=pw and h>=ph)) else (w,h)
    scale=min(pw/w,ph/h)
    if scale>=1 and not allow_upscale: return (w,h)
    return (max(1,round(w*scale)),max(1,round(h*scale)))

def collect(inputs):
    files=[]
    for item in inputs:
        p=Path(item)
        if p.is_dir(): files += sorted(f for f in p.rglob("*") if f.suffix.lower() in EXTS)
        elif p.suffix.lower() in EXTS: files.append(p)
    return files

def plan_export(inputs, outdir, preset="instagram-portrait"):
    """Dry-run plan: list of (source, destination) without touching disk."""
    out=Path(outdir)
    return [(f, out/f"{f.stem}-{preset}.jpg") for f in collect(inputs)]

def export_photo(src, dst, preset="instagram-portrait", quality=85,
                 strip_exif=True, allow_upscale=False):
    """Export one photo. Returns (width,height) of the result."""
    try:
        from PIL import Image, ImageOps
    except ImportError as e:
        raise RuntimeError("Pillow is required to export: pip install Pillow") from e
    pw,ph,mode = PRESETS[preset]
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)  # honour camera rotation first
        if mode=="crop" and (allow_upscale or (im.width>=pw and im.height>=ph)):
            im = ImageOps.fit(im,(pw,ph),Image.LANCZOS)
        else:
            tw,th = target_size(im.width,im.height,preset,allow_upscale)
            if (tw,th)!=(im.width,im.height): im = im.resize((tw,th),Image.LANCZOS)
        if im.mode not in ("RGB","L"): im = im.convert("RGB")
        dst=Path(dst); dst.parent.mkdir(parents=True,exist_ok=True)
        save_kw={"quality":quality,"optimize":True}
        if not strip_exif:
            exif=im.info.get("exif")
            if exif: save_kw["exif"]=exif
        im.save(dst,"JPEG",**save_kw)
        return im.size
