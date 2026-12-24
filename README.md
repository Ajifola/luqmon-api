# Luqmon API

A secure RESTful API built with Python, Flask, and PostgreSQL. This project demonstrates backend development practices including CRUD operations, JWT authentication, database relationships, input validation, API security, automated testing, and cloud deployment.

**Live API:** https://luqmon-api.onrender.com

## Features

- RESTful API architecture
- User registration and login
- Password hashing with bcrypt
- JWT-based authentication and authorization
- Protected user and post operations
- PostgreSQL relational database
- Parameterized SQL queries using Psycopg
- Input validation and secure error handling
- API rate limiting
- Security response headers
- Automated testing with pytest
- Production deployment using Gunicorn and Render

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| PostgreSQL | Relational database |
| Psycopg 3 | PostgreSQL connectivity |
| bcrypt | Password hashing |
| PyJWT | JWT authentication |
| Flask-Limiter | Rate limiting |
| pytest | Automated testing |
| Gunicorn | Production application server |
| Render | Cloud hosting |

## Project Structure

```text
luqmon-api/
│
├── routes/
│   ├── __init__.py
│   ├── users.py
│   ├── posts.py
│   └── auth.py
│
├── tests/
│   └── test_app.py
│
├── app.py
├── config.py
├── db.py
├── auth_utils.py
├── extensions.py
│
├── requirements.txt
├── requirements-dev.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

## API Endpoints

### General

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome information |
| GET | `/health` | Application and database health |
| GET | `/info` | API information |
| GET | `/version` | API version |

### Users

| Method | Endpoint | Description |
|---|---|---|
| POST | `/users` | Create a user |
| GET | `/users` | Retrieve users |
| GET | `/users/{user_id}` | Retrieve one user |
| PUT | `/users/{user_id}` | Replace user information |
| PATCH | `/users/{user_id}` | Partially update a user |
| DELETE | `/users/{user_id}` | Delete a user |

### Posts

| Method | Endpoint | Description |
|---|---|---|
| POST | `/posts` | Create a post |
| GET | `/posts` | Retrieve posts |
| GET | `/posts/{post_id}` | Retrieve one post |
| GET | `/users/{user_id}/posts` | Retrieve posts by user |
| PUT | `/posts/{post_id}` | Replace a post |
| PATCH | `/posts/{post_id}` | Partially update a post |
| DELETE | `/posts/{post_id}` | Delete a post |

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register an account |
| POST | `/login` | Authenticate a user |
| GET | `/me` | Retrieve authenticated user's profile |

Protected endpoints require a JWT access token in the request header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Post creation, updating, and deletion enforce ownership authorization.

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/Ajifola/luqmon-api.git
cd luqmon-api
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements-dev.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root.

```env
SECRET_KEY=your_generated_secret
DB_HOST=your_database_host
DB_PORT=5432
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
```

Use your own database credentials and a securely generated application secret. Never commit `.env` files or expose credentials publicly.

### 6. Start the development server

```bash
python app.py
```

The API should be available at:

```text
http://127.0.0.1:3003
```

## Running Automated Tests

Run the test suite with:

```bash
python -m pytest -v
```

The project has successfully passed all 9 automated tests.

## Production Deployment

The API is deployed on Render using Gunicorn.

**Live URL:**

https://luqmon-api.onrender.com

Production start command:

```bash
gunicorn app:app --bind 0.0.0.0:$PORT
```

Production configuration uses environment variables for sensitive settings and database credentials.

## Security Practices

- Passwords are hashed using bcrypt.
- JWT tokens are used for authentication.
- Protected operations enforce resource ownership.
- SQL queries use parameterized statements.
- Input validation is applied to incoming data.
- Login attempts are rate-limited.
- Sensitive configuration is stored in environment variables.
- Debug mode is disabled in production.
- Security response headers are configured.

## Database Design

The PostgreSQL database contains relational `users` and `posts` tables.

- Each user has a unique primary key.
- Each post references its owner through a foreign key.
- Referential integrity is enforced by PostgreSQL.

## Project Purpose

Luqmon API is a practical backend engineering project demonstrating the development and deployment of a secure REST API using Python and PostgreSQL.

It forms part of my ongoing learning and practical development journey toward becoming a **DevOps Engineer and Cybersecurity Professional**.

## Author

**Ajifola**

GitHub: https://github.com/Ajifola
