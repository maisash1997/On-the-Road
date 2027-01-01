from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.screenmanager import Screen
from datetime import datetime
from budgetScreen import BudgetManagerDB
from headerBar import HeaderBar
from screens import BaseScreen
from kivy.utils import get_color_from_hex

class DashboardScreen(BaseScreen):
    def __init__(self, conn, user_id, **kwargs):
        super().__init__(**kwargs)
        self.conn = conn
        self.user_id = user_id

        # هدر بالا
        self.header = HeaderBar(conn=self.conn, user_id=self.user_id)
        self.header.size_hint = (None, None)
        self.header.size = (220, 50)
        self.header.pos_hint = {'right': 1, 'top': 1}
        self.add_widget(self.header)

        # محتوا
        self.layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        self.add_widget(self.layout)

        # بارگذاری اولیه داشبورد
        self.load_dashboard(self.header.manager.year, self.header.manager.month)

    def load_dashboard(self, selected_year, selected_month):
        self.layout.clear_widgets()

        title = Label(text="[b]Dashboard[/b]", markup=True, font_size=28, color=get_color_from_hex("#1E3A8A"))
        self.layout.add_widget(title)

        self.layout.add_widget(Label(
            text=f"Selected period: {selected_year}-{selected_month}",
            font_size=16
        ))

        manager = BudgetManagerDB(self.conn, self.user_id, year=selected_year, month=selected_month)
        budget = manager.get_budget()
        spent = manager.get_total_expenses_this_month()
        percent_used = (spent / budget * 100) if budget else 0

        self.layout.add_widget(Label(text=f"Total spent: {spent:.2f} $", font_size=18))
        self.layout.add_widget(Label(text=f"Budget: {budget:.2f} $", font_size=18))
        self.layout.add_widget(Label(text=f"Budget used: {percent_used:.1f}%", font_size=18))

        top_cat = self.get_top_category(selected_year, selected_month)
        self.layout.add_widget(Label(text=f"Top category: {top_cat}", font_size=18))

        tx_count = self.get_transaction_count(selected_year, selected_month)
        self.layout.add_widget(Label(text=f"Transactions this month: {tx_count}", font_size=18))

        back_btn = Button(text="Back", size_hint_y=None, height=40)
        back_btn.bind(on_press=self.go_back)
        self.layout.add_widget(back_btn)

    def get_top_category(self, year, month):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT c.name, SUM(e.amount) as total
            FROM expenses e
            JOIN categories c ON e.category_id = c.id
            WHERE e.user_id = ? AND strftime('%Y', e.date) = ? AND strftime('%m', e.date) = ?
            GROUP BY c.name
            ORDER BY total DESC
            LIMIT 1
        ''', (self.user_id, year, month))
        result = cursor.fetchone()
        return f"{result[0]} ({int(result[1])} $)" if result else "No data"

    def get_transaction_count(self, year, month):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT COUNT(*) FROM expenses
            WHERE user_id = ? AND strftime('%Y', date) = ? AND strftime('%m', date) = ?
        ''', (self.user_id, year, month))
        result = cursor.fetchone()
        return result[0] if result else 0

    def go_back(self, instance):
        self.manager.current = "finance_menu"

    # ✅ این متد از HeaderBar فراخوانی می‌شود بعد از انتخاب تاریخ
    def on_date_changed(self, year, month):
        self.load_dashboard(year, month)
