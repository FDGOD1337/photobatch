# PhotoBatch · фотографии товаров для каталога

Готовит квадратные PNG для каталога без обрезки и растягивания. Если один снимок повреждён, программа отмечает его в CSV и продолжает обрабатывать остальные. Оригиналы остаются в исходной папке.

**[Скачать PhotoBatch.exe для Windows x64](https://github.com/FDGOD1337/photobatch/releases/latest/download/PhotoBatch.exe)** · [Релиз и SHA-256](https://github.com/FDGOD1337/photobatch/releases/latest) · [![Tests](https://github.com/FDGOD1337/photobatch/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/FDGOD1337/photobatch/actions/workflows/tests.yml)

[До и после](preview.png) · [Обработка файлов](app.py) · [Генератор примера](build_demo.py) · [Тесты](test_app.py)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/dark.png">
  <img src="docs/light.png" alt="Сравнение исходной фотографии и её расположения на квадратном холсте" width="850">
</picture>

## Первые шаги

Для знакомства нажмите **«Проверить на примере»** и выберите папку. Программа создаст отдельную папку с демонстрационными данными и покажет результат до записи.

Перетащите папку с фотографиями, задайте размер холста и поля. Проверьте кадр до и после обработки, выберите отдельную папку для результатов и нажмите «Обработать фото».

<details>
<summary>Настройки, темы и горячие клавиши</summary>

[Светлая тема](docs/light.png) · [Тёмная тема](docs/dark.png) · [Окно на PySide6](desktop.py) · [Библиотеки Qt](QT-NOTICES.txt)

**Масштаб интерфейса** можно выбрать на верхней панели или в разделе «Основные». Доступны девять значений от 75 до 200%. Программа запоминает выбор отдельно от системного масштаба Windows. На небольшом экране появляется прокрутка.

В главном окне удерживайте `Ctrl` и прокрутите колесо мыши либо нажмите `Ctrl` и клавишу плюса или минуса. Сочетание `Ctrl+0` возвращает 100% без сброса других настроек.

Откройте [настройки](docs/settings.png) кнопкой с шестерёнкой или сочетанием `Ctrl+,`. Клавиша `F1` открывает встроенную справку, `F5` обновляет предпросмотр.

Выберите системную, светлую или тёмную тему. Можно отключить запоминание размера и положения окна. Параметры сохраняются локально. Сброс нужно подтвердить кнопкой «Сохранить». Рабочие данные при этом сохраняются.

В разделе «Фотографии» задайте размер холста и минимальное поле в пикселях. Программа подставит их при следующем запуске.

Нажмите `Ctrl+O` для выбора исходных данных или `Ctrl+Shift+O`, чтобы открыть результат. В настройках можно отключить автоматический предпросмотр, включить звуковой сигнал и открытие папки после обработки. Запоминание последних папок изначально выключено. При отключении сохранённые пути удаляются.

</details>

## Как вписать фото в квадрат

Например, фотография 1600 × 800 с минимальным полем 80 пикселей поместится на белый холст 1000 × 1000. Весь кадр займёт область 840 × 420. Маленькие изображения останутся исходного размера.

<details>
<summary>Сравнить три исходных изображения с результатом</summary>

![Три пропорции кадра до и после обработки](preview.png)

</details>

## Возможности

- Принимает PNG, JPEG и WebP, сохраняет результат в PNG.
- Сохранение пропорций без обрезки и увеличения маленьких изображений.
- Настраиваемый размер квадратного холста и минимальные поля.
- Учёт EXIF-ориентации, наложение прозрачности на белый фон.
- Проверка конфликтов выходных имён без учёта регистра, защита от перезаписи.
- Отчёт об ошибках отдельных файлов, удаление неполных результатов при ошибке записи.
- Ненулевой код завершения, если хотя бы один файл не обработан.

## Демонстрация

[Тест обработки каталога](test_app.py) добавляет повреждённый JPEG к 24 демонстрационным снимкам. Он читает `report.csv`, открывает все 24 результата и проверяет размер 1000 × 1000 и поля от 80 пикселей. Исходные файлы сравниваются побайтно.

## Запуск из командной строки

Python 3.10+.

```bash
python -m pip install -r requirements.txt
python build_demo.py
python -m unittest -v
```

Демонстрация создаёт папку demo с 24 исходными и обработанными изображениями, CSV и листом сравнения. Запускайте в чистой копии проекта.

Для собственных файлов замените пути в команде.

```bash
python app.py input output --size 1000 --padding 80
```

Выберите отдельную выходную папку, без конфликтующих файлов. Исходные файлы не изменяются. Код 0 означает успешную обработку, 1 — ошибки отдельных файлов, 2 — неверные параметры, пустую папку или ошибку доступа. Подробности записываются в report.csv, если пакет начал обрабатываться.

Не поддерживаются анимированные изображения, ретушь, удаление фона, обработка ICC-профилей и индивидуальная проверка правил маркетплейса. Доступны графическое окно и командная строка. Не изменяйте входную и выходную папки во время работы программы.

## Запуск окна из исходников

Для запуска окна из исходников на Python 3.12 выполните команды в папке проекта.

```powershell
python -m pip install -r requirements-desktop.txt
python desktop.py
```

<details>
<summary>Сборка из исходников и проверка версии</summary>

В виртуальном окружении Windows с Python 3.12 выполните команды из корня проекта.

```powershell
python -m pip install "pyinstaller>=6.16,<7" -r requirements-desktop.txt
python -m unittest -v
python windows_version.py
python -m PyInstaller --clean --noconfirm --onefile --windowed --noupx --add-data "VERSION:." --add-data "QT-NOTICES.txt:." --icon assets/app.ico --add-data "assets/app.ico:assets" --version-file build/version.txt --name PhotoBatch desktop.py
Start-Process -Wait -PassThru .\dist\PhotoBatch.exe -ArgumentList '--self-test'
```

Собранный файл находится в папке dist. Успешная самопроверка возвращает код 0. При изменении VERSION в main [GitHub Actions](.github/workflows/windows.yml) собирает и проверяет EXE перед публикацией. Для сверки с SHA256SUMS.txt выполните в папке загрузки `Get-FileHash .\PhotoBatch.exe -Algorithm SHA256`.

Начиная с версии 1.1.0 можно проверить, что загруженный EXE собран в этом репозитории. Выполните в папке загрузки команду [GitHub CLI](https://cli.github.com/).

```powershell
gh attestation verify .\PhotoBatch.exe --repo FDGOD1337/photobatch --signer-workflow FDGOD1337/photobatch/.github/workflows/windows.yml
```

Имя автора и номер версии видны в свойствах файла. У сборки нет сертификата Windows Authenticode.

</details>

<details>
<summary>English</summary>

PhotoBatch prepares online-shop images by converting PNG, JPEG and WebP to square PNG images on a white canvas, keeping aspect ratio without cropping or upscaling. It respects EXIF orientation, composites transparency, checks case-insensitive output collisions, avoids overwrites and produces a CSV report.

All 24 synthetic demo images were processed with unchanged source checksums. The batch test also covers a corrupt JPEG and checks all 24 outputs on Windows and Linux.

Run the commands once from a fresh project directory with Python 3.10 or later. The demo creates 24 sample images in `demo/input` and processes them in `demo/output`. The last command processes the same originals into a separate `output` folder.

```bash
python -m pip install -r requirements.txt
python build_demo.py
python -m unittest -v
python app.py demo/input output --size 1000 --padding 80
```

Exit codes are 0 for success, 1 for individual image errors and 2 for invalid inputs or access errors. Use a separate output directory. Original files are not modified. Animated images, background removal, retouching and ICC profile processing are not supported. Do not modify the folders concurrently.

</details>
