import os
import sys

# Принудительное отключение багов графического движка Windows
os.environ['KIVY_RTL'] = '0'

import sqlite3
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import ObjectProperty
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.graphics import Color, Rectangle

DB_PATH = os.path.join(os.path.dirname(__file__), 'calc_history.db')


class MenuScreen(Screen):
    pass


class HistoryItem(BoxLayout):
    def __init__(self, text_line, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = 75
        self.padding = 10

        with self.canvas.before:
            Color(0.14, 0.15, 0.17, 1)
            self.rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_rect, size=self._update_rect)

        from kivy.uix.label import Label
        label = Label(
            text=text_line,
            font_size=15,
            color=(0.9, 0.9, 0.9, 1),
            halign='left',
            valign='middle',
            markup=True
        )
        label.bind(size=label.setter('text_size'))
        self.add_widget(label)

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size


class HistoryScreen(Screen):
    history_list = ObjectProperty(None)

    def on_enter(self, *args):
        self.refresh_history()

    def refresh_history(self):
        if not self.history_list:
            return
        self.history_list.clear_widgets()

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, expression, result, date FROM history ORDER BY id DESC LIMIT 30")
        rows = cursor.fetchall()
        conn.close()

        for item_id, expr, res, date in rows:
            clean_date = date.split(".")[0] if "." in date else date
            text_line = f"[color=66a6ff]{clean_date}[/color]   #{item_id}\n[b]{expr}[/b] = [color=4cd964]{res}[/color]"
            item_card = HistoryItem(text_line=text_line)
            self.history_list.add_widget(item_card)

    def clear_history_db(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM history")
        conn.commit()
        conn.close()
        self.refresh_history()


class CalcScreen(Screen):
    pass


class CalculatorLayout(BoxLayout):
    display = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.init_db()

    def init_db(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expression TEXT,
                result TEXT,
                date DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

    def save_calculation(self, expr, res):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO history (expression, result) VALUES (?, ?)", (expr, res))
        conn.commit()
        conn.close()

    def on_button_press(self, button_text):
        if not self.display:
            return
        current_text = self.display.text

        if button_text == 'C':
            self.display.text = '0'
        elif button_text == 'DEL':
            if current_text not in ('0', 'Error') and len(current_text) > 1:
                self.display.text = current_text[:-1]
            else:
                self.display.text = '0'
        elif button_text == '=':
            if current_text == 'Error':
                return
            try:
                expr = current_text
                res = str(eval(expr))
                if res.endswith('.0'):
                    res = res[:-2]
                self.display.text = res
                self.save_calculation(expr, res)
            except Exception:
                self.display.text = 'Error'
        else:
            if current_text in ('0', 'Error'):
                if button_text in ('+', '-', '*', '/', '.'):
                    self.display.text = '0' + button_text
                else:
                    self.display.text = button_text
            else:
                if button_text in ('+', '-', '*', '/', '.') and current_text[-1] in ('+', '-', '*', '/', '.'):
                    self.display.text = current_text[:-1] + button_text
                else:
                    self.display.text = current_text + button_text


class CalculatorApp(App):
    def build(self):
        self.title = "Calculator"
        from kivy.lang import Builder
        if not Builder.files:
            if hasattr(sys, '_MEIPASS'):
                kv_path = os.path.join(sys._MEIPASS, 'calculator.kv')
            else:
                kv_path = 'calculator.kv'
            Builder.load_file(kv_path)

        sm = ScreenManager()
        sm.add_widget(MenuScreen(name='menu'))
        sm.add_widget(CalcScreen(name='calc'))
        sm.add_widget(HistoryScreen(name='history'))
        return sm


if __name__ == '__main__':
    CalculatorApp().run()
