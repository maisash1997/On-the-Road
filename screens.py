from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from finance import connect_db, create_tables, get_or_create_category, get_all_categories
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.dropdown import DropDown
from kivy.graphics import Rectangle, Color
from kivy.uix.image import Image
from kivy.uix.behaviors import ButtonBehavior
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.popup import Popup
import sqlite3
from session import logged_in_user
import session
from datetime import datetime
from functools import partial
import json
import os
from kivy.app import App
from headerBar import HeaderBar
from budgetScreen import BudgetManagerDB
from kivy.utils import get_color_from_hex
from kivy.uix.relativelayout import RelativeLayout
from kivy.graphics import Color, RoundedRectangle


class BaseScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # پس‌زمینه
        with self.canvas.before:
            self.bg_color = Color(1, 1, 1, 1)
            self.bg_rect = Rectangle(source="assets/background.png", pos=self.pos, size=self.size)
        self.bind(size=self._update_bg_rect, pos=self._update_bg_rect)

        # لایه‌ی اصلی (برای کنترل دقیق هدر و محتوای صفحه)
        self.base_layout = FloatLayout()

    
        # محتوا
        self.content_layout = FloatLayout(size_hint=(1, None), pos_hint={'top': 0.92})
        self.base_layout.add_widget(self.content_layout)

        self.add_widget(self.base_layout)

    def _update_bg_rect(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

    def update_header_budget(self):
        self.header.update_budget()

#class SplashScreen(BaseScreen):
#    def __init__(self, **kwargs):
#        super().__init__(**kwargs)

#        self.gif = Image(
#            source="assets/intro.gif",
#            anim_delay=0.2,  # سرعت پخش
#            size_hint=(1, 1),
#            allow_stretch=True,
#            keep_ratio=False
#        )
#        self.add_widget(self.gif)

        # نمایش حداقل ۳ ثانیه
#        Clock.schedule_once(self.go_to_welcome, 5)

#    def go_to_welcome(self, dt):
#        self.manager.current = 'welcome'

class WelcomeScreen(BaseScreen):
    def __init__(self, conn=None, user_id=None, **kwargs):
        self.conn = conn
        self.user_id = user_id
        super().__init__(**kwargs)

        # هدر اضافه کن
        self.header = HeaderBar(conn=self.conn, user_id=self.user_id)
        self.header.size_hint = (None, None)
        self.header.size = (220, 50)
        self.header.pos_hint = {'right': 1, 'top': 1}
        self.base_layout.add_widget(self.header)

        # Background image
        bg_image = Image(
            source="assets/background.png",
            size_hint=(1, 1),
            allow_stretch=True,
            keep_ratio=False
        )
        self.add_widget(bg_image)

        # Layout for positioning widgets
        layout = FloatLayout()

        # Van image in the center
        van = Image(
            source="assets/van.png",
            size_hint=(None, None),
            size=(200, 200),
            pos_hint={"center_x": 0.5, "center_y": 0.6}
        )
        layout.add_widget(van)

        # Button to log in
        login_button = Button(
            text="Already on the road?",
            size_hint=(0.6, None),
            height=40,
            pos_hint={"center_x": 0.5, "center_y": 0.35}
        )
        login_button.bind(on_press=self.go_to_main)
        layout.add_widget(login_button)

        # Button to sign up
        signup_button = Button(
            text="Want to join the journey?",
            size_hint=(0.6, None),
            height=40,
            pos_hint={"center_x": 0.5, "center_y": 0.25}
        )
        signup_button.bind(on_press=self.go_to_register)
        layout.add_widget(signup_button)

        self.add_widget(layout)

    def go_to_main(self, instance):
        self.manager.current = 'login'

    def go_to_dreamer(self, instance):
        self.manager.current = 'signup'
    
    def go_to_register(self, instance):
        self.manager.current = 'register'

#class DreamerScreen(BaseScreen):
#    def __init__(self, **kwargs):
#        super().__init__(**kwargs)

        # پس‌زمینه
#        bg = Image(source="assets/background.png", size_hint=(1, 1), allow_stretch=True, keep_ratio=False)
#        self.add_widget(bg)

#        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
#        title = Label(text="Ready to Begin VanLife?", font_size=24, bold=True)
#        layout.add_widget(title)

#        tips = [
#            "Choose your van wisely",
#            "Plan your conversion",
#            "Budget your expenses",
#            "Pack essentials",
#            "Find first destination"
#        ]

#        for tip in tips:
#            layout.add_widget(Label(text=tip, font_size=18))

#        back_btn = Button(
#            text="Back to Welcome",
#            size_hint=(0.5, None),
 #           height=40,
#            pos_hint={"center_x": 0.5}
#        )
#        back_btn.bind(on_press=self.go_back)
#        layout.add_widget(back_btn)

#        self.add_widget(layout)

#    def go_back(self, instance):
#        self.manager.current = 'welcome'

class IconButton(ButtonBehavior, BoxLayout):
    def __init__(self, icon_file, text, callback=None, **kwargs):
        super().__init__(orientation='horizontal', spacing=10, padding=10, **kwargs)
        self.size_hint_y = None
        self.height = 50

        from kivy.uix.image import Image
        from kivy.uix.label import Label

        icon = Image(source=f"assets/{icon_file}", size_hint=(None, None), size=(32, 32))
        label = Label(text=text, halign='left', valign='middle')
        label.bind(size=label.setter('text_size'))

        self.add_widget(icon)
        self.add_widget(label)

        if callback:
            self.bind(on_press=callback)

class MainScreen(BaseScreen):
    def __init__(self, conn=None, user_id=None, **kwargs): 
        self.conn = conn
        self.user_id = user_id
        super().__init__(**kwargs)
       
        self.header = HeaderBar(conn=self.conn, user_id=self.user_id)
        self.header.size_hint = (None, None)
        self.header.size = (220, 50)
        self.header.pos_hint = {'right': 1, 'top': 1}
        self.base_layout.add_widget(self.header)

        # 📌 1. پس‌زمینه
        bg_image = Image(
            source="assets/background.png",
            size_hint=(1, 1),
            allow_stretch=True,
            keep_ratio=False
        )
        self.add_widget(bg_image)

        # 📌 2. لایه شناور برای چیدمان آزاد
        layout = FloatLayout()

        # 📌 3. لوگوی ون در وسط
        van = Image(
            source="assets/van.png",
            size_hint=(None, None),
            size=(220, 220),
            pos_hint={"center_x": 0.5, "center_y": 0.65}
        )
        layout.add_widget(van)

        # 📌 4. گرید برای دکمه‌ها 2 ستونی
        buttons_grid = GridLayout(
            cols=2,
            spacing=15,
            size_hint=(None, None),
            size=(300, 250),
            pos_hint={"center_x": 0.5, "y": 0.05}
        )

        buttons_grid.add_widget(IconButton("Car Repairs.png", "Car Repairs"))
        buttons_grid.add_widget(IconButton("Financial Management.png", "      Financial Management", self.go_to_finance))
        buttons_grid.add_widget(IconButton("Talk to Travelers.png", "Talk to Travelers"))
        buttons_grid.add_widget(IconButton("Camping Map.png", "Camping Map"))
        buttons_grid.add_widget(IconButton("Your Schedule.png", "Your Schedule"))
    

        layout.add_widget(buttons_grid)
        self.add_widget(layout)

        
        back_btn = Button(
            text="Back to Welcome",
            size_hint=(0.5, None),
            height=40,
            pos_hint={"center_x": 0.5}
        )
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

    def go_to_finance(self, instance):
        self.manager.current = 'finance_menu'  # 👈 تغییر مسیر به صفحه منوی مالی


    def go_back(self, instance):
        self.manager.current = 'welcome'    

    def create_icon_button(self, icon_file, text, callback=None):
        box = BoxLayout(orientation='horizontal', spacing=10, size_hint_y=None, height=50)

        icon = Image(source=f"assets/{icon_file}", size_hint=(None, None), size=(32, 32))
        label = Label(text=text, halign='left', valign='middle')
        label.bind(size=label.setter('text_size'))

        box.add_widget(icon)
        box.add_widget(label)

        btn = Button(background_normal='', background_color=(1, 1, 1, 0))  # دکمه نامرئی
        btn.add_widget(box)
        if callback:
            btn.bind(on_press=callback)
        return btn

class FinanceMenuScreen(BaseScreen):
    def __init__(self, conn, user_id, **kwargs):
        self.conn = conn
        self.user_id = user_id
        super().__init__(**kwargs)

        self.header = HeaderBar(conn=self.conn, user_id=self.user_id)
        self.header.size_hint = (None, None)
        self.header.size = (220, 50)
        self.header.pos_hint = {'right': 1, 'top': 1}
        self.base_layout.add_widget(self.header)

        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)

        title = Label(text="Financial Management", font_size=24)
        layout.add_widget(title)
        
        # صفحه ی Financial Management
        btn_show = Button(text="Show Expenses", size_hint_y=None, height=50)
        btn_add = Button(text="Add Expenses", size_hint_y=None, height=50)
        btn_predict = Button(text=" Predict Expenses", size_hint_y=None, height=50)
        btn_dashboard = Button(text="Dashboard", size_hint_y=None, height=50)
        btn_back = Button(text="Back to Main", size_hint_y=None, height=50)

        btn_show.bind(on_press=self.go_to_finance)
        btn_add.bind(on_press=self.go_to_add)
        btn_predict.bind(on_press=self.go_to_predict)
        btn_dashboard.bind(on_press=self.go_to_dashboard)
        btn_back.bind(on_press=self.go_to_main)

        layout.add_widget(btn_show)
        layout.add_widget(btn_add)
        layout.add_widget(btn_predict)
        layout.add_widget(btn_dashboard)
        layout.add_widget(btn_back)

        self.base_layout.add_widget(layout)

    def go_to_finance(self, instance):
        self.manager.current = 'finance'

    def go_to_add(self, instance):
        self.manager.current = 'add_expense'

    def go_to_predict(self, instance):
        self.manager.current = 'predict'
        
    def go_to_dashboard(self, instance):
        self.manager.current = 'dashboard'

    def go_to_main(self, instance):
        self.manager.current = 'main'    

class ShowExpensesScreen(BaseScreen):
    def __init__(self, conn, user_id, **kwargs):
        self.conn = conn
        self.user_id = user_id
        super().__init__(**kwargs)

        self.expanded_category = None

        # افزودن دکمه برگشت به منوی مالی
        back_btn = Button(text="Back", size_hint=(None, None), size=(100, 40))
        back_btn.bind(on_press=self.go_back)
        self.content_layout.add_widget(back_btn)


        # عنوان صفحه
        self.content_layout.add_widget(Label(text="Expenses List", font_size=24, size_hint=(1, None), height=40))

        self.content_layout = BoxLayout(orientation='vertical', padding=20, spacing=10)
        self.base_layout.add_widget(self.content_layout)

        # اطمینان از وجود هدر و اتصال تعامل
        self.header = HeaderBar(conn=self.conn, user_id=self.user_id)
        self.header.size_hint = (None, None)
        self.header.size = (220, 50)
        self.header.pos_hint = {'right': 1, 'top': 1}
        self.base_layout.add_widget(self.header)

        # بارگذاری دسته‌بندی‌ها از دیتابیس
        self.categories = get_all_categories(self.conn)

        # فیلتر دسته‌بندی
        #self.selected_category = None
        #self.category_dropdown = DropDown()
        #for cat in ["All"] + self.categories:
        #    btn = Button(text=cat, size_hint_y=None, height=44)
        #    btn.bind(on_release=lambda btn: self.select_category(btn.text))
        #    self.category_dropdown.add_widget(btn)
        #self.category_button = Button(text="Select Category", size_hint=(0.7, None), height=44)
        #self.category_button.bind(on_release=self.category_dropdown.open)
        #self.content_layout.add_widget(self.category_button)

        # فیلتر ماه
        self.selected_month = None
        months = [
            "01 - January", "02 - February", "03 - March", "04 - April",
            "05 - May", "06 - June", "07 - July", "08 - August",
            "09 - September", "10 - October", "11 - November", "12 - December"
        ]
        self.month_dropdown = DropDown()
        for month in months:
            btn = Button(text=month, size_hint_y=None, height=44)
            btn.bind(on_release=lambda btn: self.select_month(btn.text))
            self.month_dropdown.add_widget(btn)
        self.month_button = Button(text="Select Month", size_hint=(0.7, None), height=44)
        self.month_button.bind(on_release=self.month_dropdown.open)
        self.content_layout.add_widget(self.month_button)

        # فیلتر سال
        self.selected_year = None
        years = ["2023", "2024", "2025"]
        self.year_dropdown = DropDown()
        for year in years:
            btn = Button(text=year, size_hint_y=None, height=44)
            btn.bind(on_release=lambda btn: self.select_year(btn.text))
            self.year_dropdown.add_widget(btn)
        self.year_button = Button(text="Select Year", size_hint=(0.7, None), height=44)
        self.year_button.bind(on_release=self.year_dropdown.open)
        self.content_layout.add_widget(self.year_button)

        # لیست هزینه‌ها داخل ScrollView
        self.scroll = ScrollView()
        self.expenses_layout = GridLayout(cols=1, size_hint_y=None, spacing=10)
        self.expenses_layout.bind(minimum_height=self.expenses_layout.setter('height'))
        
        self.scroll.add_widget(self.expenses_layout)
        self.content_layout.add_widget(self.scroll)

        

        # بارگذاری داده‌ها
        self.load_expenses()

    def go_back(self, instance):
        self.manager.current = "finance_menu"

    # توابع انتخاب فیلترها
    #def select_category(self, cat_text):
    #    self.category_dropdown.dismiss()
    #    self.selected_category = None if cat_text == "All" else cat_text
    #    self.category_button.text = f"Category: {cat_text}"
     #   self.load_expenses()

    def select_month(self, month_text):
        self.month_dropdown.dismiss()
        self.selected_month = month_text.split(" - ")[0]
        self.month_button.text = f"Month: {month_text}"
        self.load_expenses()

    def select_year(self, year_text):
        self.year_dropdown.dismiss()
        self.selected_year = year_text
        self.year_button.text = f"Year: {year_text}"
        self.load_expenses()

    # بارگذاری هزینه‌ها از دیتابیس و نمایش
    def load_expenses(self):
        self.expenses_layout.clear_widgets()
        cursor = self.conn.cursor()
        user_id = self.user_id

        if not user_id:
            self.expenses_layout.add_widget(Label(text="No user logged in."))
            return

        # فیلترها
        filters = "WHERE e.user_id = ?"
        params = [user_id]
        if self.selected_year:
            filters += " AND strftime('%Y', e.date) = ?"
            params.append(self.selected_year)
        if self.selected_month:
            filters += " AND strftime('%m', e.date) = ?"
            params.append(self.selected_month)

        # اگر دسته‌ای باز نشده → نمایش مجموع هزینه‌ها بر اساس دسته
        if self.expanded_category is None:
            query = f'''
                SELECT c.name, SUM(e.amount)
                FROM expenses e
                JOIN categories c ON e.category_id = c.id
                {filters}
                GROUP BY c.name
                ORDER BY SUM(e.amount) DESC
            '''
            cursor.execute(query, params)
            rows = cursor.fetchall()

            if not rows:
                self.expenses_layout.add_widget(Label(text="No expenses found."))
                return

            for cat_name, total in rows:
                card = RelativeLayout(
                size_hint=(None, None),
                size=(Window.width * 0.5, 60),
                pos_hint={'center_x': 0.1}
            )
                with card.canvas.before:
                    Color(*get_color_from_hex("#C0CEF36A")[:3], 0.7)  # رنگ پس‌زمینه
                    card.bg = RoundedRectangle(radius=[20], pos=card.pos, size=card.size)

                card.bind(pos=lambda instance, value: setattr(card.bg, 'pos', instance.pos))
                card.bind(size=lambda instance, value: setattr(card.bg, 'size', instance.size))

                label = Label(
                    text=f"[b]{cat_name}[/b]   {int(total):,} dollar",
                    markup=True,
                    color=get_color_from_hex("#07226DED"),
                    font_size=18,
                    halign="center",
                    valign="middle"
                )
                label.bind(size=label.setter("text_size"))
                card.add_widget(label)

                card.bind(on_touch_down=lambda w, t, cat=cat_name: self.expand_category(cat) if w.collide_point(*t.pos) else None)

                self.expenses_layout.add_widget(card)

        # اگر دسته‌ای باز شده → نمایش ریز هزینه‌های آن دسته
        else:
            filters += " AND c.name = ?"
            params.append(self.expanded_category)

            query = f'''
                SELECT e.id, e.date, e.amount, e.note
                FROM expenses e
                JOIN categories c ON e.category_id = c.id
                {filters}
                ORDER BY e.date DESC
            '''
            cursor.execute(query, params)
            rows = cursor.fetchall()

            back_btn = Button(
                text="Back to categories",
                size_hint_y=None, height=40
            )
            back_btn.bind(on_press=self.collapse_category)
            self.expenses_layout.add_widget(back_btn)

            self.expenses_layout.add_widget(Label(
                text=f"Details for: [b]{self.expanded_category}[/b]",
                markup=True, font_size=20, size_hint_y=None, height=40 , color=get_color_from_hex("#07226DED")
            ))

            for eid, date, amount, note in rows:
                text = f"[b]{date}[/b] | {amount:,.2f} dollar"
                if note:
                    text += f"\n[i][color=#555555]Note: {note}[/color][/i]"

                detail_card = RelativeLayout(
                size_hint=(None, None),
                size=(Window.width * 0.5, 60),
                pos_hint={'center_x': 0.1}
                )

                with detail_card.canvas.before:
                    Color(*get_color_from_hex("#C0CEF36A")[:3], 0.7)  # رنگ پس‌زمینه
                    detail_card.bg = RoundedRectangle(radius=[20], pos=detail_card.pos, size=detail_card.size)

                detail_card.bind(pos=lambda instance, value: setattr(detail_card.bg, 'pos', instance.pos))
                detail_card.bind(size=lambda instance, value: setattr(detail_card.bg, 'size', instance.size))

                #with detail_card.canvas.before:
                #    Color(0.95, 0.95, 0.95, 1)
                #    detail_card.bg = RoundedRectangle(radius=[15], pos=detail_card.pos, size=detail_card.size)
                #detail_card.bind(pos=lambda w, v: setattr(detail_card.bg, 'pos', w.pos))
                #detail_card.bind(size=lambda w, v: setattr(detail_card.bg, 'size', w.size))

                inner_layout = BoxLayout(orientation="horizontal", spacing=20)

                label = Label(
                    text=text,
                    markup=True,
                    halign="left",
                    valign="middle",
                    font_size=18,
                    color=(0.15, 0.2, 0.4, 1)
                )
                label.bind(size=label.setter("text_size"))
                label.text_size = (400, None)

                btn_layout = BoxLayout(orientation='vertical', size_hint_x=0.3)
                edit_btn = Button(text="Edit", size_hint_y=0.5)
                edit_btn.bind(on_press=lambda _, eid=eid: self.edit_expense(eid))
                delete_btn = Button(text="Delete", size_hint_y=0.5)
                delete_btn.bind(on_press=lambda _, eid=eid: self.delete_expense(eid))
                btn_layout.add_widget(edit_btn)
                btn_layout.add_widget(delete_btn)

                inner_layout.add_widget(label)
                inner_layout.add_widget(btn_layout)
                detail_card.add_widget(inner_layout)

                self.expenses_layout.add_widget(detail_card)



    def delete_expense(self, expense_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        self.conn.commit()
        self.load_expenses()

    def edit_expense(self, expense_id):
        layout = BoxLayout(orientation='vertical', spacing=10, padding=10)

        amount_input = TextInput(hint_text="New amount", input_filter='float')
        note_input = TextInput(hint_text="New note")

        save_btn = Button(text="Save")
        cancel_btn = Button(text="Cancel")

        layout.add_widget(Label(text="Edit Expense"))
        layout.add_widget(amount_input)
        layout.add_widget(note_input)
        layout.add_widget(save_btn)
        layout.add_widget(cancel_btn)

        popup = Popup(title="Edit Expense", content=layout,
                      size_hint=(0.8, 0.5), auto_dismiss=False)

        def save_changes(_):
            new_amount = amount_input.text
            new_note = note_input.text

            if new_amount.strip() == "":
                return

            cursor = self.conn.cursor()
            cursor.execute("""
                UPDATE expenses
                SET amount = ?, note = ?
                WHERE id = ?
            """, (new_amount, new_note, expense_id))
            self.conn.commit()

            popup.dismiss()
            self.load_expenses()

        save_btn.bind(on_press=save_changes)
        cancel_btn.bind(on_press=lambda _: popup.dismiss())

        popup.open()

    # وقتی روی Label بودجه کلیک شود این تابع اجرا می‌شود
    def on_budget_label_touch(self, instance, touch):
        if instance.collide_point(*touch.pos):
            self.open_budget_popup()
            return True
        return False

    # باز کردن پنجره تغییر بودجه
    def open_budget_popup(self):
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        current_budget = self.header.get_budget()  # فرض می‌کنیم HeaderBar متدی برای گرفتن بودجه دارد

        budget_input = TextInput(text=str(current_budget), input_filter='float', multiline=False)

        save_btn = Button(text="Save")
        cancel_btn = Button(text="Cancel")

        layout.add_widget(Label(text="Setting a new budget"))
        layout.add_widget(budget_input)
        layout.add_widget(save_btn)
        layout.add_widget(cancel_btn)

        popup = Popup(title="Change Budget", content=layout,
                      size_hint=(0.7, 0.4), auto_dismiss=False)

        def save_budget(_):
            new_budget_str = budget_input.text.strip()
            if new_budget_str == "":
                return
            try:
                new_budget = float(new_budget_str)
            except ValueError:
                return

            cursor = self.conn.cursor()
            cursor.execute("REPLACE INTO budget (user_id, amount) VALUES (?, ?)", (self.user_id, new_budget))
            self.conn.commit()

            # بروزرسانی هدر و بستن پنجره
            self.header.update_budget()
            popup.dismiss()

        save_btn.bind(on_press=save_budget)
        cancel_btn.bind(on_press=lambda _: popup.dismiss())

        popup.open()


    def expand_category(self, cat_name):
        self.expanded_category = cat_name
        self.load_expenses()

    def collapse_category(self, instance=None):
        self.expanded_category = None
        self.load_expenses()
    
  
class EditExpenseScreen(BaseScreen):
    def __init__(self, expense_data=None, **kwargs):
        super().__init__(**kwargs)
        self.conn = connect_db()

        self.expense_id = None
        
        self.layout = BoxLayout(orientation='vertical', padding=20, spacing=10)

        self.info = Label(text="Edit Expense", font_size=22)
        self.layout.add_widget(self.info)

        self.date_input = self.styled_input("Date (YYYY-MM-DD)", multiline=False)
        self.layout.add_widget(self.date_input)

        self.amount_input = self.styled_input("Amount", multiline=False)
        self.layout.add_widget(self.amount_input)

        self.note_input = self.styled_input("Note", multiline=False)
        self.layout.add_widget(self.note_input)

        save_btn = Button(text="Save")
        save_btn.bind(on_press=self.save_changes)
        self.layout.add_widget(save_btn)

        back_btn = Button(text="Back")
        back_btn.bind(on_press=self.go_back)
        self.layout.add_widget(back_btn)

        self.add_widget(self.layout)

    def styled_input(self, hint, **kwargs):
        return TextInput(
            hint_text=hint,
            background_normal='',
            background_active='',
            background_color=(1, 1, 1, 0.9),   # سفید
            foreground_color=(0, 0, 0, 1),     # متن مشکی
            cursor_color=(0.2, 0.6, 1, 1),
            padding=(10, 10),
            size_hint_y=None,
            height=40,
            font_size=16,
            **kwargs
        )
    
    def load_expense(self, expense_id):
        self.expense_id = expense_id
        cursor = self.conn.cursor()
        cursor.execute("SELECT date, amount, note FROM expenses WHERE id = ?", (expense_id,))
        row = cursor.fetchone()
        if row:
            self.date_input.text = row[0]
            self.amount_input.text = str(row[1])
            self.note_input.text = row[2] if row[2] else ""

    def save_changes(self, instance):
        new_date = self.date_input.text.strip()
        try:
            new_amount = float(self.amount_input.text.strip())
        except:
            self.info.text = "Invalid amount!"
            return
        new_note = self.note_input.text.strip()

        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE expenses SET date = ?, amount = ?, note = ? WHERE id = ?",
            (new_date, new_amount, new_note, self.expense_id)
        )
        self.conn.commit()
        self.manager.get_screen('finance').load_expenses()
        self.manager.current = 'finance'

    def go_back(self, instance):
        self.manager.current = 'finance'

class AddExpenseScreen(BaseScreen):
    def __init__(self, conn, user_id, **kwargs):
        super().__init__(**kwargs)
        self.conn = conn
        self.user_id = user_id

        self.header = HeaderBar(conn=self.conn, user_id=self.user_id)
        self.header.size_hint = (None, None)
        self.header.size = (220, 50)
        self.header.pos_hint = {'right': 1, 'top': 1}
        self.base_layout.add_widget(self.header)

        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)

        layout.add_widget(Label(text="Add New Expense", font_size=24))

        self.date_input = self.styled_input("Date (YYYY-MM-DD)")
        self.category_input = self.styled_input("Category")
        self.amount_input = self.styled_input("Amount")
        self.note_input = self.styled_input("Note (optional)")

        layout.add_widget(self.date_input)
        layout.add_widget(self.category_input)
        layout.add_widget(self.amount_input)
        layout.add_widget(self.note_input)

        save_btn = Button(text="Save", background_color=(0.2, 0.6, 1, 1), color=(1, 1, 1, 1))
        save_btn.bind(on_press=self.save_expense)
        layout.add_widget(save_btn)

        back_btn = Button(text="Back to finance menu", on_press=self.go_back)
        layout.add_widget(back_btn)

        self.base_layout.add_widget(layout)

    def styled_input(self, hint, **kwargs):
        return TextInput(
            hint_text=hint,
            size_hint_y=None,
            height=40,
            font_size=16,
            background_color=(1, 1, 1, 0.9),
            foreground_color=(0, 0, 0, 1),
            cursor_color=(0.2, 0.6, 1, 1),
            **kwargs
        )

    def save_expense(self, instance):
        from session import logged_in_user
        if not logged_in_user:
            return

        try:
            date = self.date_input.text.strip()
            category = self.category_input.text.strip()
            amount = float(self.amount_input.text.strip())
            note = self.note_input.text.strip()

            cat_id = get_or_create_category(self.conn, category)
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO expenses (user_id, category_id, date, amount, note) VALUES (?, ?, ?, ?, ?)",
                (self.user_id, cat_id, date, amount, note)
            )
            self.conn.commit()
            if hasattr(self, 'header'):
                self.header.update_budget()

            self.manager.get_screen('finance').header.update_budget()

            # 🔄 آپدیت هدر
            self.manager.get_screen('finance').header.update_budget()
            self.manager.get_screen('finance').load_expenses()
            self.manager.current = 'finance'

            self.date_input.text = ""
            self.category_input.text = ""
            self.amount_input.text = ""
            self.note_input.text = ""
            # برگشت به صفحه قبلی
            #self.manager.get_screen('finance').header.update_budget()
            #self.manager.get_screen('finance').load_expenses()
            

            

        except Exception as e:
            print("Error saving:", e)

    def go_back(self, instance):
        self.manager.current = 'finance_menu'

class LoginScreen(BaseScreen):
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(
            orientation='vertical',
            padding=30,
            spacing=15,
            size_hint=(0.8, 0.6),
            pos_hint={'center_x': 0.5, 'center_y': 0.5} 
        )

        layout.add_widget(Label(text='Login'))

        self.username_input = TextInput(hint_text='Username')
        self.password_input = TextInput(hint_text='Password', password=True)
        login_button = Button(text='Login', on_press=self.login_user)
        switch_button = Button(text='Create New Account', on_press=self.go_to_register)

        layout.add_widget(self.username_input)
        layout.add_widget(self.password_input)
        layout.add_widget(login_button)
        layout.add_widget(switch_button)

        self.base_layout.add_widget(layout)

    def login_user(self, instance):
        username = self.username_input.text.strip()
        password = self.password_input.text.strip()

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        result = c.fetchone()
        conn.close()

        if result:
            import session
            session.logged_in_user = result[0]
            print("Logged in user ID:", session.logged_in_user)

            # انتقال بودجه از user_id = 0
            expense_conn = sqlite3.connect("vanlife_expenses.db")
            cursor = expense_conn.cursor()
            cursor.execute("UPDATE budget SET user_id = ? WHERE user_id = 0", (session.logged_in_user,))
            expense_conn.commit()
            expense_conn.close()

            # تنظیمات برنامه
            app = App.get_running_app()
            app.user_id = session.logged_in_user
            app.conn = sqlite3.connect("vanlife_expenses.db")

            # به‌روزرسانی صفحه‌ها
            for name in ['main', 'finance', 'add_expense', 'show_expenses']:
                screen = self.manager.get_screen(name)
                screen.user_id = app.user_id
                screen.conn = app.conn

                # اگر header ندارد، اضافه کن
                if not hasattr(screen, 'header'):
                    from headerBar import HeaderBar
                    screen.header = HeaderBar(conn=app.conn, user_id=app.user_id)
                    screen.base_layout.add_widget(screen.header)

                screen.header.conn = app.conn
                screen.header.user_id = app.user_id
                screen.header.update_budget()

            # هدایت به صفحه اصلی
            self.manager.current = 'main'

        else:
            self.show_popup("Error", "The username or password is incorrect.")


    def show_popup(self, title, message):
        popup = Popup(title=title, content=Label(text=message), size_hint=(0.7, 0.3))
        popup.open()

    def go_to_register(self, instance):
        self.manager.current = 'register'
        
class RegisterScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(
            orientation='vertical',
            padding=30,
            spacing=15,
            size_hint=(0.8, 0.6),
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        )

        layout.add_widget(Label(text='Sign Up'))

        self.username_input = self.styled_input("Username")
        self.password_input = self.styled_input("Password", password=True)

        register_button = Button(text='Register', on_press=self.register_user)
        switch_button = Button(text='Back to Login', on_press=self.go_to_login)

        layout.add_widget(self.username_input)
        layout.add_widget(self.password_input)
        layout.add_widget(register_button)
        layout.add_widget(switch_button)

        self.base_layout.add_widget(layout)

    def styled_input(self, hint, **kwargs):
        return TextInput(
            hint_text=hint,
            background_normal='',
            background_active='',
            background_color=(1, 1, 1, 0.9),   # سفید
            foreground_color=(0, 0, 0, 1),     # متن مشکی
            cursor_color=(0.2, 0.6, 1, 1),
            padding=(10, 10),
            size_hint_y=None,
            height=40,
            font_size=16,
            **kwargs
        )

    def register_user(self, instance):
        username = self.username_input.text.strip()
        password = self.password_input.text.strip()
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            self.show_popup("Success", "Account created!")
            self.manager.current = 'login'
        except sqlite3.IntegrityError:
            self.show_popup("Error", "This username is already taken")
        conn.close()

    def show_popup(self, title, message):
        popup = Popup(title=title, content=Label(text=message), size_hint=(0.7, 0.3))
        popup.open()

    def go_to_login(self, instance):
        self.manager.current = 'login'
