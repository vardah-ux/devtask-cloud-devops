# DevTask — Task Management System

DevTask is a web-based task management application developed as part of a university Cloud Computing and DevOps course project. The project demonstrates the end-to-end journey of a web application from local development and automated testing to containerization, CI/CD automation and Microsoft Azure deployment.

## Project Objectives

- Develop a functional web application using Flask and SQLite.
- Manage source code using Git and GitHub.
- Package the application using Docker.
- Implement automated CI/CD pipelines using Jenkins and GitHub Actions.
- Deploy the application to Microsoft Azure.
- Demonstrate application monitoring, failure recovery and rollback.

## Application Features

### Dashboard
- Total, pending, in-progress and completed task counts.
- Dynamic dashboard statistics.
- Overall task completion percentage and progress bar.

### Task Management
- Create, retrieve, update and delete tasks.
- Assign task priorities.
- Set optional deadlines.
- Add task titles and descriptions.
- Validate user input.

### Progress Tracking
- Update task status.
- Search tasks.
- Filter tasks by status and priority.
- Automatically refresh dashboard statistics.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript, Bootstrap |
| Backend | Python, Flask |
| Database | SQLite |
| Automated Testing | Pytest |
| Version Control | Git and GitHub |
| Containerization (planned) | Docker |
| Container Registry (planned) | Docker Hub |
| CI/CD (planned) | Jenkins and GitHub Actions |
| Cloud Hosting (planned) | Microsoft Azure App Service |
| Monitoring (planned) | Azure Monitor |

## Project Structure

```text
Cloud-Computing-Project/
├── app.py
├── database.py
├── schema.sql
├── requirements.txt
├── README.md
├── .gitignore
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── tests/
│   └── test_app.py
└── instance/
    └── devtask.db
```

The instance directory and local SQLite database are excluded from version control.

## Local Installation

### Prerequisites

- Python 3.13
- pip
- Git

### Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate the environment on Linux or macOS:

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Run the Application

```bash
python app.py
```

Open the application in a browser:

http://localhost:5000

### Health Check

http://localhost:5000/health

The health endpoint reports application and database connectivity status.

## REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application dashboard |
| GET | /health | Application health check |
| GET | /api/tasks | Retrieve all tasks |
| POST | /api/tasks | Create a task |
| GET | /api/tasks/{id} | Retrieve an individual task |
| PUT | /api/tasks/{id} | Update an existing task |
| PATCH | /api/tasks/{id}/status | Update task status |
| DELETE | /api/tasks/{id} | Delete a task |
| GET | /api/stats | Retrieve dashboard statistics |

## Automated Testing

Run the complete automated test suite:

```bash
python -m pytest -v
```

The initial test suite contains 25 automated tests covering application health, database operations, CRUD functionality, input validation, dashboard statistics and frontend resource availability.

Initial local testing result: 25 tests passed.

## Planned DevOps Architecture

```text
Local Development
        |
        v
Git and GitHub
        |
        +-------------------+
        |                   |
        v                   v
     Jenkins          GitHub Actions
        |                   |
        v                   v
 Automated Testing    Automated Testing
        |                   |
        v                   v
    Docker Build        Docker Build
        |                   |
        +-------------------+
                  |
                  v
              Docker Hub
                  |
                  v
        Microsoft Azure App Service
                  |
                  v
             Azure Monitor
```

Both CI/CD pipelines will be configured to independently test, build and deploy the application.

## Project Status

- [x] Application development
- [x] SQLite database integration
- [x] REST API implementation
- [x] Frontend development
- [x] Automated application testing
- [ ] GitHub repository setup
- [ ] Docker containerization
- [ ] Docker Hub integration
- [ ] Microsoft Azure deployment
- [ ] Jenkins CI/CD pipeline
- [ ] GitHub Actions CI/CD pipeline
- [ ] Azure monitoring and rollback

## Academic Purpose

This project is developed for educational purposes to demonstrate practical cloud computing, containerization, version control and DevOps concepts.

## Application Verification

- 25 automated tests passed successfully.
- Independent installation verified through Git cloning.
- SQLite database initialization verified.
- Application health endpoint verified.
