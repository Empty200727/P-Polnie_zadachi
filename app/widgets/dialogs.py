"""Окна сообщений."""

from tkinter import messagebox


def show_error(text):
    messagebox.showerror("Ошибка во входных данных", text)


def show_info(title, text):
    messagebox.showinfo(title, text)
