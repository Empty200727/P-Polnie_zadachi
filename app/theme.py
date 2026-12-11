"""
Оформление приложения: цвета, шрифты и палитры для рисунков.

Цвета виджетов customtkinter задаются парами (светлая тема, тёмная тема).
Для matplotlib нужен один цвет, поэтому функция get_palette() выбирает
нужный вариант в зависимости от текущей темы.
"""

import tkinter.font
import customtkinter as ctk

# ----- Цвета интерфейса: (светлая тема, тёмная тема) -----
BACKGROUND = ("#F3F4FA", "#0E1120")
SIDEBAR = ("#FFFFFF", "#141832")
CARD = ("#FFFFFF", "#1A1F3D")
CARD_BORDER = ("#E2E5F1", "#272D55")
INPUT_BACKGROUND = ("#F7F8FC", "#11152B")
TEXT = ("#1B1E33", "#E9EBF8")
TEXT_MUTED = ("#6A6F8E", "#9AA1C7")
ACCENT = ("#5B4BDB", "#7C6CF2")
ACCENT_HOVER = ("#4A3BC4", "#6A5AE0")
ACCENT_SOFT = ("#ECE9FF", "#2A2660")
SUCCESS = ("#1E9E6A", "#2ECC8F")
DANGER = ("#D64545", "#FF6B6B")
WARNING = ("#C98A00", "#FFC857")
NAV_HOVER = ("#EEF0FA", "#1F2547")
NAV_ACTIVE = ("#ECE9FF", "#2A2660")

# Палитры для рисунков matplotlib
LIGHT_PALETTE = {
    "bg": "#FFFFFF",
    "panel": "#FFFFFF",
    "text": "#1B1E33",
    "muted": "#6A6F8E",
    "grid": "#DDE1EE",
    "accent": "#5B4BDB",
    "accent_soft": "#DCD7FF",
    "true": "#1E9E6A",
    "false": "#D64545",
    "warning": "#E0A100",
    "node": "#EEF0F8",
    "node_border": "#9AA1C0",
    "node_text": "#1B1E33",
    "edge": "#A9AFC8",
    "edge_strong": "#1B1E33",
    "visited": "#7C6CF2",
    "series": ["#5B4BDB", "#0EA5E9", "#1E9E6A", "#E0A100", "#D64545", "#DB2777", "#14B8A6", "#65A30D", "#F97316", "#64748B"],
    "components": ["#5B4BDB", "#0EA5E9", "#1E9E6A", "#E0A100", "#DB2777", "#14B8A6", "#F97316", "#8B5CF6", "#64748B", "#84CC16"],
    "classes": ["#F1F2F8", "#E7EAF5", "#FCE7E7", "#E4E0FF", "#D3F2E4", "#C5ECDB", "#B2E3CD"],
}

DARK_PALETTE = {
    "bg": "#1A1F3D",
    "panel": "#1A1F3D",
    "text": "#E9EBF8",
    "muted": "#9AA1C7",
    "grid": "#2E3561",
    "accent": "#8B7CFF",
    "accent_soft": "#3A3480",
    "true": "#22B07D",
    "false": "#E85A5A",
    "warning": "#FFC857",
    "node": "#262C55",
    "node_border": "#5A628F",
    "node_text": "#E9EBF8",
    "edge": "#4F5788",
    "edge_strong": "#E9EBF8",
    "visited": "#8B7CFF",
    "series": ["#8B7CFF", "#38BDF8", "#2ECC8F", "#FFC857", "#FF6B6B", "#F472B6", "#2DD4BF", "#A3E635", "#FB923C", "#94A3B8"],
    "components": ["#8B7CFF", "#38BDF8", "#2ECC8F", "#FFC857", "#F472B6", "#2DD4BF", "#FB923C", "#A78BFA", "#94A3B8", "#A3E635"],
    "classes": ["#20264A", "#252C55", "#3A2638", "#2E2A6B", "#1F4A3C", "#22574A", "#276656"],
}

# Предпочтительные шрифты (берётся первый установленный)
PREFERRED_FONTS = ["Segoe UI", "Inter", "SF Pro Text", "Helvetica Neue", "Ubuntu", "DejaVu Sans", "Arial"]
PREFERRED_MONO_FONTS = ["Cascadia Code", "Consolas", "JetBrains Mono", "DejaVu Sans Mono", "Courier New"]

# Выбранные шрифты (заполняются функцией setup_fonts)
FONT_SETTINGS = {"family": "Arial", "mono": "Courier New"}


def setup_fonts(root):
    """Выбирает установленные в системе шрифты. Вызывается после создания окна."""
    families = tkinter.font.families(root)
    for name in PREFERRED_FONTS:
        if name in families:
            FONT_SETTINGS["family"] = name
            break
    for name in PREFERRED_MONO_FONTS:
        if name in families:
            FONT_SETTINGS["mono"] = name
            break


def make_font(size, bold=False):
    """Шрифт интерфейса заданного размера."""
    if bold:
        return ctk.CTkFont(family=FONT_SETTINGS["family"], size=size, weight="bold")
    return ctk.CTkFont(family=FONT_SETTINGS["family"], size=size)


def make_mono_font(size):
    """Моноширинный шрифт (для ввода данных и журнала)."""
    return ctk.CTkFont(family=FONT_SETTINGS["mono"], size=size)


def is_dark_mode():
    return ctk.get_appearance_mode() == "Dark"


def get_palette():
    """Палитра для рисунков matplotlib в текущей теме."""
    if is_dark_mode():
        return DARK_PALETTE
    return LIGHT_PALETTE


def pick_color(color_pair):
    """Выбирает цвет из пары (светлый, тёмный) для текущей темы."""
    if is_dark_mode():
        return color_pair[1]
    return color_pair[0]
