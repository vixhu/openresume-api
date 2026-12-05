
# OpenResume API

The official backend API for OpenResume, a resume-building platform designed to help users create, manage, and maintain professional, ATS-friendly resumes.

Built with FastAPI, focusing on modular architecture, secure authentication, structured data management, and maintainability.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=flat-square&logo=mysql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square)
![AWS](https://img.shields.io/badge/AWS-232F3E?style=flat-square&logo=amazonwebservices&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)

## Overview

OpenResume API provides the backend infrastructure for a modern resume-building platform. It handles user authentication, profile management, resume data, media uploads, and communication between the client application and the database.

The platform is designed to simplify the resume-building experience while maintaining a structured and extensible backend architecture.

## Features

### Authentication & Account Management

- User registration and login
- Token-based authentication
- Email verification using OTP
- Password policy validation
- Password reset functionality
- Protected API endpoints

### Resume Management

- Personal and professional information
- Professional summary
- Work experience
- Educational qualifications
- Projects and portfolios
- Technical and professional skills
- Certifications
- Achievements
- Resume data creation, retrieval, and updates

### Profile & Media Management

- User profile management
- Profile image uploads
- Cloud-based media storage
- Structured resume data persistence

### Backend Infrastructure

- RESTful API architecture
- Relational database integration
- Request validation and serialization
- Environment-based configuration
- Interactive API documentation
- Automated deployment workflows

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Backend programming language |
| FastAPI | REST API framework |
| MySQL | Relational database |
| SQLAlchemy | Object-relational mapping |
| Pydantic | Data validation and serialization |
| JWT | Token-based authentication |
| Cloudinary | Media storage and management |
| Uvicorn | ASGI server |
| AWS EC2 | Server infrastructure |
| GitHub Actions | Deployment automation |
| OpenAPI | API specification |

## Architecture

```mermaid
flowchart TD
    A[Client Application] --> B[FastAPI Backend]
    B --> C[Authentication]
    B --> D[Resume Management]
    B --> E[Profile Management]
    C --> F[SQLAlchemy ORM]
    D --> F
    E --> F
    F --> G[(MySQL Database)]
    E --> H[Cloudinary]
```

## Project Structure

```text
openresume-api/
├── .github/
│   └── workflows/          # Deployment workflows
├── app/                    # Application source code
├── uploads/
│   └── profile_images/     # Profile image storage
├── .gitignore
├── API_DOCUMENTATION.md    # API reference
├── requirements.txt        # Project dependencies
└── README.md               # Project documentation
```

## Resume Data Model

The resume data is organized into independent sections to simplify updates, validation, and future extensions.

| Entity | Description |
| --- | --- |
| User | Account and authentication information |
| Profile | Personal and contact information |
| Summary | Professional summary |
| Education | Educational qualifications |
| Experience | Employment history |
| Project | Personal and professional projects |
| Skill | Technical and professional skills |
| Certification | Professional certifications |
| Achievement | Awards and accomplishments |

## Getting Started

### Prerequisites

- Python
- pip
- MySQL
- Git

### 1. Clone the repository

```bash
git clone https://github.com/vixhu/openresume-api.git
cd openresume-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows**

```bash
.venv\Scripts\activate
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the environment

Configure the required application settings, including:

- Database connection
- Authentication secret
- Token expiration settings
- Email service credentials
- Cloudinary credentials

Keep sensitive credentials outside the source code and never commit them to version control.

### 5. Start the application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

http://localhost:8000

## API Documentation

Detailed endpoint documentation is available in the [API Documentation](./API_DOCUMENTATION.md).

Interactive documentation is also provided through FastAPI.

| Documentation | URL |
| --- | --- |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| OpenAPI Schema | http://localhost:8000/openapi.json |

## Deployment

The repository includes GitHub Actions workflows for automated deployment to AWS EC2.

```mermaid
flowchart LR
    A[Git Push] --> B[GitHub Actions]
    B --> C[AWS EC2]
    C --> D[FastAPI Application]
    D --> E[(Database)]
```

## Security

The application is designed around the following security practices:

- Token-based authentication
- Protected user resources
- Password validation
- Request data validation
- Environment-based secret management
- User-specific resume data access

## Development Principles

- Separation of concerns
- Modular backend architecture
- Consistent REST API design
- Structured relational data models
- Maintainable application logic
- Secure configuration management

## Roadmap

- [ ] Resume version history
- [ ] Multiple resumes per user
- [ ] ATS compatibility scoring
- [ ] AI-powered resume suggestions
- [ ] Resume export functionality
- [ ] Public resume sharing
- [ ] Automated test coverage
- [ ] Docker support
- [ ] API monitoring

## Author

Designed and developed by **Viswajith KS**.

[GitHub](https://github.com/vixhu)
