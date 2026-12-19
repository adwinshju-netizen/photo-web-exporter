"""Command line interface. Dry-run by default; --apply writes files."""
import argparse
from .core import PRESETS, plan_export, export_photo

def main(argv=None):
    p=argparse.ArgumentParser(prog="photo-web-exporter",
        description="Batch resize/compress photos for web & Instagram. Dry-run unless --apply.")
    p.add_argument("inputs",nargs="+",help="photo files or folders")
    p.add_argument("-o","--outdir",default="exported")
    p.add_argument("--preset",choices=sorted(PRESETS),default="instagram-portrait")
    p.add_argument("--quality",type=int,default=85)
    p.add_argument("--keep-exif",action="store_true",help="keep EXIF (default: strip for privacy)")
    p.add_argument("--allow-upscale",action="store_true")
    p.add_argument("--apply",action="store_true",help="actually write files (default is dry-run)")
    a=p.parse_args(argv)
    plan=plan_export(a.inputs,a.outdir,a.preset)
    if not plan: print("No photos found."); return 1
    for src,dst in plan:
        if a.apply:
            size=export_photo(src,dst,a.preset,a.quality,strip_exif=not a.keep_exif,
                              allow_upscale=a.allow_upscale)
            print(f"{src} -> {dst}  {size[0]}x{size[1]}")
        else:
            print(f"[dry-run] {src} -> {dst}")
    print(f"{len(plan)} photo(s) {'exported' if a.apply else 'planned. Re-run with --apply to write.'}")
    return 0
if __name__=="__main__": raise SystemExit(main())
