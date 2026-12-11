"""
Панель пошагового просмотра: кнопки «в начало», «назад», «пуск»,
«вперёд», «в конец», ползунок и выбор скорости.
"""

import customtkinter as ctk

from app import theme

SPEEDS = {"Медленно": 1200, "Нормально": 600, "Быстро": 200}


class StepPlayer(ctk.CTkFrame):

    def __init__(self, master, on_step_change):
        super().__init__(master, fg_color=theme.CARD, corner_radius=12,
                         border_width=1, border_color=theme.CARD_BORDER)
        self.on_step_change = on_step_change
        self.step_count = 0
        self.current = 0
        self.playing = False
        self.after_id = None

        self.first_button = self.make_button("«", self.go_first, 36)
        self.previous_button = self.make_button("‹", self.go_previous, 36)
        self.play_button = self.make_button("Пуск", self.toggle_play, 80)
        self.play_button.configure(fg_color=theme.ACCENT, hover_color=theme.ACCENT_HOVER, text_color="#FFFFFF")
        self.next_button = self.make_button("›", self.go_next, 36)
        self.last_button = self.make_button("»", self.go_last, 36)

        self.slider = ctk.CTkSlider(self, from_=0, to=1, number_of_steps=1, command=self.on_slider,
                                    button_color=theme.ACCENT, progress_color=theme.ACCENT,
                                    button_hover_color=theme.ACCENT_HOVER)
        self.slider.set(0)
        self.slider.pack(side="left", fill="x", expand=True, padx=12)

        self.step_label = ctk.CTkLabel(self, text="Шаг 0 из 0", font=theme.make_font(12),
                                       text_color=theme.TEXT_MUTED, width=110)
        self.step_label.pack(side="left", padx=(0, 6))

        self.speed_menu = ctk.CTkOptionMenu(self, values=["Медленно", "Нормально", "Быстро"], width=120,
                                            font=theme.make_font(12), fg_color=theme.INPUT_BACKGROUND,
                                            button_color=theme.ACCENT, button_hover_color=theme.ACCENT_HOVER,
                                            text_color=theme.TEXT)
        self.speed_menu.set("Нормально")
        self.speed_menu.pack(side="left", padx=(0, 10), pady=8)

    def make_button(self, text, command, width):
        button = ctk.CTkButton(self, text=text, width=width, height=30, corner_radius=8,
                               font=theme.make_font(14, True), fg_color=theme.INPUT_BACKGROUND,
                               hover_color=theme.NAV_HOVER, text_color=theme.TEXT, command=command)
        button.pack(side="left", padx=(8, 0), pady=8)
        return button

    def set_step_count(self, count, start_index):
        """Задаёт число шагов и переходит к шагу start_index."""
        self.stop()
        self.step_count = count
        steps_for_slider = max(1, count - 1)
        self.slider.configure(from_=0, to=steps_for_slider, number_of_steps=steps_for_slider)
        self.go_to(start_index)

    def go_to(self, index):
        if self.step_count == 0:
            self.current = 0
            self.step_label.configure(text="Шаг 0 из 0")
            return
        if index < 0:
            index = 0
        if index > self.step_count - 1:
            index = self.step_count - 1
        self.current = index
        self.slider.set(index)
        self.step_label.configure(text="Шаг " + str(index + 1) + " из " + str(self.step_count))
        self.on_step_change(index)

    def on_slider(self, value):
        index = int(round(value))
        if index != self.current:
            self.go_to(index)

    def go_first(self):
        self.stop()
        self.go_to(0)

    def go_previous(self):
        self.stop()
        self.go_to(self.current - 1)

    def go_next(self):
        self.stop()
        self.go_to(self.current + 1)

    def go_last(self):
        self.stop()
        self.go_to(self.step_count - 1)

    def toggle_play(self):
        if self.playing:
            self.stop()
            return
        if self.step_count == 0:
            return
        # Если показан последний шаг, воспроизводим сначала
        if self.current >= self.step_count - 1:
            self.go_to(0)
        self.playing = True
        self.play_button.configure(text="Пауза")
        self.schedule_next()

    def schedule_next(self):
        delay = SPEEDS[self.speed_menu.get()]
        self.after_id = self.after(delay, self.play_next)

    def play_next(self):
        self.after_id = None
        if not self.playing:
            return
        if self.current >= self.step_count - 1:
            self.stop()
            return
        self.go_to(self.current + 1)
        self.schedule_next()

    def stop(self):
        self.playing = False
        self.play_button.configure(text="Пуск")
        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None
