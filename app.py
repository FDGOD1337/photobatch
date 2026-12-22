import argparse
import csv
import sys
import warnings
from pathlib import Path
from PIL import Image, ImageOps


def prepare(p, size, padding, before=None):
    with warnings.catch_warnings():
        warnings.simplefilter('error', Image.DecompressionBombWarning)
        with Image.open(p) as raw:
            if getattr(raw, 'is_animated', False):
                raise ValueError('Анимированные изображения не поддерживаются')
            im = ImageOps.exif_transpose(raw).convert('RGBA')
    orig = im.size
    if before is not None:
        before(im)
    im.thumbnail((size - 2 * padding, size - 2 * padding), Image.Resampling.LANCZOS)
    canvas = Image.new('RGB', (size, size), 'white')
    canvas.paste(im, ((size - im.width) // 2, (size - im.height) // 2), im)
    return canvas, orig, im.size


def image_files(source):
    return sorted(p for p in source.iterdir() if p.is_file() and not p.is_symlink()
                  and p.suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp'))


def process(source, out, size=1000, padding=80, progress=None):
    if not 0 <= padding < size / 2 or size > 8000:
        raise ValueError('Неверные размеры')
    source = Path(source).resolve(strict=True)
    out = Path(out)
    if not source.is_dir() or source == out.resolve():
        raise ValueError('Выберите отдельные исходную и выходную папки')
    images = image_files(source)
    if not images:
        raise ValueError('Нет поддерживаемых изображений')
    out.mkdir(parents=True, exist_ok=True)
    names = [p.stem + '.png' for p in images]
    occupied = {p.name.casefold() for p in out.iterdir()}
    targets = [n.casefold() for n in names] + ['report.csv']
    if len(set(targets)) != len(targets) or occupied.intersection(targets):
        raise FileExistsError('Конфликт выходных имён')
    rows = []
    with (out / 'report.csv').open('x', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['source', 'output', 'original', 'content', 'status'])
        for p, name in zip(images, names):
            target = out / name
            created = False
            try:
                canvas, orig, content = prepare(p, size, padding)
                with target.open('xb') as dest:
                    created = True
                    canvas.save(dest, 'PNG')
                row = [p.name, name, str(orig), str(content), 'ok']
            except (OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
                if created:
                    target.unlink()
                row = [p.name, '', '', '', 'error: ' + str(error)]
            rows.append(row)
            writer.writerow(row)
            stream.flush()
            if progress:
                progress(len(rows) * 100 // len(images))
    return rows


def emit(message, stream):
    """Report status even when a redirected legacy console cannot encode Cyrillic."""
    try:
        print(message, file=stream)
    except UnicodeEncodeError:
        encoding = stream.encoding or 'ascii'
        print(message.encode(encoding, errors='backslashreplace').decode(encoding), file=stream)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('source')
    parser.add_argument('output')
    parser.add_argument('--size', type=int, default=1000)
    parser.add_argument('--padding', type=int, default=80)
    args = parser.parse_args(argv)
    try:
        rows = process(args.source, args.output, args.size, args.padding)
    except (OSError, ValueError) as error:
        emit(f'Ошибка: {error}', sys.stderr)
        return 2
    successful = sum(row[-1] == 'ok' for row in rows)
    emit(f'Обработано: {successful}/{len(rows)}. Отчёт: {Path(args.output) / "report.csv"}', sys.stdout)
    return 0 if successful == len(rows) else 1


if __name__ == '__main__':
    sys.exit(main())
