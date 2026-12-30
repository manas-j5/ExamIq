# ExamIQ

ExamIQ is a full-stack digital examination and assessment platform for colleges and universities. It provides role-based workspaces for students, faculty, and administrators, with exam creation, question management, live attempt monitoring, automated grading, and result analytics.

**Live demo:** [exam-iq-pi.vercel.app](https://exam-iq-pi.vercel.app)

## Features

### Student
- Register and sign in to a protected student workspace
- Browse available exams and view exam instructions
- Attempt exams in a distraction-free full-screen portal
- Automatic answer saving and submission
- Violation tracking with automatic submission after repeated violations
- View exam results and performance details
- Manage profile information

### Faculty
- Create, edit, publish, and delete exams
- Organize questions in a subject-based question bank
- Attach questions to exams with marks and ordering
- Monitor live exam sessions and student activity
- Review exam results and analytics

### Administrator
- Manage students and faculty accounts
- Activate or deactivate user accounts
- Create and manage courses and subjects
- Review system-wide users and activity

### Platform
- JWT-based authentication and role-based API authorization
- Persistent H2 database for local development
- Optional MySQL configuration
- REST API with separate student, faculty, and administrator endpoints
- Docker support for backend deployment
- Responsive React interface

## Technology Stack

| Area | Technology |
| --- | --- |
| Frontend | React 19, Vite, React Router, Axios |
| Backend | Java 21, Spring Boot 3, Spring Security, Spring Data JPA |
| Authentication | JWT |
| Databases | H2 (default), MySQL (optional) |
| Deployment | Docker, Render, Vercel |

## Project Structure

```text
ExamIQ/
├── frontend/       React and Vite application
├── backend/        Spring Boot REST API
├── reports/        Project reports and documentation
├── Dockerfile      Backend container build
└── render.yaml     Render deployment configuration
```

## Getting Started

### Prerequisites

- Node.js 20 or newer
- Java 21
- Maven 3.9+ or the included Maven wrapper
- Optional: MySQL 8+

### 1. Start the backend

```bash
cd backend
./mvnw spring-boot:run
```

The API starts at `http://localhost:8080`. The default configuration uses an H2 database stored in `backend/data/examdb`.

Health check:

```bash
curl http://localhost:8080/api/test/health
```

### 2. Start the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite, usually `http://localhost:5173`.

### Configure the API URL

By default, the frontend uses `/api`. For a separate backend, create `frontend/.env.local`:

```dotenv
VITE_API_URL=http://localhost:8080
```

The frontend also accepts a URL ending in `/api`; it avoids duplicating the API path.

## Default Accounts

The application initializes demo users and sample exam data on startup.

| Role | Email | Password |
| --- | --- | --- |
| Administrator | `admin@exam.com` | `admin123` |
| Faculty | `faculty@exam.com` | `faculty123` |
| Student | `student@exam.com` | `student123` |

> Change these credentials and the JWT secret before deploying to a public environment.

## MySQL Configuration

To use MySQL instead of the default H2 database:

```bash
cd backend
SPRING_PROFILES_ACTIVE=mysql DB_USERNAME=root DB_PASSWORD=your_password ./mvnw spring-boot:run
```

The MySQL profile connects to `jdbc:mysql://localhost:3306/exam_management` and creates the database automatically if permitted.

## Docker

Build and run the backend from the repository root:

```bash
docker build -t exam-iq-backend .
docker run --name exam-iq-backend -p 8080:8080 exam-iq-backend
```

The backend Docker image exposes port `8080` and uses Java 21.

## Production Deployment

- The frontend can be deployed to Vercel using `frontend/vercel.json`.
- Set `VITE_API_URL` to the public backend URL.
- The backend can be deployed with Docker using `render.yaml` or `backend/Dockerfile`.
- Set `SPRING_PROFILES_ACTIVE=mysql` and database environment variables when using MySQL.
- Override the JWT secret through application configuration before deployment.

## API Overview

Main API route groups:

| Route group | Purpose |
| --- | --- |
| `/api/auth` | Login and registration |
| `/api/student` | Exam attempts, answers, results, and profile |
| `/api/faculty` | Exams, question bank, monitoring, and analytics |
| `/api/admin` | Users, courses, subjects, and system overview |
| `/api/test/health` | Health check |

## H2 Console

With the backend running, open `http://localhost:8080/h2-console` and use:

- JDBC URL: `jdbc:h2:file:./data/examdb`
- Username: `sa`
- Password: empty
