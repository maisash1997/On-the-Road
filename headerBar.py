from kivy.uix.boxlayout import BoxLayout 
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.graphics import Color, Rectangle
from budgetScreen import BudgetManagerDB
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button



class HeaderBar(BoxLayout):
    def __init__(self, conn, user_id, year=None, month=None, **kwargs):
        
        kwargs.setdefault('size_hint', (1, None))
        kwargs.setdefault('height', 60)

        super().__init__(**kwargs)
        self.conn = conn
        self.user_id = user_id
        self.manager = BudgetManagerDB(self.conn, self.user_id, year, month)

        # پس‌زمینه (در صورتی که خواستی اضافه کنی)
        with self.canvas.before:
            Color(0.9, 0.95, 1, 0)  # شفاف یا حذف کامل
            self.bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self.update_bg_rect, size=self.update_bg_rect)

        # محتوا درون BoxLayout افقی
        box = BoxLayout(orientation='horizontal', spacing=6, padding=(0, 6), size_hint=(None, None), height=50)

        icon = Image(
            source='assets/coin.png',
            size_hint=(None, None),
            size=(20, 20)
        )

        self.budget_label = Label(
            text="Loading...",
            halign='right',
            valign='middle',
            size_hint=(None, 1),
            width=100,
            font_size=14,
            color=(0, 0, 0, 1)
        )
        self.budget_label.bind(size=self.budget_label.setter('text_size'))
        self.budget_label.bind(on_touch_down=self.on_budget_label_touch)
        
        # دکمه تنظیم تاریخ
        date_btn = Button(text="date", size_hint=(None, 1), width=40)
        date_btn.bind(on_press=lambda x: self.open_date_selector())

        box.add_widget(icon)
        box.add_widget(self.budget_label)
        self.add_widget(date_btn)
        self.add_widget(box)

        self.update_budget()

    def update_bg_rect(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

    def update_budget(self):
        remaining = self.manager.get_remaining_budget()
        self.budget_label.text = f"budget: {remaining:,.0f} dollar"

    def on_budget_label_touch(self, instance, touch):
        if instance.collide_point(*touch.pos):
            self.open_budget_popup()
            return True
        return False

    def open_budget_popup(self):
        from kivy.uix.popup import Popup
        from kivy.uix.textinput import TextInput
        from kivy.uix.button import Button
        from kivy.uix.label import Label
        from kivy.uix.boxlayout import BoxLayout

        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        current_budget = self.manager.get_budget()

        budget_input = TextInput(text=str(current_budget), input_filter='float', multiline=False)
        save_btn = Button(text="Save")
        cancel_btn = Button(text="Cancel")

        layout.add_widget(Label(text="Set new budget for this month"))
        layout.add_widget(budget_input)
        layout.add_widget(save_btn)
        layout.add_widget(cancel_btn)

        popup = Popup(title="Change Budget", content=layout, size_hint=(0.7, 0.4), auto_dismiss=False)

        def save_budget(_):
            try:
                new_budget = float(budget_input.text.strip())
                self.manager.set_budget(new_budget)
                self.update_budget()
                popup.dismiss()
            except:
                pass

        save_btn.bind(on_press=save_budget)
        cancel_btn.bind(on_press=popup.dismiss)

        popup.open()

    def open_date_selector(self):

        layout = BoxLayout(orientation='vertical', spacing=10, padding=10)

        year_input = TextInput(hint_text="Enter year (e.g., 2025)", multiline=False, input_filter='int')
        month_input = TextInput(hint_text="Enter month (01-12)", multiline=False, input_filter='int')

        select_btn = Button(text="Apply")
        cancel_btn = Button(text="Cancel")

        layout.add_widget(Label(text="Select Year and Month"))
        layout.add_widget(year_input)
        layout.add_widget(month_input)
        layout.add_widget(select_btn)
        layout.add_widget(cancel_btn)

        popup = Popup(title="Select Budget Date", content=layout, size_hint=(0.8, 0.5), auto_dismiss=False)

        def apply_date(_):
            year = year_input.text.strip()
            month = month_input.text.strip().zfill(2)  # ensures format like 01, 02, ...
            if not year or not month:
                return
            try:
                # تغییر تاریخ مدیریت بودجه و بروزرسانی مقدار
                self.manager = BudgetManagerDB(self.conn, self.user_id, year=year, month=month)
                self.update_budget()
                if hasattr(self.parent, 'on_date_changed'):
                    self.parent.on_date_changed(year, month)
                popup.dismiss()
            except Exception as e:
                print("Date parse error:", e)

        select_btn.bind(on_press=apply_date)
        cancel_btn.bind(on_press=popup.dismiss)

        popup.open()
