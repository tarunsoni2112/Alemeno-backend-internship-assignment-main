# Credit Approval System

## Overview
A backend system for processing credit approvals, calculating credit scores, and managing loans. 
Built with Django Rest Framework and Docker.

## Tech Stack
-   **Backend**: Django, Django Rest Framework (DRF)
-   **Database**: PostgreSQL (Production/Docker), SQLite (Local Dev)
-   **Background Tasks**: Celery, Redis
-   **Frontend**: Streamlit
-   **Containerization**: Docker, Docker Compose

## Features
1.  **Customer Registration**: Calculates approved credit limit based on salary.
2.  **Eligibility Check**: Analyzes credit score based on historical loan data.
3.  **Loan Processing**: Approves or rejects loans based on credit score and salary.
4.  **Data Ingestion**: Background workers to ingest legacy data from Excel.

## Setup & Running

### Using Docker (Recommended)
```bash
docker-compose up --build
```
The app will be available at `http://localhost:8000`.

### Local Development
1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
2.  Run migrations:
    ```bash
    python manage.py migrate
    ```
3.  Start server:
    ```bash
    python manage.py runserver
    ```

## API Endpoints
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| POST | `/api/register` | Register a new customer |
| POST | `/api/check-eligibility` | Check loan eligibility |
| POST | `/api/create-loan` | Create a new loan |
| GET | `/api/view-loan/<id>` | Get loan details |
| GET | `/api/view-loans/<customer_id>` | Get all loans for a customer |

## Testing
Run the unit test suite:
```bash
python manage.py test api
```

## Frontend
To execute the Streamlit UI:
```bash
streamlit run streamlit_app.py
```
