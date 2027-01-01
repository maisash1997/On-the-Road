from datetime import datetime

class BudgetManagerDB:
    def __init__(self, conn, user_id, year=None, month=None):
        self.conn = conn
        self.user_id = user_id
        today = datetime.today()
        self.year = year or today.strftime("%Y")
        self.month = month or today.strftime("%m")

    def set_budget(self, amount):
        try:
            amount = float(amount)
        except ValueError:
            return
        cursor = self.conn.cursor()
        cursor.execute("""
            REPLACE INTO budget (user_id, year, month, amount)
            VALUES (?, ?, ?, ?)
        """, (self.user_id, self.year, self.month, amount))
        self.conn.commit()

    def get_budget(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT amount FROM budget
            WHERE user_id = ? AND year = ? AND month = ?
        """, (self.user_id, self.year, self.month))
        result = cursor.fetchone()
        return result[0] if result else 0.0

    def get_total_expenses_this_month(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT SUM(amount) FROM expenses
            WHERE user_id = ? AND strftime('%Y', date) = ? AND strftime('%m', date) = ?
        """, (self.user_id, self.year, self.month))
        result = cursor.fetchone()
        return result[0] if result[0] else 0.0

    def get_remaining_budget(self):
        return self.get_budget() - self.get_total_expenses_this_month()
