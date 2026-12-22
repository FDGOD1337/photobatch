"""PhotoBatch previews are rendered by the same routine as the PNG export."""

from io import BytesIO
from PIL import Image
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QComboBox, QSizePolicy

from app import image_files, prepare, process
from build_demo import create_samples
from scaling import dimensions
from ui import box, button, label, launch
from workspace_ui import Workspace, exercise


def thumbnail(image):
    image = (
        image.copy()
        if image.width <= 320 and image.height <= 320
        else image.resize(
            (
                max(1, round(image.width * 320 / max(image.size))),
                max(1, round(image.height * 320 / max(image.size))),
            ),
            Image.Resampling.LANCZOS,
        )
    )
    stream = BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def preview_file(path, size, padding):
    images = []
    after, original, content = prepare(path, size, padding, lambda im: images.append(thumbnail(im)))
    images.append(thumbnail(after))
    return images, original, content


class Window(Workspace):
    has_table = False
    preset_title, preset_icon = "Фотографии", "picture"
    preset_items = [
        ("size", "Сторона холста, пикс.", "1000"),
        ("padding", "Минимальное поле, пикс.", "80"),
    ]
    preset_hint = "Эти значения подставляются при запуске. Если вы уже ввели свои размеры в главном окне, они сохранятся для текущей задачи."
    instructions = [
        "Перетащите папку с фотографиями JPG, PNG или WebP.",
        "Укажите размер холста и поля. Проверьте снимки стрелками над предпросмотром.",
        "Выберите отдельную папку и запустите обработку. Результаты записываются в PNG и report.csv.",
    ]

    def validate_presets(self, values):
        size, padding = values["size"], values["padding"]
        if (
            not size.isdecimal()
            or not padding.isdecimal()
            or not 1 <= int(size) <= 8000
            or not 0 <= int(padding) < int(size) / 2
        ):
            raise ValueError(
                "Сторона холста — от 1 до 8000 пикселей. Поле должно быть меньше половины стороны."
            )

    name, title = "PhotoBatch", "Фотографии для каталога"
    accents = (
        "#C53C41",
        "#A52930",
        "#FFE9E8",
        "#FFFFFF",
        "#FF999A",
        "#FFB6AB",
        "#48272D",
        "#361218",
    )
    fields = [
        ("source", "Исходные фотографии", "dir", "Выбрать папку", "picture"),
        ("out", "Папка для PNG", "dir", "Выбрать папку", "folder"),
        ("size", "Сторона холста, пикс.", "text", "1000", ""),
        ("padding", "Минимальное поле, пикс.", "text", "80", ""),
    ]
    form_title, preview_title = "Параметры", "До и после"
    help_text = "Перетащите папку с JPG, PNG или WebP. Оригиналы останутся на месте."
    empty_title = "Выберите папку с фотографиями"
    empty_text = (
        "Сравните оригинал с результатом на белом холсте. Размеры и поля можно менять до экспорта."
    )
    action, action_icon, preview_icon = "Обработать фото", "picture", "picture"

    def build_preview(self, layout):
        self.metrics(layout, ["В папке", "Холст, пикс.", "Мин. поле, пикс."])
        toolbar, line = box(True)
        self.select = QComboBox()
        self.select.design_css = "QComboBox::drop-down { width:26px; border:0; }"
        self.select.setMinimumContentsLength(12)
        self.select.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.select.activated.connect(self.select_image)
        line.addWidget(self.select, 1)
        self.index = label("", "muted")
        line.addWidget(self.index)
        for delta, symbol in [(-1, "left"), (1, "right")]:
            arrow = button(
                "",
                lambda d=delta: self.select_image(
                    (self.select.currentIndex() + d) % self.select.count()
                ),
                "square",
                symbol,
            )
            dimensions(arrow, width=36, height=36)
            arrow.setToolTip("Предыдущее фото" if delta < 0 else "Следующее фото")
            line.addWidget(arrow)
        layout.addWidget(toolbar)
        split, panels = box(True, gap=12)
        self.images = []
        self.labels = []
        for title in ("Исходник", "Готовый PNG"):
            card, content = box(kind="sub", margin=12)
            content.addWidget(label(title, "field"))
            picture = label()
            picture.setAlignment(Qt.AlignCenter)
            picture.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
            dimensions(picture, min_height=100)
            content.addWidget(picture, 1)
            info = label("", "small")
            info.setAlignment(Qt.AlignCenter)
            content.addWidget(info)
            self.images.append(picture)
            self.labels.append(info)
            panels.addWidget(card, 1)
        layout.addWidget(split, 1)
        self.pixmaps = []
        self.note = label("", "muted")
        self.note.setWordWrap(True)
        layout.addWidget(self.note)
        self.choice = None
        self.picking = False

    def changed(self):
        self.choice = None
        self.picking = False
        super().changed()

    def select_image(self, index):
        if self.busy or not self.preview:
            return
        self.choice = self.preview[0][index]
        self.picking = True
        self.saved = self.output
        self.submit(False)

    def ready(self):
        return self.inputs["source"].path is not None

    def values(self):
        return dict(super().values(), choice=self.choice)

    def render(self):
        files, chosen, detail, warning = self.preview
        if self.picking:
            self.output = self.saved
            self.picking = False
        self.set_stats(len(files), self.values()["size"], self.values()["padding"])
        self.select.clear()
        self.select.addItems([f.name for f in files])
        self.select.setCurrentIndex(chosen)
        self.index.setText(f"{chosen+1} / {len(files)}")
        self.choice = files[chosen]
        self.pixmaps = []
        for view, info in zip(self.images, self.labels):
            view.clear()
            info.clear()
        if not detail:
            self.note.setText("Не удалось открыть выбранное фото. " + warning[:90])
            return
        data, orig, content = detail
        for image in data:
            pixmap = QPixmap()
            pixmap.loadFromData(image)
            self.pixmaps.append(pixmap)
        self.labels[0].setText(f"{orig[0]} × {orig[1]} пикс.")
        self.labels[1].setText(f"Фото на холсте  ·  {content[0]} × {content[1]}")
        self.note.setText("Пропорции сохраняются. Маленькие снимки не увеличиваются.")
        self.fit()

    def fit(self):
        for view, pixmap in zip(self.images, self.pixmaps):
            view.setPixmap(pixmap.scaled(view.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def after_zoom(self):
        from PySide6.QtCore import QTimer

        super().after_zoom()
        QTimer.singleShot(0, self.fit)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "pixmaps"):
            self.fit()

    @staticmethod
    def samples(folder):
        create_samples(folder)
        (folder / "input").rename(folder / "Исходные фото")
        (folder / "Готовые фото").mkdir()
        return dict(
            source=folder / "Исходные фото", out=folder / "Готовые фото", size=1000, padding=80
        )

    @staticmethod
    def execute(v, preview, write, progress):
        try:
            size, padding = int(v["size"]), int(v["padding"])
        except ValueError:
            raise ValueError("Введите целые значения размера и поля.") from None
        if not 1 <= size <= 8000 or not 0 <= padding < size / 2:
            raise ValueError(
                "Холст от 1 до 8000 пикселей. Поле должно быть меньше половины стороны."
            )
        files = image_files(v["source"])
        if not files:
            raise ValueError("В папке нет JPG, PNG или WebP.")
        if write:
            if preview[0] != files:
                raise ValueError("Состав папки изменился. Обновите просмотр.")
            rows = process(v["source"], v["out"], size, padding, progress=progress)
            done = sum(r[-1] == "ok" for r in rows)
            return preview, v["out"], f"Обработано {done} из {len(rows)}. Подробности в report.csv."
        chosen = files.index(v["choice"]) if v["choice"] in files else 0
        warning = ""
        try:
            detail = preview_file(files[chosen], size, padding)
        except (
            OSError,
            ValueError,
            Image.DecompressionBombWarning,
            Image.DecompressionBombError,
        ) as exc:
            detail, warning = None, str(exc)
        return (
            (files, chosen, detail, warning),
            None,
            "Для проверки остальных фотографий используйте стрелки.",
        )


def verify(win):
    assert len(win.preview[0]) == 24 and len(win.pixmaps) == 2
    assert all(not p.isNull() for p in win.pixmaps)
    assert (win.output / "report.csv").is_file()
    with Image.open(win.output / "item_01.png") as image:
        assert image.size == (1000, 1000)


if __name__ == "__main__":
    launch(Window, lambda app: exercise(app, Window, verify))
