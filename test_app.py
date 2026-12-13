import tempfile,unittest
from pathlib import Path
from PIL import Image
from app import process
class Tests(unittest.TestCase):
 def setUp(self): self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name)
 def tearDown(self): self.tmp.cleanup()
 def test_photo(self):
  src=self.p/'in';src.mkdir();Image.new('RGBA',(400,200),(255,0,0,128)).save(src/'a.png');(src/'bad.jpg').write_bytes(b'bad');rows=process(src,self.p/'out',500,50);self.assertEqual(rows[0][-1],'ok');self.assertNotEqual(rows[1][-1],'ok')
  with Image.open(self.p/'out/a.png') as im:
   self.assertEqual(im.size,(500,500));self.assertEqual(im.getpixel((0,0)),(255,255,255));self.assertEqual(im.getpixel((250,250)),(255,127,127))
 def test_photo_collision(self):
  src=self.p/'in';src.mkdir();(src/'a.png').touch();(src/'a.jpg').touch()
  with self.assertRaises(FileExistsError):process(src,self.p/'out')
