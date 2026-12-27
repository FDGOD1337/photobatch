import csv
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from app import process, main, emit


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = Path(self.tmp.name)
        self.src = self.p / 'in'
        self.src.mkdir()
        self.out = self.p / 'out'

    def tearDown(self):
        self.tmp.cleanup()

    def test_catalog_batch_with_corrupt_image(self):
        from build_demo import create_samples
        from PIL import ImageChops

        create_samples(self.p)
        source = self.p / 'input'
        (source / 'broken.jpg').write_bytes(b'invalid')
        originals = {p.name: p.read_bytes() for p in source.iterdir()}
        process(source, self.out)
        self.assertEqual({p.name: p.read_bytes() for p in source.iterdir()}, originals)
        with (self.out / 'report.csv').open(encoding='utf-8-sig', newline='') as stream:
            rows = list(csv.DictReader(stream))
        self.assertCountEqual((r['source'] for r in rows), originals.keys())
        self.assertEqual(len(list(self.out.glob('*.png'))), 24)
        white = Image.new('RGB', (1000, 1000), 'white')
        for row in rows:
            with self.subTest(source=row['source']):
                if row['source'] == 'broken.jpg':
                    self.assertTrue(row['status'].startswith('error:'))
                    self.assertEqual(row['output'], '')
                    continue
                self.assertEqual(row['status'], 'ok')
                self.assertEqual(row['output'], row['source'])
                with Image.open(self.out / row['output']) as image:
                    self.assertEqual(image.size, white.size)
                    box = ImageChops.difference(image, white).getbbox()
                    self.assertIsNotNone(box)
                    left, top, right, bottom = box
                    self.assertGreaterEqual(min(left, top, 1000 - right, 1000 - bottom), 80)

    def test_photo(self):
        source = self.src / 'a.png'
        Image.new('RGBA', (400, 200), (255, 0, 0, 128)).save(source)
        original = source.read_bytes()
        (self.src / 'bad.jpg').write_bytes(b'bad')
        rows = process(self.src, self.out, 500, 50)
        self.assertEqual(rows[0][-1], 'ok')
        self.assertNotEqual(rows[1][-1], 'ok')
        self.assertEqual(source.read_bytes(), original)
        with Image.open(self.out / 'a.png') as im:
            self.assertEqual(im.size, (500, 500))
            self.assertEqual(im.getpixel((0, 0)), (255, 255, 255))
            self.assertEqual(im.getpixel((250, 250)), (255, 127, 127))

    def test_photo_collision(self):
        (self.src / 'a.png').touch()
        (self.src / 'a.jpg').touch()
        with self.assertRaises(FileExistsError):
            process(self.src, self.out)

    def test_all_corrupt_cli(self):
        (self.src / 'bad.jpg').write_bytes(b'bad')
        self.assertEqual(main([str(self.src), str(self.out)]), 1)
        with (self.out / 'report.csv').open(encoding='utf-8-sig') as stream:
            self.assertTrue(next(csv.DictReader(stream))['status'].startswith('error:'))
        self.assertFalse((self.out / 'bad.png').exists())

    def test_empty_cli(self):
        self.assertEqual(main([str(self.src), str(self.out)]), 2)

    def test_partial_cli(self):
        Image.new('RGB', (100, 100)).save(self.src / 'a.png')
        (self.src / 'bad.jpg').write_bytes(b'bad')
        self.assertEqual(main([str(self.src), str(self.out)]), 1)
        self.assertTrue((self.out / 'a.png').exists())

    def test_success_cli(self):
        Image.new('RGB', (100, 100)).save(self.src / 'a.png')
        self.assertEqual(main([str(self.src), str(self.out)]), 0)

    def test_existing_case_insensitive(self):
        Image.new('RGB', (100, 100)).save(self.src / 'a.png')
        self.out.mkdir()
        target = self.out / 'A.PNG'
        target.write_bytes(b'original')
        with self.assertRaises(FileExistsError):
            process(self.src, self.out)
        self.assertEqual(target.read_bytes(), b'original')

    def test_partial_output_cleanup(self):
        Image.new('RGB', (100, 100)).save(self.src / 'a.png')
        def fail_save(self, fp, *args, **kwargs):
            fp.write(b'partial')
            raise OSError('disk error')
        with patch.object(Image.Image, 'save', fail_save):
            rows = process(self.src, self.out)
        self.assertNotEqual(rows[0][-1], 'ok')
        self.assertFalse((self.out / 'a.png').exists())

    def test_legacy_console(self):
        raw = io.BytesIO()
        stream = io.TextIOWrapper(raw, encoding='cp1252')
        emit('Обработано: 1/1', stream)
        stream.flush()
        self.assertIn(b'1/1', raw.getvalue())
        stream.detach()

    def test_exif_orientation(self):
        im = Image.new('RGB', (100, 200))
        exif = im.getexif()
        exif[274] = 6
        im.save(self.src / 'a.jpg', exif=exif)
        rows = process(self.src, self.out, 500, 50)
        self.assertEqual(rows[0][2], '(200, 100)')


if __name__ == '__main__':
    unittest.main()
