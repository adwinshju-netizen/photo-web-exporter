import tempfile, unittest
from pathlib import Path
from PIL import Image
from photo_web_exporter.core import PRESETS, target_size, plan_export, export_photo

class T(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.dir=Path(self.tmp.name)
        self.src=self.dir/"IMG_0001.jpg"
        Image.new("RGB",(2400,1600),(120,80,40)).save(self.src,quality=95)
    def tearDown(self): self.tmp.cleanup()
    def test_presets_exist(self):
        self.assertEqual(PRESETS["instagram-portrait"][:2],(1080,1350))
        self.assertEqual(PRESETS["instagram-square"][:2],(1080,1080))
    def test_fit_long_edge(self): self.assertEqual(target_size(2400,1600,"web"),(1920,1280))
    def test_no_upscale_fit(self): self.assertEqual(target_size(800,600,"web"),(800,600))
    def test_crop_export_exact(self):
        dst=self.dir/"out.jpg"; self.assertEqual(export_photo(self.src,dst,"instagram-portrait"),(1080,1350))
        with Image.open(dst) as im: self.assertEqual(im.size,(1080,1350))
    def test_square_export(self):
        self.assertEqual(export_photo(self.src,self.dir/"sq.jpg","instagram-square"),(1080,1080))
    def test_web_export_keeps_ratio(self):
        self.assertEqual(export_photo(self.src,self.dir/"web.jpg","web"),(1920,1280))
    def test_small_not_upscaled(self):
        small=self.dir/"small.jpg"; Image.new("RGB",(600,400)).save(small)
        self.assertEqual(export_photo(small,self.dir/"s.jpg","web"),(600,400))
    def test_exif_stripped(self):
        dst=self.dir/"clean.jpg"; export_photo(self.src,dst,"web",strip_exif=True)
        with Image.open(dst) as im: self.assertEqual(len(im.getexif()),0)
    def test_original_untouched(self):
        before=self.src.read_bytes(); export_photo(self.src,self.dir/"x.jpg","web")
        self.assertEqual(self.src.read_bytes(),before)
    def test_dry_run_plan_no_files(self):
        plan=plan_export([self.dir],self.dir/"exported","web")
        self.assertTrue(plan); self.assertFalse((self.dir/"exported").exists())
    def test_png_input(self):
        png=self.dir/"shot.png"; Image.new("RGBA",(1600,1200),(10,20,30,128)).save(png)
        self.assertEqual(export_photo(png,self.dir/"p.jpg","web-small"),(1200,900))
if __name__=="__main__": unittest.main()
