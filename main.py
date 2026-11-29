import os
import webbrowser
from datetime import datetime

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

Window.clearcolor = (0.94, 0.95, 0.97, 1)
Window.softinput_mode = "below_target"


def open_in_chrome(url):
    """Android par link ko seedha Chrome (ya default browser) me open karta hai."""
    try:
        from jnius import autoclass

        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        Intent = autoclass("android.content.Intent")
        Uri = autoclass("android.net.Uri")

        activity = PythonActivity.mActivity
        uri = Uri.parse(url)

        try:
            intent = Intent(Intent.ACTION_VIEW, uri)
            intent.setPackage("com.android.chrome")
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            activity.startActivity(intent)
            return
        except Exception:
            intent = Intent(Intent.ACTION_VIEW, uri)
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            activity.startActivity(intent)
            return
    except Exception:
        webbrowser.open(url)


def find_hindi_font():
    # 1. App ke folder me custom .ttf font check karo
    app_dir = os.path.dirname(os.path.abspath(__file__))
    for name in (
        "NotoSansDevanagari-Regular.ttf",
        "hindi.ttf",
        "Mangal.ttf",
    ):
        local_path = os.path.join(app_dir, name)
        if os.path.exists(local_path):
            return local_path

    # 2. Android ke static Devanagari fonts ko priority do
    system_paths = (
        "/system/fonts/NotoSansDevanagari-Regular.ttf",
        "/system/fonts/NotoSansDevanagariUI-Regular.ttf",
        "/system/fonts/DroidSansDevanagari-Regular.ttf",
        "/system/fonts/Lohit-Devanagari.ttf",
        "/system/fonts/NotoSansDevanagari-VF.ttf",
        "/system/fonts/NotoSansDevanagariUI-VF.ttf",
    )
    for path in system_paths:
        if os.path.exists(path):
            return path

    # 3. /system/fonts me koi bhi Devanagari/Hindi font scan karo
    fonts_dir = "/system/fonts"
    if os.path.isdir(fonts_dir):
        for fname in sorted(os.listdir(fonts_dir)):
            low = fname.lower()
            if ("devanagari" in low or "hindi" in low) and low.endswith((".ttf", ".otf")):
                return os.path.join(fonts_dir, fname)

    return "Roboto"


HINDI_FONT = find_hindi_font()


def calc_years_months(dob, today):
    years = today.year - dob.year
    months = today.month - dob.month
    if today.day < dob.day:
        months -= 1
    if months < 0:
        years -= 1
        months += 12
    return years, months


class StatusBarSpacer(BoxLayout):
    """Upar camera cutout / status bar ke liye poora black strip."""
    def __init__(self, height_dp=38, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = None
        self.height = dp(height_dp)
        with self.canvas.before:
            Color(0, 0, 0, 1)
            self._rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update, size=self._update)

    def _update(self, *args):
        self._rect.pos = self.pos
        self._rect.size = self.size


class CardBox(BoxLayout):
    def __init__(self, bg_color=(1, 1, 1, 1), border_color=None, radius=14, **kwargs):
        super().__init__(**kwargs)
        self._radius = dp(radius)
        self._border_color = border_color
        with self.canvas.before:
            if border_color:
                Color(*border_color)
                self._brect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])
            Color(*bg_color)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])
        self.bind(pos=self._update, size=self._update)

    def _update(self, *args):
        if self._border_color:
            self._brect.pos = self.pos
            self._brect.size = self.size
            self._rect.pos = (self.x + dp(1), self.y + dp(1))
            self._rect.size = (max(0, self.width - dp(2)), max(0, self.height - dp(2)))
        else:
            self._rect.pos = self.pos
            self._rect.size = self.size


class AccentCard(BoxLayout):
    """Left colored stripe ke saath modern nutrition card."""
    def __init__(self, accent_color=(0.15, 0.39, 0.92, 1), bg_color=(1, 1, 1, 1), **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(0.84, 0.87, 0.92, 1)
            self._border = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(13)])
            Color(*bg_color)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(12)])
            Color(*accent_color)
            self._stripe = RoundedRectangle(
                pos=self.pos,
                size=(dp(7), self.height),
                radius=[dp(12), 0, 0, dp(12)],
            )
        self.bind(pos=self._update, size=self._update)

    def _update(self, *args):
        self._border.pos = self.pos
        self._border.size = self.size
        self._bg.pos = (self.x + dp(1), self.y + dp(1))
        self._bg.size = (max(0, self.width - dp(2)), max(0, self.height - dp(2)))
        self._stripe.pos = (self.x + dp(1), self.y + dp(1))
        self._stripe.size = (dp(7), max(0, self.height - dp(2)))


class RoundedButton(Button):
    def __init__(
        self,
        bg_color=(0.15, 0.39, 0.92, 1),
        pressed_color=None,
        border_color=None,
        radius=12,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self._bg_normal = bg_color
        self._bg_pressed = pressed_color or tuple(
            max(0, c * 0.82) if i < 3 else c for i, c in enumerate(bg_color)
        )
        self._radius = dp(radius)
        self._border_color = border_color

        with self.canvas.before:
            if border_color:
                Color(*border_color)
                self._brect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])
            self._col = Color(*self._bg_normal)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])

        self.bind(pos=self._update, size=self._update, state=self._on_state)

    def _update(self, *args):
        if self._border_color:
            self._brect.pos = self.pos
            self._brect.size = self.size
            self._rect.pos = (self.x + dp(1.5), self.y + dp(1.5))
            self._rect.size = (max(0, self.width - dp(3)), max(0, self.height - dp(3)))
        else:
            self._rect.pos = self.pos
            self._rect.size = self.size

    def _on_state(self, instance, value):
        self._col.rgba = self._bg_pressed if value == "down" else self._bg_normal


class DigitInput(TextInput):
    def __init__(self, max_len=2, next_widget=None, on_done=None, **kwargs):
        super().__init__(**kwargs)
        self.max_len = max_len
        self.next_widget = next_widget
        self.on_done = on_done
        self._jump_ev = None
        self.input_filter = "int"
        self.input_type = "number"
        self.multiline = False
        self.write_tab = False
        self.halign = "center"
        self.font_size = sp(22)
        self.padding = [dp(6), dp(14), dp(6), dp(10)]
        self.bind(on_text_validate=self._on_enter)

    def cancel_jump(self):
        if self._jump_ev is not None:
            self._jump_ev.cancel()
            self._jump_ev = None

    def insert_text(self, substring, from_undo=False):
        self.cancel_jump()
        digits = "".join(c for c in substring if c.isdigit())
        allowed = self.max_len - len(self.text)
        if allowed <= 0:
            return
        digits = digits[:allowed]
        super().insert_text(digits, from_undo=from_undo)
        if len(self.text) == self.max_len and self.focus:
            self._jump_ev = Clock.schedule_once(lambda dt: self._move_next(), 0.12)

    def _on_enter(self, *args):
        self.cancel_jump()
        self._move_next()

    def _move_next(self):
        self._jump_ev = None
        if not self.focus:
            return
        if self.next_widget is not None:
            self.focus = False
            self.next_widget.focus = True
        elif self.on_done is not None:
            self.focus = False
            self.on_done()


class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        outer.add_widget(StatusBarSpacer(height_dp=38))

        root = BoxLayout(orientation="vertical", padding=dp(18), spacing=dp(14))

        # App Title Header (Dark sleek banner, Logout removed)
        header_card = CardBox(
            orientation="vertical",
            bg_color=(0.06, 0.09, 0.16, 1),
            border_color=(0.20, 0.45, 0.90, 1),
            radius=16,
            size_hint_y=None,
            height=dp(90),
            padding=[dp(16), dp(14), dp(16), dp(14)],
            spacing=dp(4),
        )
        header_card.add_widget(
            Label(
                text="ANJU RANI 03 HOME",
                bold=True,
                font_size=sp(22),
                color=(1, 1, 1, 1),
            )
        )
        header_card.add_widget(
            Label(
                text="Anganwadi Quick Tools",
                font_size=sp(13),
                color=(0.62, 0.72, 0.88, 1),
            )
        )
        root.add_widget(header_card)

        # Menu Buttons
        root.add_widget(
            self.make_menu_btn(
                "NutriDOB",
                "Age & Nutrition Calculator",
                self.go_nutridob,
                bg_color=(0.12, 0.36, 0.88, 1),
                title_hex="#ffffff",
                sub_hex="#dbeafe",
            )
        )
        root.add_widget(
            self.make_menu_btn(
                "Saturday Paper",
                "Shanivar Paper - Rocket Learning Quiz",
                lambda x: open_in_chrome("https://lilyogis.in/quizzes/quiz-phone-form/966/249655"),
                bg_color=(1, 1, 1, 1),
                border_color=(0.82, 0.86, 0.92, 1),
            )
        )
        root.add_widget(
            self.make_menu_btn(
                "PMMVY",
                "Pradhan Mantri Matru Vandana Yojana",
                lambda x: open_in_chrome("https://pmmvy.wcd.gov.in/"),
                bg_color=(1, 1, 1, 1),
                border_color=(0.82, 0.86, 0.92, 1),
            )
        )
        root.add_widget(
            self.make_menu_btn(
                "Poshan Abhiyan",
                "Poshan Login Portal",
                lambda x: open_in_chrome("https://poshanabhiyaan.gov.in/login"),
                bg_color=(1, 1, 1, 1),
                border_color=(0.82, 0.86, 0.92, 1),
            )
        )

        root.add_widget(Label())  # Spacer
        outer.add_widget(root)
        self.add_widget(outer)

    def make_menu_btn(
        self,
        title,
        subtitle,
        callback,
        bg_color=(1, 1, 1, 1),
        border_color=None,
        title_hex="#0f172a",
        sub_hex="#64748b",
    ):
        t_sz = int(sp(18))
        s_sz = int(sp(13))
        btn = RoundedButton(
            text=f"[b][size={t_sz}][color={title_hex}]{title}[/color][/size][/b]\n"
                 f"[size={s_sz}][color={sub_hex}]{subtitle}[/color][/size]",
            markup=True,
            halign="left",
            valign="middle",
            size_hint_y=None,
            height=dp(72),
            bg_color=bg_color,
            border_color=border_color,
            radius=14,
        )
        btn.bind(size=lambda inst, sz: setattr(inst, "text_size", (sz[0] - dp(34), sz[1])))
        btn.bind(on_release=callback)
        return btn

    def go_nutridob(self, instance):
        self.manager.transition.direction = "left"
        self.manager.current = "nutridob"


class NutriDOBScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        outer.add_widget(StatusBarSpacer(height_dp=38))

        root = BoxLayout(orientation="vertical", padding=dp(15), spacing=dp(11))

        # Top Bar: Bold/Menacing Dark Back Button + Page Title
        top_bar = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(10))
        back_btn = RoundedButton(
            text="<<  BACK",
            font_size=sp(15),
            bold=True,
            size_hint=(None, 1),
            width=dp(112),
            bg_color=(0.06, 0.08, 0.12, 1),
            pressed_color=(0.18, 0.22, 0.30, 1),
            border_color=(0.24, 0.54, 0.98, 1),
            color=(1, 1, 1, 1),
            radius=10,
        )
        back_btn.bind(on_release=self.go_back)

        title_pill = CardBox(
            bg_color=(0.86, 0.93, 1.0, 1),
            border_color=(0.70, 0.83, 0.98, 1),
            radius=10,
        )
        title_pill.add_widget(
            Label(
                text="NutriDOB Calculator",
                bold=True,
                font_size=sp(17),
                color=(0.07, 0.20, 0.44, 1),
            )
        )

        top_bar.add_widget(back_btn)
        top_bar.add_widget(title_pill)
        root.add_widget(top_bar)

        # Input Container Card
        input_card = CardBox(
            orientation="vertical",
            bg_color=(1, 1, 1, 1),
            border_color=(0.84, 0.87, 0.92, 1),
            radius=14,
            size_hint_y=None,
            height=dp(154),
            padding=dp(12),
            spacing=dp(8),
        )

        # Labels row
        lbl_row = BoxLayout(size_hint_y=None, height=dp(20), spacing=dp(8))
        lbl_row.add_widget(Label(text="DD", bold=True, font_size=sp(13), color=(0.35, 0.40, 0.48, 1), size_hint_x=0.28))
        lbl_row.add_widget(Label(text="MM", bold=True, font_size=sp(13), color=(0.35, 0.40, 0.48, 1), size_hint_x=0.28))
        lbl_row.add_widget(Label(text="YYYY", bold=True, font_size=sp(13), color=(0.35, 0.40, 0.48, 1), size_hint_x=0.44))
        lbl_row.add_widget(Label(text="", size_hint_x=None, width=dp(48)))
        input_card.add_widget(lbl_row)

        # DOB Inputs + Side Cut (X) Button
        dob_box = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        self.y_input = DigitInput(max_len=4, hint_text="YYYY", size_hint_x=0.44, on_done=lambda: self.calculate(None))
        self.m_input = DigitInput(max_len=2, hint_text="MM", size_hint_x=0.28, next_widget=self.y_input)
        self.d_input = DigitInput(max_len=2, hint_text="DD", size_hint_x=0.28, next_widget=self.m_input)

        clear_btn = RoundedButton(
            text="X",
            font_size=sp(19),
            bold=True,
            size_hint=(None, 1),
            width=dp(48),
            bg_color=(0.88, 0.24, 0.26, 1),
            color=(1, 1, 1, 1),
            radius=10,
        )
        clear_btn.bind(on_release=self.clear_dob)

        dob_box.add_widget(self.d_input)
        dob_box.add_widget(self.m_input)
        dob_box.add_widget(self.y_input)
        dob_box.add_widget(clear_btn)
        input_card.add_widget(dob_box)

        # Calculate Button
        calc_btn = RoundedButton(
            text="CALCULATE",
            font_size=sp(17),
            bold=True,
            size_hint_y=None,
            height=dp(48),
            bg_color=(0.12, 0.36, 0.88, 1),
            color=(1, 1, 1, 1),
            radius=10,
        )
        calc_btn.bind(on_release=self.calculate)
        input_card.add_widget(calc_btn)

        root.add_widget(input_card)

        # Age Result Card (Highlight Banner)
        result_card = CardBox(
            orientation="vertical",
            bg_color=(0.90, 0.98, 0.93, 1),
            border_color=(0.52, 0.84, 0.65, 1),
            radius=14,
            size_hint_y=None,
            height=dp(64),
            padding=[dp(12), dp(8), dp(12), dp(8)],
        )
        self.result_lbl = Label(
            text="Age: --",
            font_size=sp(20),
            bold=True,
            color=(0.05, 0.32, 0.16, 1),
        )
        self.months_lbl = Label(
            text="Enter DOB to view nutrition chart",
            font_size=sp(13),
            color=(0.18, 0.45, 0.28, 1),
        )
        result_card.add_widget(self.result_lbl)
        result_card.add_widget(self.months_lbl)
        root.add_widget(result_card)

        # Scrollable Nutrition Cards
        scroll = ScrollView(do_scroll_x=False)
        self.cards_box = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            padding=[0, dp(2), 0, dp(16)],
            size_hint_y=None,
        )
        self.cards_box.bind(minimum_height=self.cards_box.setter("height"))
        scroll.add_widget(self.cards_box)
        root.add_widget(scroll)

        self.show_placeholder()
        outer.add_widget(root)
        self.add_widget(outer)

    def clear_dob(self, instance):
        for field in (self.d_input, self.m_input, self.y_input):
            field.cancel_jump()
            field.focus = False
            field.text = ""
        self.result_lbl.text = "Age: --"
        self.months_lbl.text = "Enter DOB to view nutrition chart"
        self.show_placeholder()
        Clock.schedule_once(lambda dt: setattr(self.d_input, "focus", True), 0.1)

    def show_placeholder(self):
        self.cards_box.clear_widgets()
        card = CardBox(
            orientation="vertical",
            bg_color=(1, 1, 1, 1),
            border_color=(0.86, 0.89, 0.93, 1),
            radius=13,
            padding=dp(16),
            size_hint_y=None,
            height=dp(68),
        )
        card.add_widget(
            Label(
                text="Enter Date of Birth and tap CALCULATE",
                font_size=sp(15),
                color=(0.42, 0.47, 0.54, 1),
            )
        )
        self.cards_box.add_widget(card)

    def go_back(self, instance):
        self.manager.transition.direction = "right"
        self.manager.current = "home"

    def calculate(self, instance):
        try:
            d = int(self.d_input.text.strip())
            m = int(self.m_input.text.strip())
            y = int(self.y_input.text.strip())
            dob = datetime(y, m, d)
            today = datetime.today()

            if dob.year < 1900 or dob > today:
                raise ValueError("Invalid date")

            years, rem_months = calc_years_months(dob, today)
            total_months = years * 12 + rem_months

            self.result_lbl.text = f"{years} Years  {rem_months} Months"
            self.months_lbl.text = f"Total Age: {total_months} months"
            self.render_nutrition(self.get_nutrition_items(total_months))
        except Exception:
            lbl = Label(
                text="Please enter valid DD, MM and YYYY\n(Example: 15  08  2023)",
                font_size=sp(16),
                halign="center",
            )
            popup = Popup(
                title="Invalid Date",
                title_size=sp(18),
                content=lbl,
                size_hint=(0.85, 0.28),
            )
            popup.open()

    def render_nutrition(self, items):
        self.cards_box.clear_widgets()
        for category, eng_val, hin_val, accent_color in items:
            card = AccentCard(
                accent_color=accent_color,
                orientation="vertical",
                padding=[dp(18), dp(12), dp(14), dp(12)],
                spacing=dp(4),
                size_hint_y=None,
            )
            card.bind(minimum_height=card.setter("height"))

            tag_lbl = Label(
                text=category,
                font_size=sp(12),
                bold=True,
                color=accent_color,
                halign="left",
                valign="top",
                size_hint_y=None,
            )
            tag_lbl.bind(
                width=lambda inst, w: setattr(inst, "text_size", (w, None)),
                texture_size=lambda inst, ts: setattr(inst, "height", ts[1] + dp(2)),
            )

            eng_lbl = Label(
                text=eng_val,
                font_size=sp(17),
                bold=True,
                color=(0.08, 0.12, 0.18, 1),
                halign="left",
                valign="top",
                size_hint_y=None,
            )
            eng_lbl.bind(
                width=lambda inst, w: setattr(inst, "text_size", (w, None)),
                texture_size=lambda inst, ts: setattr(inst, "height", ts[1] + dp(2)),
            )

            hin_lbl = Label(
                text=hin_val,
                font_name=HINDI_FONT,
                font_size=sp(16),
                color=(0.26, 0.32, 0.40, 1),
                halign="left",
                valign="top",
                size_hint_y=None,
            )
            hin_lbl.bind(
                width=lambda inst, w: setattr(inst, "text_size", (w, None)),
                texture_size=lambda inst, ts: setattr(inst, "height", ts[1] + dp(4)),
            )

            card.add_widget(tag_lbl)
            card.add_widget(eng_lbl)
            card.add_widget(hin_lbl)
            self.cards_box.add_widget(card)

    def get_nutrition_items(self, m):
        green = (0.06, 0.62, 0.40, 1)
        blue = (0.14, 0.40, 0.90, 1)
        orange = (0.90, 0.48, 0.06, 1)
        purple = (0.48, 0.24, 0.82, 1)

        if m < 6:
            return [
                ("NUTRITION  •  0 - 6 MONTHS", "Milk only", "पोषण: केवल दूध", green),
                ("SUPPLEMENTS", "Mother's milk / formula milk", "पूरक आहार: माँ का दूध / फ़ॉर्मूला दूध", blue),
                ("IDEAL WEIGHT", "3 - 7 kg", "वजन: 3 - 7 किलोग्राम", orange),
                ("IDEAL HEIGHT", "50 - 65 cm", "लंबाई: 50 - 65 सेमी", purple),
            ]
        elif m < 12:
            return [
                ("NUTRITION  •  6 - 12 MONTHS", "Milk and soft home made food", "पोषण: दूध और नरम घर का भोजन", green),
                ("SUPPLEMENTS", "Mashed dal, rice", "पूरक आहार: मसली हुई दाल, चावल", blue),
                ("IDEAL WEIGHT", "7 - 10 kg", "वजन: 7 - 10 किलोग्राम", orange),
                ("IDEAL HEIGHT", "65 - 75 cm", "लंबाई: 65 - 75 सेमी", purple),
            ]
        elif m < 60:
            return [
                ("NUTRITION  •  1 - 5 YEARS", "Home made food", "पोषण: घर का बना भोजन", green),
                ("SUPPLEMENTS", "Dal, roti, milk", "पूरक आहार: दाल, रोटी, दूध", blue),
                ("IDEAL WEIGHT", "9 - 18 kg", "वजन: 9 - 18 किलोग्राम", orange),
                ("IDEAL HEIGHT", "75 - 110 cm", "लंबाई: 75 - 110 सेमी", purple),
            ]
        else:
            return [
                ("NUTRITION  •  5+ YEARS", "Regular healthy home food", "पोषण: नियमित स्वस्थ घर का भोजन", green),
                ("SUPPLEMENTS", "Dal, roti, vegetables", "पूरक आहार: दाल, रोटी, सब्ज़ी", blue),
                ("IDEAL WEIGHT", "18 kg and above", "वजन: 18 किलोग्राम या अधिक", orange),
                ("IDEAL HEIGHT", "110 cm and above", "लंबाई: 110 सेमी या अधिक", purple),
            ]


class NutriDOBApp(App):
    def build(self):
        self.title = "NutriDOB - Anganwadi Tool"
        self.sm = ScreenManager()
        self.sm.add_widget(HomeScreen(name="home"))
        self.sm.add_widget(NutriDOBScreen(name="nutridob"))
        Window.bind(on_keyboard=self.on_back_button)
        return self.sm

    def on_back_button(self, window, key, *args):
        if key == 27:
            if self.sm.current != "home":
                self.sm.transition.direction = "right"
                self.sm.current = "home"
                return True
        return False


if __name__ == "__main__":
    NutriDOBApp().run()
