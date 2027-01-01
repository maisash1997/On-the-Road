from kivy.config import Config
Config.set('kivy', 'video', 'ffpyplayer')
import session
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from screens import (
    WelcomeScreen, MainScreen,
    ShowExpensesScreen, EditExpenseScreen,
    RegisterScreen
    ,LoginScreen, RegisterScreen , FinanceMenuScreen ,AddExpenseScreen

)#SplashScreen, DreamerScreen,
from finance import connect_db, create_tables
from account import create_user_table 
import os
from prediction import PredictExpenseScreen 
from dashboardScreen import DashboardScreen

class VanLifeApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.conn = None
        self.user_id = None
    
    def build(self):
        self.conn = connect_db()
        self.user_id = 1  # یا session.logged_in_user

        sm = ScreenManager()
        #sm.add_widget(SplashScreen(name='splash'))
        sm.add_widget(WelcomeScreen(name='welcome', conn=self.conn, user_id=self.user_id))
        sm.add_widget(MainScreen(conn=self.conn, user_id=self.user_id, name='main'))
        sm.add_widget(EditExpenseScreen(name='edit'))
        #sm.add_widget(DreamerScreen(name='dreamer'))
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(RegisterScreen(name='register'))
        sm.add_widget(PredictExpenseScreen(name='predict', conn=self.conn, user_id=self.user_id))
        sm.add_widget(FinanceMenuScreen(conn=self.conn, user_id=self.user_id, name='finance_menu'))
        sm.add_widget(ShowExpensesScreen(conn=self.conn, user_id=self.user_id, name='show_expenses'))
        sm.add_widget(AddExpenseScreen(name='add_expense', conn=self.conn, user_id=self.user_id))
        sm.add_widget(ShowExpensesScreen(name='finance', conn=self.conn, user_id=self.user_id))
        sm.add_widget(DashboardScreen(conn=self.conn, user_id=self.user_id, name='dashboard'))

        return sm



if __name__ == '__main__':
    conn = connect_db()
    create_tables(conn)
    create_user_table()

    app = VanLifeApp()
    app.run()



