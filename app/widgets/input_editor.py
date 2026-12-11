"""
Редактор входных данных: выбор примера, случайная генерация,
открытие и сохранение файла, поле ввода и подсказка по формату.
"""

import customtkinter as ctk
from tkinter import filedialog

from app import theme
from app.example_files import list_examples, read_text_file, write_text_file, get_examples_folder
from app.widgets.dialogs import show_error


class InputEditor(ctk.CTkFrame):

    def __init__(self, master, title, examples_subfolder, hint_text, on_random):
        super().__init__(master, fg_color=theme.CARD, corner_radius=14,
                         border_width=1, border_color=theme.CARD_BORDER)
        self.examples_subfolder = examples_subfolder
        self.on_random = on_random
        self.examples = list_examples(examples_subfolder)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        title_label = ctk.CTkLabel(self, text=title, font=theme.make_font(14, True),
                                   text_color=theme.TEXT, anchor="w")
        title_label.grid(row=0, column=0, columnspan=2, sticky="ew", padx=14, pady=(10, 4))

        # Строка выбора примера
        example_titles = []
        for example in self.examples:
            example_titles.append(example[0])
        if len(example_titles) == 0:
            example_titles.append("Нет примеров")
        self.example_menu = ctk.CTkOptionMenu(self, values=example_titles, command=self.load_example,
                                              font=theme.make_font(12), dropdown_font=theme.make_font(12),
                                              fg_color=theme.INPUT_BACKGROUND, text_color=theme.TEXT,
                                              button_color=theme.ACCENT, button_hover_color=theme.ACCENT_HOVER,
                                              dynamic_resizing=False)
        self.example_menu.grid(row=1, column=0, sticky="ew", padx=(14, 6), pady=4)
        random_button = ctk.CTkButton(self, text="Случайный", width=96, font=theme.make_font(12),
                                      fg_color=theme.ACCENT_SOFT, text_color=theme.ACCENT,
                                      hover_color=theme.NAV_HOVER, command=self.handle_random)
        random_button.grid(row=1, column=1, sticky="e", padx=(0, 14), pady=4)

        # Поле ввода
        self.textbox = ctk.CTkTextbox(self, font=theme.make_mono_font(13), wrap="none", height=150,
                                      fg_color=theme.INPUT_BACKGROUND, text_color=theme.TEXT,
                                      border_width=1, border_color=theme.CARD_BORDER, corner_radius=8)
        self.textbox.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=14, pady=4)

        # Подсказка по формату
        hint_label = ctk.CTkLabel(self, text=hint_text, font=theme.make_font(11), text_color=theme.TEXT_MUTED,
                                  justify="left", anchor="w", wraplength=310)
        hint_label.grid(row=3, column=0, columnspan=2, sticky="ew", padx=14, pady=(2, 2))

        # Кнопки работы с файлами
        file_frame = ctk.CTkFrame(self, fg_color="transparent")
        file_frame.grid(row=4, column=0, columnspan=2, sticky="ew", padx=14, pady=(2, 10))
        open_button = ctk.CTkButton(file_frame, text="Открыть файл…", height=26, font=theme.make_font(12),
                                    fg_color="transparent", border_width=1, border_color=theme.CARD_BORDER,
                                    text_color=theme.TEXT, hover_color=theme.NAV_HOVER, command=self.open_file)
        open_button.pack(side="left", expand=True, fill="x", padx=(0, 4))
        save_button = ctk.CTkButton(file_frame, text="Сохранить…", height=26, font=theme.make_font(12),
                                    fg_color="transparent", border_width=1, border_color=theme.CARD_BORDER,
                                    text_color=theme.TEXT, hover_color=theme.NAV_HOVER, command=self.save_file)
        save_button.pack(side="left", expand=True, fill="x", padx=(4, 0))

        if len(self.examples) > 0:
            self.example_menu.set(self.examples[0][0])
            self.load_example(self.examples[0][0])

    def get_text(self):
        return self.textbox.get("1.0", "end").strip()

    def set_text(self, text):
        self.textbox.delete("1.0", "end")
        self.textbox.insert("1.0", text)

    def load_example(self, title):
        for example in self.examples:
            if example[0] == title:
                self.set_text(read_text_file(example[1]))
                return

    def handle_random(self):
        text = self.on_random()
        if text is not None:
            self.set_text(text)

    def open_file(self):
        path = filedialog.askopenfilename(title="Открыть входные данные",
                                          initialdir=get_examples_folder(self.examples_subfolder),
                                          filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")])
        if path == "" or path is None:
            return
        try:
            self.set_text(read_text_file(path))
        except (OSError, UnicodeDecodeError) as error:
            show_error("Не удалось открыть файл: " + str(error))

    def save_file(self):
        path = filedialog.asksaveasfilename(title="Сохранить входные данные", defaultextension=".txt",
                                            filetypes=[("Текстовые файлы", "*.txt")])
        if path == "" or path is None:
            return
        try:
            write_text_file(path, self.get_text() + "\n")
        except OSError as error:
            show_error("Не удалось сохранить файл: " + str(error))
