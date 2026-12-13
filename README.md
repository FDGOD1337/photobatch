# PhotoBatch

Пакетная подготовка изображений для интернет-магазинов и маркетплейсов: единый размер, белый холст и CSV-отчёт. Самостоятельная демонстрация для портфолио, не оплаченный клиентский заказ. Изображения искусственные.

## Возможности

- Вход: PNG, JPEG, WebP; выход: PNG.
- Сохранение пропорций без обрезки и увеличения маленьких изображений.
- Настраиваемый размер квадратного холста и минимальные поля.
- Учёт EXIF-ориентации, наложение прозрачности на белый фон.
- Проверка конфликтов выходных имён без учёта регистра, защита от перезаписи.
- Отчёт об ошибках отдельных файлов, удаление неполных результатов при ошибке записи.
- Ненулевой код завершения, если хотя бы один файл не обработан.

## Демонстрация

![Сравнение до и после](preview.png)

24 изображения повторно обработаны локально: PNG 1000×1000, поля не менее 80 px. Контрольные суммы исходников не изменились. Пройдены 9 локальных тестов, включая повреждённые изображения, конфликт имён, ошибку записи и EXIF-ориентацию.

## Запуск

Python 3.10+.

```bash
python -m pip install -r requirements.txt
python build_demo.py
python -m unittest -v
```

Демонстрация создаёт папку demo с 24 исходными и обработанными изображениями, CSV и листом сравнения. Запускайте в чистой копии проекта.

Для своих файлов:

```bash
python app.py input output --size 1000 --padding 80
```

Выберите отдельную выходную папку, без конфликтующих файлов. Исходные файлы не изменяются. Коды завершения: 0 — все изображения обработаны; 1 — есть ошибки отдельных файлов; 2 — неверные параметры, пустая входная папка или ошибка доступа. Подробности записываются в report.csv, если пакет начал обрабатываться.

Не поддерживаются анимированные изображения, ретушь, удаление фона, обработка ICC-профилей и индивидуальная проверка правил маркетплейса. Интерфейс командной строки; GUI отсутствует. Не изменяйте входную и выходную папки во время работы программы.

---

## English

PhotoBatch prepares online-shop images by converting PNG, JPEG and WebP to square PNG images on a white canvas, keeping aspect ratio without cropping or upscaling. It respects EXIF orientation, composites transparency, checks case-insensitive output collisions, avoids overwrites and produces a CSV report.

This is a portfolio demonstration, not paid client work. All 24 synthetic demo images were processed again; source checksums remained unchanged. Nine local tests passed. Windows and Linux CI is configured.

```bash
python -m pip install -r requirements.txt
python build_demo.py
python -m unittest -v
python app.py input output --size 1000 --padding 80
```

Exit codes: 0 — all images processed; 1 — individual image errors; 2 — invalid inputs or access error. Use a separate output directory. Original files are not modified. No animated images, background removal, retouching, ICC profile processing or GUI are supported. Do not modify the folders concurrently.
