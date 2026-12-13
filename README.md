# PhotoBatch

Пакетная подготовка изображений для интернет-магазинов и маркетплейсов: единый размер, белый холст и CSV-отчёт. Самостоятельная демонстрация для портфолио, не оплаченный клиентский заказ. Изображения искусственные.

## Возможности

- Вход: PNG, JPEG, WebP; выход: PNG.
- Сохранение пропорций без обрезки и увеличения маленьких изображений.
- Настраиваемый размер квадратного холста и минимальные поля.
- Учёт EXIF-ориентации, наложение прозрачности на белый фон.
- Проверка конфликтов выходных имён, отчёт об ошибках отдельных файлов.

## Демонстрация

![Сравнение до и после](preview.png)

24 изображения обработаны локально: PNG 1000×1000, поля не менее 80 px. 2/2 локальных тестов пройдено.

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

Выберите отдельную пустую выходную папку. Исходные файлы не изменяются. Нет ретуши, удаления фона, обработки ICC-профилей и индивидуальной проверки правил конкретного маркетплейса. Интерфейс командной строки; GUI отсутствует.

---

## English

PhotoBatch is a batch image preparation utility for online shops. It converts PNG, JPEG and WebP to square PNG images on a white canvas, keeping aspect ratio without cropping or upscaling. It respects EXIF orientation, composites transparency, checks output name collisions and produces a CSV report.

This is a portfolio demonstration, not paid client work. Sample images are synthetic. All 24 demo images were processed locally, and both local tests passed. Windows and Linux CI is configured; remote results are not yet verified.

### Usage

```bash
python -m pip install -r requirements.txt
python build_demo.py
python -m unittest -v
python app.py input output --size 1000 --padding 80
```

Use a separate empty output directory. Original files are not modified. No background removal, retouching, ICC profile processing or graphical interface is included.
