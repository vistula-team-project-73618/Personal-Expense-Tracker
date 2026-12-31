
# Personal Expense Tracker

## Vistula University – Team Project IT
Semester Project 2026/2027

## Authors

| Name | Student ID | GitHub |
|---|---|---|
| Junaid Ayyan Mohammed Abdul | 73618 | vistula-team-project-73618 |
| Amar Eyvazov | 73087 | Vvistula-team-project-73087 |

## Project Overview

Personal Expense Tracker is a full-stack web application designed to help users manage their income, expenses and monthly budgets in PLN.

The application provides transaction management, financial summaries, spending categories and budget monitoring through a simple and responsive interface.

## Project Links

- Repository: https://github.com/vistula-team-project-73618/Personal-Expense-Tracker
- Live Application: https://junaidayyan.pythonanywhere.com/
- Demonstration: Available through the live application link above.

## Features

- Add income and expense transactions
- View, edit and delete transactions
- Search and filter transactions
- Monthly income, expenses and balance
- Monthly budget management
- Budget limit warnings
- Spending visualization by category
- Persistent database storage
- Input validation and error handling
- Automated backend tests

## Technologies Used

| Technology | Purpose |
|---|---|
| HTML | Website structure |
| CSS | User interface design |
| JavaScript | Frontend functionality |
| Python | Backend programming |
| Flask | REST API and web server |
| SQLite | Database storage |
| Git and GitHub | Version control and collaboration |
| unittest | Automated testing |

## System Architecture

```mermaid
flowchart TD
    A["Frontend: HTML, CSS, JavaScript"]
    B["Backend: Python Flask REST API"]
    C["SQLite Database"]
    A <-->|HTTP and JSON| B
    B <-->|SQL Queries| C
```

The frontend communicates with the Flask backend using REST API requests. The backend validates user inputs, processes transactions and stores information in the SQLite database.

Financial amounts are stored as integer groszy to avoid floating-point rounding errors.

## Database Structure

### Transactions

- id (Primary Key)
- title
- amount_cents
- type
- category
- date

### Budgets

- month (Primary Key)
- amount_cents

## REST API

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/transactions | Retrieve transactions |
| GET | /api/transactions/1 | Retrieve a specific transaction |
| POST | /api/transactions | Create a transaction |
| PUT | /api/transactions/1 | Update a transaction |
| DELETE | /api/transactions/1 | Delete a transaction |
| GET | /api/summary?month=2026-12 | Retrieve monthly summary |
| PUT | /api/budgets/2026-12 | Set monthly budget |

### Example Transaction Request

```json
{
  "title": "Groceries",
  "type": "expense",
  "amount": "250.00",
  "category": "Food",
  "date": "2026-12-30"
}
```

## Installation and Setup

### Requirements

- Python 3.10 or higher
- Visual Studio Code
- Web browser

### Running the Application on Windows

Clone or download the repository and open the project folder in VS Code.

Create a virtual environment:

```powershell
py -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start the application:

```powershell
.\.venv\Scripts\python.exe app.py
```

Open the following address in your browser:

http://127.0.0.1:5000

The SQLite database is automatically created when the application starts.

## Testing

Run the automated tests using:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The automated tests cover:

- CRUD operations
- Database persistence
- Input validation
- Monthly financial summaries
- Budget functionality
- Transaction filtering
- Error handling
- SQL parameterization

## Screenshots

![Expense Tracker]https://github.com/vistula-team-project-73618/Personal-Expense-Tracker/blob/main/screenshots/ExpenseTracker.png?raw=true

![Transactions](screenshots/Transactions.png)

## Team Contributions

### Junaid Ayyan Mohammed Abdul
- Led the initial development and implementation of the Personal Expense Tracker application.
- Designed and implemented the backend architecture using Python and Flask.
- Developed REST API endpoints for transaction and budget management.
- Designed the SQLite database structure and implemented persistent data storage.
- Implemented the core application logic, including transaction CRUD operations, monthly summaries and budget calculations.
- Developed the initial frontend structure and integrated it with the backend.

### Amar Eyvazov
- Contributed to frontend development by implementing transaction-count functionality and improving the transaction filtering interface.
- Enhanced the user experience by implementing a Clear Filters feature and improving the interaction between search and filtering controls.
- Contributed to backend quality assurance by developing automated tests for monthly budget updates and summary calculations.
- Reviewed and improved project documentation, including README structure, setup instructions and project presentation materials.
- Participated in application verification, testing and final submission preparation.
- Contributed to improving the overall reliability, usability and maintainability of the application through development and testing activities.

## Security and Limitations

- Server-side input validation
- Parameterized SQL queries
- No external banking integration
- Shared demonstration environment without authentication
- Fictional financial data only
- PLN currency support

## Conclusion

The Personal Expense Tracker demonstrates full-stack web development by integrating a responsive frontend, Python backend, REST API and persistent SQL database.

