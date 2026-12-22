# PhotoBatch · фотографии товаров для каталога

**[Скачать PhotoBatch.exe для Windows x64](https://github.com/FDGOD1337/photobatch/releases/latest/download/PhotoBatch.exe)** · [Релиз и SHA-256](https://github.com/FDGOD1337/photobatch/releases/latest)

Перетащите папку с фотографиями, задайте размер холста и поля. Проверьте кадр до и после обработки, выберите отдельную папку для результатов и нажмите «Обработать фото».

Для пробного запуска нажмите **«Проверить на примере»** и выберите папку. Программа создаст внутри неё отдельную папку с тестовыми файлами. Сначала откроется предпросмотр. Для записи результата нажмите основную кнопку слева.

![Светлая тема](docs/light.png)

[Тёмная тема](docs/dark.png) · [Интерфейс на PySide6](desktop.py) · [Библиотеки Qt](QT-NOTICES.txt)

## Настройки и справка

**Масштаб интерфейса** можно выбрать на верхней панели или в разделе «Основные». Доступны девять значений от 75 до 200%. Программа запоминает выбор отдельно от системного масштаба Windows. На небольшом экране появляется прокрутка.

В главном окне удерживайте `Ctrl` и прокрутите колесо мыши либо нажмите `Ctrl` и клавишу плюса или минуса. Сочетание `Ctrl+0` возвращает 100% без сброса других настроек.

Откройте [настройки](docs/settings.png) кнопкой с шестерёнкой или сочетанием `Ctrl+,`. Клавиша `F1` открывает встроенную справку, `F5` обновляет предпросмотр.

Выберите системную, светлую или тёмную тему. Можно отключить запоминание размера и положения окна. Параметры сохраняются локально. Сброс нужно подтвердить кнопкой «Сохранить». Рабочие данные при этом сохраняются.

В разделе «Фотографии» задайте размер холста и минимальное поле в пикселях. Программа подставит их при следующем запуске.

Нажмите `Ctrl+O` для выбора исходных данных или `Ctrl+Shift+O`, чтобы открыть результат. В настройках можно отключить автоматический предпросмотр, включить звуковой сигнал и открытие папки после обработки. Запоминание последних папок изначально выключено. При отключении сохранённые пути удаляются.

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

Приводит фотографии разного размера к единому квадратному формату, сохраняет пропорции и записывает статус каждого файла в CSV. В демонстрации используются 24 синтетических изображения.

![Исходные и готовые изображения](preview.png)

Например, фотография 1600 × 800 с минимальным полем 80 пикселей поместится на белый холст 1000 × 1000. Сам товар займёт область 840 × 420. Маленькие изображения останутся исходного размера.

[Обработка файлов](app.py) · [Генератор примера](build_demo.py) · [10 тестов](test_app.py)

## Возможности

- Вход: PNG, JPEG, WebP; выход: PNG.
- Сохранение пропорций без обрезки и увеличения маленьких изображений.
- Настраиваемый размер квадратного холста и минимальные поля.
- Учёт EXIF-ориентации, наложение прозрачности на белый фон.
- Проверка конфликтов выходных имён без учёта регистра, защита от перезаписи.
- Отчёт об ошибках отдельных файлов, удаление неполных результатов при ошибке записи.
- Ненулевой код завершения, если хотя бы один файл не обработан.

## Демонстрация

24 изображения повторно обработаны локально: PNG 1000×1000, поля не менее 80 px. Контрольные суммы исходников не изменились. Пройдены 10 локальных тестов, включая повреждённые изображения, конфликт имён, ошибку записи и EXIF-ориентацию.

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

Не поддерживаются анимированные изображения, ретушь, удаление фона, обработка ICC-профилей и индивидуальная проверка правил маркетплейса. Доступны графическое окно и командная строка. Не изменяйте входную и выходную папки во время работы программы.

---

## English

PhotoBatch prepares online-shop images by converting PNG, JPEG and WebP to square PNG images on a white canvas, keeping aspect ratio without cropping or upscaling. It respects EXIF orientation, composites transparency, checks case-insensitive output collisions, avoids overwrites and produces a CSV report.

All 24 synthetic demo images were processed with unchanged source checksums. Ten local tests passed. Windows and Linux CI is configured.

```bash
python -m pip install -r requirements.txt
python build_demo.py
python -m unittest -v
python app.py input output --size 1000 --padding 80
```

Exit codes: 0 — all images processed; 1 — individual image errors; 2 — invalid inputs or access error. Use a separate output directory. Original files are not modified. Animated images, background removal, retouching and ICC profile processing are not supported. Do not modify the folders concurrently.
