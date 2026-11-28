import os
import webbrowser
from datetime import datetime
from dateutil.relativedelta import relativedelta

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.core.window import Window

Window.clearcolor = (0.96, 0.96, 0.96, 1)

# Android system Hindi font check taaki Hindi text sahi dikhe
HINDI_FONT = "/system/fonts/NotoSansDevanagari-Regular.ttf"
FONT_NAME = HINDI_FONT if os.path.exists(HINDI_FONT) else "Roboto"


class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=15, spacing=12)

        # Top Bar
        top_bar = BoxLayout(size_hint_y=None, height=50, spacing=10)
        title_lbl = Label(
            text="ANJU RANI 03 HOME",
            bold=True,
            font_size="18sp",
            color=(1, 1, 1, 1),
        )
        top_header = BoxLayout(size_hint_y=None, height=60, padding=10)
        top_header.add_widget(title_lbl)

        # Header background color via Button disabled trick for simplicity
        header_btn = Button(
            text="ANJU RANI 03 HOME",
            bold=True,
            font_size="18sp",
            background_normal="",
            background_color=(0.07, 0.09, 0.15, 1),
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=65,
        )

        logout_btn = Button(
            text="Logout",
            size_hint=(None, None),
            size=(100, 40),
            pos_hint={"right": 1},
            background_normal="",
            background_color=(0.61, 0.64, 0.69, 1),
            color=(0, 0, 0, 1),
        )
        logout_btn.bind(on_release=self.show_logout)

        root.add_widget(logout_btn)
        root.add_widget(header_btn)

        # Menu Buttons
        root.add_widget(self.make_btn("NutriDOB", self.go_nutridob))
        root.add_widget(
            self.make_btn("CRID", lambda x: webbrowser.open("https://cridverify.edisha.gov.in/"))
        )
        root.add_widget(
            self.make_btn("PMMVY", lambda x: webbrowser.open("https://pmmvy.wcd.gov.in/"))
        )
        root.add_widget(
            self.make_btn("Poshan Abhiyan", lambda x: webbrowser.open("https://poshanabhiyaan.gov.in/login"))
        )

        root.add_widget(Label())  # Spacer
        self.add_widget(root)

    def make_btn(self, text, callback):
        btn = Button(
            text=text,
            font_size="17sp",
            size_hint_y=None,
            height=58,
            background_normal="",
            background_color=(1, 1, 1, 1),
            color=(0.12, 0.16, 0.2, 1),
        )
        btn.bind(on_release=callback)
        return btn

    def go_nutridob(self, instance):
        self.manager.current = "nutridob"

    def show_logout(self, instance):
        popup = Popup(
            title="Logout",
            content=Label(text="Logged out"),
            size_hint=(0.7, 0.3),
        )
        popup.open()


class NutriDOBScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=15, spacing=10)

        # Back button
        back_btn = Button(
            text="<- Back",
            size_hint=(None, None),
            size=(100, 42),
            background_normal="",
            background_color=(0.85, 0.85, 0.85, 1),
            color=(0, 0, 0, 1),
        )
        back_btn.bind(on_release=self.go_back)
        root.add_widget(back_btn)

        # Title
        header = Button(
            text="NutriDOB",
            bold=True,
            font_size="18sp",
            size_hint_y=None,
            height=50,
            background_normal="",
            background_color=(0.89, 0.95, 0.99, 1),
            color=(0.12, 0.16, 0.2, 1),
        )
        root.add_widget(header)

        # DOB Inputs (DD MM YYYY)
        dob_box = BoxLayout(size_hint_y=None, height=55, spacing=10)
        self.d_input = TextInput(
            hint_text="DD",
            input_filter="int",
            multiline=False,
            halign="center",
            font_size="18sp",
        )
        self.m_input = TextInput(
            hint_text="MM",
            input_filter="int",
            multiline=False,
            halign="center",
            font_size="18sp",
        )
        self.y_input = TextInput(
            hint_text="YYYY",
            input_filter="int",
            multiline=False,
            halign="center",
            font_size="18sp",
        )
        dob_box.add_widget(self.d_input)
        dob_box.add_widget(self.m_input)
        dob_box.add_widget(self.y_input)
        root.add_widget(dob_box)

        # Calculate Button
        calc_btn = Button(
            text="Calculate",
            font_size="17sp",
            bold=True,
            size_hint_y=None,
            height=50,
            background_normal="",
            background_color=(0.15, 0.39, 0.92, 1),
            color=(1, 1, 1, 1),
        )
        calc_btn.bind(on_release=self.calculate)
        root.add_widget(calc_btn)

        # Age Result Label
        self.result_lbl = Label(
            text="Age: --",
            font_size="17sp",
            bold=True,
            size_hint_y=None,
            height=45,
            color=(0.12, 0.16, 0.2, 1),
        )
        root.add_widget(self.result_lbl)

        # Scrollable Nutrition Info
        scroll = ScrollView()
        self.nutrition_lbl = Label(
            text="Enter DOB and tap Calculate",
            font_name=FONT_NAME,
            font_size="15sp",
            color=(0.12, 0.16, 0.2, 1),
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        self.nutrition_lbl.bind(
            width=lambda *x: setattr(self.nutrition_lbl, "text_size", (self.nutrition_lbl.width - 20, None)),
            texture_size=lambda *x: setattr(self.nutrition_lbl, "height", self.nutrition_lbl.texture_size[1] + 20),
        )
        scroll.add_widget(self.nutrition_lbl)
        root.add_widget(scroll)

        self.add_widget(root)

    def go_back(self, instance):
        self.manager.current = "home"

    def calculate(self, instance):
        try:
            dob = datetime(
                int(self.y_input.text),
                int(self.m_input.text),
                int(self.d_input.text),
            )
            today = datetime.today()
            if dob > today:
                raise ValueError("Future date")
            delta = relativedelta(today, dob)
            months = delta.years * 12 + delta.months

            self.result_lbl.text = f"Age: {delta.years} years {delta.months} months"
            self.nutrition_lbl.text = self.get_nutrition(months)
        except Exception:
            popup = Popup(
                title="Error",
                content=Label(text="Please enter correct DD MM YYYY"),
                size_hint=(0.75, 0.3),
            )
            popup.open()

    def get_nutrition(self, m):
        if m < 6:
            return (
                "Nutrition: Milk only\n"
                "पोषण: केवल दूध\n\n"
                "Supplements: Mother's milk / formula milk\n"
                "पूरक आहार: माँ का दूध / फ़ॉर्मूला दूध\n\n"
                "Weight: 3 - 7 kg\n"
                "वजन: 3 - 7 किलोग्राम\n\n"
                "Height: 50 - 65 cm\n"
                "लंबाई: 50 - 65 सेमी"
            )
        elif m < 12:
            return (
                "Nutrition: Milk and soft home made food\n"
                "पोषण: दूध और नरम घर का भोजन\n\n"
                "Supplements: Mashed dal, rice\n"
                "पूरक आहार: मसली हुई दाल, चावल\n\n"
                "Weight: 7 - 10 kg\n"
                "वजन: 7 - 10 किलोग्राम\n\n"
                "Height: 65 - 75 cm\n"
                "लंबाई: 65 - 75 सेमी"
            )
        elif m < 60:
            return (
                "Nutrition: Home made food\n"
                "पोषण: घर का बना भोजन\n\n"
                "Supplements: Dal, roti, milk\n"
                "पूरक आहार: दाल, रोटी, दूध\n\n"
                "Weight: 9 - 18 kg\n"
                "वजन: 9 - 18 किलोग्राम\n\n"
                "Height: 75 - 110 cm\n"
                "लंबाई: 75 - 110 सेमी"
            )
        else:
            return (
                "Nutrition: Regular healthy home food\n"
                "पोषण: नियमित स्वस्थ घर का भोजन\n\n"
                "Supplements: Dal, roti, vegetables\n"
                "पूरक आहार: दाल, रोटी, सब्ज़ी\n\n"
                "Weight: 18 kg and above\n"
                "वजन: 18 किलोग्राम या अधिक\n\n"
                "Height: 110 cm and above\n"
                "लंबाई: 110 सेमी या अधिक"
            )


class NutriDOBApp(App):
    def build(self):
        self.title = "NutriDOB - Anganwadi Tool"
        sm = ScreenManager()
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(NutriDOBScreen(name="nutridob"))
        return sm


if __name__ == "__main__":
    NutriDOBApp().run()
