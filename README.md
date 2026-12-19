# photo-web-exporter

Batch-resize and compress photos for **Instagram and the web** — exact social
presets, EXIF stripped for privacy, originals never touched. Dry-run by default.

## Presets

| Preset | Size | Behaviour |
|---|---|---|
| `instagram-portrait` | 1080×1350 | centre-crop (best feed size) |
| `instagram-square` | 1080×1080 | centre-crop |
| `instagram-landscape` | 1080×566 | centre-crop |
| `web` | 1920 long edge | keep ratio, never upscale |
| `web-small` | 1200 long edge | keep ratio |
| `thumbnail` | 800 long edge | keep ratio |

Camera rotation (EXIF orientation) is honoured before resizing, so portrait
phone photos do not come out sideways. EXIF/GPS is **stripped by default** —
use `--keep-exif` only when you really want metadata in the export.

## Install

```bash
git clone https://github.com/adwinshju-netizen/photo-web-exporter.git
cd photo-web-exporter
pip install Pillow   # only dependency; dry-run planning works without it
```

## Usage

```bash
# see the plan first (writes nothing)
python3 -m photo_web_exporter ~/Pictures/wedding --preset instagram-portrait

# actually export
python3 -m photo_web_exporter ~/Pictures/wedding --preset instagram-portrait --apply -o exported

# website versions at quality 80
python3 -m photo_web_exporter photo1.jpg photo2.jpg --preset web --quality 80 --apply
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Licence

MIT
