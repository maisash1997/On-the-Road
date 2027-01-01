# On the Road 🚐
### A Campervan Travel Expense Management Application

**On the Road** is a Python-based application developed as a bachelor's graduation project. It helps campervan travelers manage their travel expenses, organize monthly budgets, and estimate future spending.

The application is designed to work offline, using a local SQLite database to store financial information.

## Features

- **User Accounts:** User registration and login.
- **Expense Management:** Add, view, edit, and delete travel expenses.
- **Expense Categories:** Organize expenses into different categories.
- **Budget Management:** Set and manage monthly budgets.
- **Financial Dashboard:** View spending summaries, budget usage, and expense statistics.
- **Expense Forecasting:** Estimate next month's expenses using a basic machine learning model.
- **Offline Functionality:** Store and manage data locally.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Kivy | User interface development |
| SQLite | Local database management |
| Pandas | Data processing and analysis |
| Scikit-learn | Machine learning and expense forecasting |

## Machine Learning Component

The application includes a basic expense forecasting feature developed with **Scikit-learn's Linear Regression**.

The forecasting process:
1. Retrieves historical expense records from the SQLite database.
2. Groups expenses by month.
3. Uses previous monthly spending values as input features.
4. Trains a Linear Regression model.
5. Estimates the following month's expenses.

The prediction is intended as a basic budgeting aid. It is not a validated financial forecasting model.

## Project Structure

```text
On-the-Road/
│
├── account.py
├── budgetScreen.py
├── dashboardScreen.py
├── finance.py
├── headerBar.py
├── main.py
├── prediction.py
├── screens.py
├── session.py
│
├── .gitignore
└── project assets
```

## Running the Project

The application requires Python and the libraries used by the project.

Install the main dependencies:

```bash
pip install kivy pandas scikit-learn ffpyplayer
```

Run the application:

```bash
python main.py
```

SQLite is included in Python's standard library.

## Academic Project

**Project Title:** On the Road: An Application for Expense Management and Travel in a Campervan

**Degree:** BSc in Applied Mathematics and Informatics

**University:** Nizhny Novgorod State Technical University named after R. E. Alekseev

## Future Improvements

- Improve password storage and authentication security.
- Enhance the expense forecasting model with more historical data.
- Add model evaluation metrics to assess prediction accuracy.
- Improve application usability and interface design.
- Organize project assets and add automated tests.

---

**Developer:** Maysa Ebadati

**GitHub Repository:** https://github.com/maisash1997/On-the-Road
