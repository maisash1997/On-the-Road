from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from sklearn.linear_model import LinearRegression
import pandas as pd
from datetime import datetime
import session
from finance import connect_db
from screens import BaseScreen
from headerBar import HeaderBar
from budgetScreen import BudgetManagerDB
from kivy.utils import get_color_from_hex

class PredictExpenseScreen(BaseScreen):
    def __init__(self, conn, user_id, **kwargs):
        super().__init__(**kwargs)
        self.conn = conn
        self.user_id = user_id

        self.header = HeaderBar(conn=self.conn, user_id=self.user_id)
        self.header.size_hint = (None, None)
        self.header.size = (220, 50)
        self.header.pos_hint = {'right': 1, 'top': 1}
        self.base_layout.add_widget(self.header)

        self.layout = BoxLayout(orientation='vertical', padding=20, spacing=15)

        title = Label(text=" Forecasting next month's expenses", font_size=24)
        self.layout.add_widget(title)

        self.result_label = Label(text="", font_size=18)
        self.layout.add_widget(self.result_label)

        predict_btn = Button(text="Calculating the forecast", size_hint_y=None, height=40)
        predict_btn.bind(on_press=self.run_prediction)
        self.layout.add_widget(predict_btn)

        back_btn = Button(text="Back to finance menu", size_hint_y=None, height=40)
        back_btn.bind(on_press=self.go_back)
        self.layout.add_widget(back_btn)

        self.base_layout.add_widget(self.layout)

    def run_prediction(self, instance):
        cursor = self.conn.cursor()
        user_id = session.logged_in_user

        query = '''
            SELECT e.date, e.amount, c.name as category_name
            FROM expenses e
            JOIN categories c ON e.category_id = c.id
            WHERE e.user_id = ? AND LOWER(TRIM(c.name)) != 'income'
            ORDER BY e.date
        '''
        cursor.execute(query, (user_id,))
        rows = cursor.fetchall()

        if len(rows) < 3:
            self.result_label.text = "There is not enough data to make a prediction."
            return

        df = pd.DataFrame(rows, columns=["date", "amount", "category_name"])
        df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d", errors='coerce')
        df = df.dropna(subset=["date"])
        df["month"] = df["date"].dt.to_period("M")
        grouped = df.groupby("month")["amount"].sum().reset_index()

        last_month = grouped["month"].max()
        predicted_month = last_month + 1
        self.predicted_year = predicted_month.year
        self.predicted_month = f"{predicted_month.month:02d}"
        grouped["t-2"] = grouped["amount"].shift(2)
        grouped["t-1"] = grouped["amount"].shift(1)
        grouped["t"] = grouped["amount"]

        data = grouped.dropna()

        if len(data) < 1:
            self.result_label.text = "There is not enough data to make a prediction."
            return

        X = data[["t-2", "t-1"]]
        y = data["t"]
        model = LinearRegression()
        model.fit(X, y)

        last_two = grouped["amount"].tail(2).values
        if len(last_two) < 2:
            self.result_label.text = "There is not enough information for the last two months."
            return

        predicted = model.predict([[last_two[0], last_two[1]]])[0]
        self.predicted_amount = round(predicted)

        # پاک کردن قدیمی‌ها
        self.layout.clear_widgets()

        # عنوان
        self.layout.add_widget(Label(text="Expense Forecast", font_size=24))

        # 🔹 خلاصه ۳ ماه اخیر
        stats_box = BoxLayout(orientation='vertical', spacing=5, size_hint_y=None, height=120)
        last_months = grouped.tail(3)

        # رنگ‌ها
        title_color = get_color_from_hex("#1E3A8A")   # آبی پررنگ برای عنوان
        amount_color = get_color_from_hex("#065F46")  # سبز تیره برای مبلغ هر ماه

        # عنوان
        stats_box.add_widget(Label(
            text="Last 3 months:",
            font_size=20,
            bold=True,
            color=title_color
        ))

        # لیست ماه‌ها و مبالغ
        for _, row in last_months.iterrows():
            stats_box.add_widget(Label(
                text=f"{row['month']}: {int(row['amount']):,} dollar",
                font_size=20,
                bold=True,
                color=amount_color
            ))

        self.layout.add_widget(stats_box)

        #  کارت پیش‌بینی
        delta = int(predicted - last_two[-1])
        change_symbol = "\u25B2" if delta > 0 else "\u25BC" 
        change_color = (1, 0, 0, 1) if delta > 0 else (0, 0.6, 0, 1)
        # رنگ‌های دیگر برای عناوین:
               
        estimate_color = get_color_from_hex("#1E3A8A")   

        predicted_box = BoxLayout(
            orientation='vertical',
            padding=10,
            spacing=10,
            size_hint_y=None,
            height=100
        )

        # لیبل اول: ماه پیش‌بینی‌شده
        predicted_box.add_widget(Label(
            text=f"{predicted_month.strftime('%B %Y')}",
            font_size=20,
            bold=True,
            color=estimate_color
        ))

        # لیبل دوم: مقدار تخمین زده‌شده
        predicted_box.add_widget(Label(
            text=f"Estimated: {int(predicted):,} dollar",
            font_size=20,
            bold=True,
            color=estimate_color
        ))

        # لیبل سوم: تغییر نسبت به ماه قبل
        predicted_box.add_widget(Label(
            text=f"{change_symbol} Change: {abs(delta):,} dollar",
            font_size=20,
            bold=True,
            color=change_color
        ))

        self.layout.add_widget(predicted_box)

        # دکمه‌ها
        predict_btn = Button(text="Recalculate", size_hint_y=None, height=40)
        predict_btn.bind(on_press=self.run_prediction)
        self.layout.add_widget(predict_btn)

        save_btn = Button(text="Use as next month's budget", size_hint_y=None, height=40)
        save_btn.bind(on_press=self.save_as_budget)
        self.layout.add_widget(save_btn)

        back_btn = Button(text="Back to finance menu", size_hint_y=None, height=40)
        back_btn.bind(on_press=self.go_back)
        self.layout.add_widget(back_btn)


    def save_as_budget(self, instance):
        if not hasattr(self, "predicted_amount"):
            self.result_label.text = "Please calculate forecast first."
            return

        from budgetScreen import BudgetManagerDB

        # ❗ استفاده از پیش‌بینی ذخیره‌شده به‌جای تاریخ امروز
        manager = BudgetManagerDB(
            self.conn,
            self.user_id,
            year=str(self.predicted_year),
            month=self.predicted_month
        )
        manager.set_budget(self.predicted_amount)
        self.result_label.text = f"Budget for {self.predicted_month}/{self.predicted_year} set to {self.predicted_amount:,} dollar"



    def go_back(self, instance):
        self.manager.current = 'finance_menu'
