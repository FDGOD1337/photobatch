"""Desktop entry point, shared with the command-line processing engine."""
import os
import sys
import tempfile
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from app import process

NAME = "PhotoBatch"
HELP = "Подготовка JPG, PNG и WebP на белом холсте. Выберите отдельную пустую папку для результатов и отчёта CSV."
ACTION = "Обработать фотографии"
FIELDS = [
    ("source", "Исходные фотографии", "folder", ""),
    ("out", "Папка для готовых PNG", "folder", ""),
    ("size", "Сторона холста в пикселях", None, "1000"),
    ("padding", "Минимальное поле в пикселях", None, "80"),
]


def process_files(values):
    output = Path(values["out"])
    try:
        size, margin = int(values["size"]), int(values["padding"])
    except ValueError as exc:
        raise ValueError("Укажите целое число пикселей.") from exc
    rows = process(values["source"], output, size, margin)
    success = sum(row[-1] == "ok" for row in rows)
    return f"Готово — {success} из {len(rows)}. Подробности в report.csv.", output


def check_example(folder):
    from PIL import Image

    Image.new("RGB", (400, 200), "blue").save(folder / "товар.jpg")
    _, out = process_files(dict(source=folder, out=folder / "готово", size="100", padding="5"))
    with Image.open(out / "товар.png") as im:
        assert im.size == (100, 100)
    assert (out / "report.csv").exists()


class Window:
    def __init__(self, root):
        self.root = root
        self.busy = False
        self.result = None
        self.entries = {}
        self.widgets = []
        self.worker = ThreadPoolExecutor(max_workers=1)
        if os.name == "nt":
            root.iconbitmap(default=str(Path(__file__).resolve().parent / "assets" / "app.ico"))
        root.title(NAME)
        root.minsize(560, 360)
        root.protocol("WM_DELETE_WINDOW", self.close)
        box = ttk.Frame(root, padding=22)
        box.pack(fill="both", expand=True)
        box.columnconfigure(0, weight=1)
        ttk.Label(box, text=NAME, font=("Segoe UI", 19, "bold")).grid(sticky="w")
        ttk.Label(box, text=HELP, wraplength=510).grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(6, 15)
        )
        for i, (key, title, kind, default) in enumerate(FIELDS):
            row = 2 + i * 2
            ttk.Label(box, text=title).grid(row=row, column=0, sticky="w")
            var = tk.StringVar(value=default)
            self.entries[key] = var
            entry = ttk.Entry(box, textvariable=var, width=58)
            entry.grid(row=row + 1, column=0, sticky="ew", pady=(3, 12))
            self.widgets.append(entry)
            if kind:
                pick = ttk.Button(box, text="Выбрать…", command=lambda k=key, t=kind: self.choose(k, t))
                pick.grid(row=row + 1, column=1, padx=(10, 0), pady=(3, 12))
                self.widgets.append(pick)
        row = 2 + len(FIELDS) * 2
        self.progress = ttk.Progressbar(box, mode="indeterminate")
        self.progress.grid(row=row, column=0, columnspan=2, sticky="ew", pady=6)
        self.status = ttk.Label(box, text="Заполните поля и нажмите «" + ACTION + "».", wraplength=520)
        self.status.grid(row=row+1, column=0, columnspan=2, sticky="w", pady=(4, 12))
        actions = ttk.Frame(box)
        actions.grid(row=row+2, column=0, columnspan=2, sticky="ew")
        start = ttk.Button(actions, text=ACTION, command=self.start)
        start.pack(side="right")
        self.widgets.append(start)
        self.show = ttk.Button(actions, text="Открыть результат", command=self.open, state="disabled")
        self.show.pack(side="left")

    def choose(self, key, kind):
        if kind == "folder":
            value = filedialog.askdirectory(parent=self.root)
        elif kind == "save":
            value = filedialog.asksaveasfilename(
                parent=self.root, defaultextension=".xlsx", initialfile="Сверка.xlsx",
                filetypes=[("Книга Excel", "*.xlsx")], confirmoverwrite=False
            )
            if value and Path(value).exists():
                messagebox.showwarning(NAME, "Нужно новое имя. Существующие файлы не заменяются.")
                return
        else:
            value = filedialog.askopenfilename(parent=self.root, filetypes=[("Данные", kind)])
        if value:
            self.entries[key].set(value)

    def start(self):
        values = {k: v.get().strip() for k, v in self.entries.items()}
        if not all(values.values()):
            messagebox.showwarning(NAME, "Заполните все поля.")
            return
        self.busy = True
        for w in self.widgets:
            w.configure(state="disabled")
        self.show.configure(state="disabled")
        self.status.configure(text="Обработка…")
        self.progress.start(12)
        self.future = self.worker.submit(process_files, values)
        self.root.after(100, self.poll)

    def poll(self):
        if not self.future.done():
            self.root.after(100, self.poll)
            return
        self.busy = False
        self.progress.stop()
        for w in self.widgets:
            w.configure(state="normal")
        try:
            message, self.result = self.future.result()
        except Exception as exc:
            self.status.configure(text="Не удалось завершить обработку.")
            messagebox.showerror(NAME, str(exc) or type(exc).__name__)
        else:
            self.status.configure(text=message)
            self.show.configure(state="normal")

    def open(self):
        try:
            if self.result and self.result.exists():
                os.startfile(self.result)
            else:
                messagebox.showerror(NAME, "Результат был перемещён или удалён.")
        except OSError as exc:
            messagebox.showerror(NAME, str(exc))

    def close(self):
        if self.busy:
            messagebox.showinfo(NAME, "Дождитесь окончания обработки.")
            return
        self.worker.shutdown(wait=False)
        self.root.destroy()


def self_test():
    root = tk.Tk()
    root.withdraw()
    window = Window(root)
    try:
        root.update()
        assert root.title() == NAME
        with tempfile.TemporaryDirectory(prefix="Тест-") as temp:
            check_example(Path(temp))
    finally:
        window.close()


def checked_test(check):
    """Avoid an unhandled GUI error dialog on a headless CI worker."""
    try:
        check()
    except Exception:
        import traceback
        Path("self-test-error.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise SystemExit(1)


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        checked_test(self_test)
    else:
        main = tk.Tk()
        Window(main)
        main.mainloop()
