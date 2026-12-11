"""Базовый класс страницы приложения."""

import customtkinter as ctk


class BasePage(ctk.CTkFrame):
    """
    Страница создаётся один раз при первом открытии.
    on_show() вызывается при каждом открытии, on_hide() - при уходе со страницы.
    """

    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app

    def on_show(self):
        self.redraw()

    def on_hide(self):
        pass

    def redraw(self):
        """Перерисовывает рисунки страницы (например, после смены темы)."""
        pass
