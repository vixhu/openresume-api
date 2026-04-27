# OpenResume API Documentation

This documentation provides a comprehensive overview of the OpenResume Backend API. It is designed to be used by an AI or developer to build a frontend application.

## Table of Contents
1. [Authentication](#authentication)
2. [Profiles](#profiles)
3. [Summaries](#summaries)
4. [Experiences](#experiences)
5. [Projects](#projects)
6. [Educations](#educations)
7. [Skills](#skills)
8. [Achievements](#achievements)
9. [Certifications](#certifications)
10. [Common Data Structures](#common-data-structures)

---

## Base URL
`http://localhost:8000` (Local Development)

## Authentication
All protected endpoints require a Bearer Token in the `Authorization` header.
**Header Format:** `Authorization: Bearer <your_access_token>`

### Auth Endpoints

#### Register User
`POST /auth/register`
- **Description:** Registers a new user and optionally their initial resume data.
- **Request Body:** `UserCreate` (See [Common Data Structures](#usercreate))
- **Response:** User registration details.

#### Login
`POST /auth/login`
- **Description:** Authenticates a user and returns an access token.
- **Request Body:**
  ```json
  {
    "email": "user@example.com",
    "password": "yourpassword"
  }
  ```
- **Response:** Access token and user information.

#### Logout
`POST /auth/logout`
- **Description:** Logs out the user and clears the refresh token cookie.
- **Response:** `{"message": "Logged out"}`

#### Forgot Password
`POST /auth/forgot-password`
- **Description:** Initiates the password reset process by sending an OTP to the user's email.
- **Request Body:**
  ```json
  {
    "email": "user@example.com"
  }
  ```

#### Verify Password OTP
`POST /auth/reset/verify-otp`
- **Description:** Verifies the OTP sent for password reset.
- **Request Body:**
  ```json
  {
    "token": "string",
    "otp": "string"
  }
  ```

#### Reset Password
`POST /auth/reset/reset-password`
- **Description:** Resets the user's password using the verified reset token.
- **Request Body:**
  ```json
  {
    "newPassword": "newpassword123",
    "resetToken": "string"
  }
  ```

#### Resend Registration OTP
`POST /auth/reset/resend-registration-otp`
- **Description:** Resends the registration verification OTP.
- **Request Body:**
  ```json
  {
    "token": "string"
  }
  ```

#### Resend Reset OTP
`POST /auth/reset/resend-reset-otp`
- **Description:** Resends the password reset OTP.
- **Request Body:**
  ```json
  {
    "token": "string"
  }
  ```

#### Verify Email
`POST /auth/verify-email`
- **Description:** Verifies user's email using a token.
- **Query Parameters:** `token` (string)

#### Password Policy Check
`POST /auth/password-policy-check` (Protected)
- **Description:** Validates a password against the system's security policy.
- **Request Body:**
  ```json
  {
    "password": "string"
  }
  ```

---

## Profiles
Endpoints for managing personal contact details and social links.

#### View Full Resume Data
`GET /profiles/` (Protected)
- **Description:** Retrieves all data associated with the user's resume (Profile, Summary, Experience, etc.).
- **Response:** A consolidated JSON object containing all sections with their respective database IDs.
  ```json
  {
    "user": { "firstName": "...", "lastName": "...", "email": "..." },
    "summary": { "id": 1, "summary": "..." },
    "experiences": [ { "id": 1, ... }, ... ],
    "projects": [ { "id": 1, ... }, ... ],
    "profiles": { "id": 1, "mobile": "...", ... },
    "skills": [ { "id": 1, "skillName": "..." }, ... ],
    "educations": [ { "id": 1, "degreeLevel": 1, "degreeLevelName": "...", "stream": 1, "streamName": "...", "university": 1, "universityName": "...", ... }, ... ],
    "achievements": [ { "id": 1, ... }, ... ],
    "certifications": [ { "id": 1, ... }, ... ]
  }
  ```

#### Add Profile
`POST /profiles/` (Protected)
- **Description:** Adds social links and mobile number.
- **Request Body:** `ProfileCreate` (See [Common Data Structures](#profilecreate))

#### Update Profile
`PUT /profiles/{profile_id}` (Protected)
- **Description:** Updates existing profile links.
- **Request Body:** `ProfileUpdate` (See [Common Data Structures](#profileupdate))

#### Check Username Availability
`GET /profiles/check-username-availability`
- **Query Parameters:** `username` (string)

#### Get University (Search)
`GET /profiles/university`
- **Query Parameters:** `search` (string)
- **Response:** List of matching universities.

#### Get Degree Levels
`GET /profiles/degree-levels`
- **Response:** List of available degree levels (ID and Name).

#### Get Streams
`GET /profiles/stream`
- **Query Parameters:** `degree_level` (int)
- **Response:** List of streams available for a specific degree level.

---

## Summaries
Endpoints for managing the "Professional Summary" or "About Me" section.

#### Add Summary
`POST /summaries/` (Protected)
- **Query Parameters:** `summary` (string)

#### Update Summary
`PUT /summaries/{summary_id}` (Protected)
- **Query Parameters:** `summary` (string)

---

## Experiences
Endpoints for managing work history.

#### Add Experience
`POST /experiences/` (Protected)
- **Request Body:** `ExperienceCreate` (See [Common Data Structures](#experiencecreate))

#### Update Experience
`PUT /experiences/{experience_id}` (Protected)
- **Request Body:** `ExperienceUpdate` (See [Common Data Structures](#experienceupdate))

#### Delete Experience
`DELETE /experiences/{experience_id}` (Protected)

---

## Projects
Endpoints for managing personal or professional projects.

#### Add Project
`POST /projects/` (Protected)
- **Request Body:** `ProjectCreate` (See [Common Data Structures](#projectcreate))

#### Update Project
`PUT /projects/{project_id}` (Protected)
- **Request Body:** `ProjectUpdate` (See [Common Data Structures](#projectupdate))

#### Delete Project
`DELETE /projects/{project_id}` (Protected)

---

## Educations
Endpoints for managing educational background.

#### Add Education
`POST /educations/` (Protected)
- **Request Body:** `EducationCreate` (See [Common Data Structures](#educationcreate))

#### Update Education
`PUT /educations/{education_id}` (Protected)
- **Request Body:** `EducationUpdate` (See [Common Data Structures](#educationupdate))

#### Delete Education
`DELETE /educations/{education_id}` (Protected)

---

## Skills
Endpoints for managing technical and soft skills.

#### Add Skill
`POST /skills/` (Protected)
- **Request Body:**
  ```json
  {
    "skillName": "JavaScript"
  }
  ```

#### Delete Skill
`DELETE /skills/{skill_id}` (Protected)

---

## Achievements
Endpoints for managing honors and awards.

#### Add Achievement
`POST /achievements/` (Protected)
- **Request Body:** `AchievementCreate` (See [Common Data Structures](#achievementcreate))

#### Update Achievement
`PUT /achievements/{achievement_id}` (Protected)
- **Request Body:** `AchievementUpdate` (See [Common Data Structures](#achievementupdate))

#### Delete Achievement
`DELETE /achievements/{achievement_id}` (Protected)

---

## Certifications
Endpoints for managing professional certifications.

#### Add Certification
`POST /certifications/` (Protected)
- **Request Body:** `CertificationCreate` (See [Common Data Structures](#certificationcreate))

#### Update Certification
`PUT /certifications/{certification_id}` (Protected)
- **Request Body:** `CertificationUpdate` (See [Common Data Structures](#certificationupdate))

#### Delete Certification
`DELETE /certifications/{certification_id}` (Protected)

---

## Common Data Structures

### UserCreate
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "securepassword",
  "resume": {
    "firstname": "John",
    "lastname": "Doe",
    "summary": "Full Stack Developer with 5 years experience.",
    "educations": [],
    "experiences": [],
    "projects": [],
    "skills": [],
    "achievements": [],
    "certifications": [],
    "profiles": null
  }
}
```

### ProfileCreate
```json
{
  "mobile": "1234567890",
  "githubURL": "https://github.com/johndoe",
  "linkedinURL": "https://linkedin.com/in/johndoe",
  "twitterURL": "https://twitter.com/johndoe",
  "behanceURL": "https://behance.net/johndoe"
}
```

### ProfileUpdate
Includes all fields from `ProfileCreate` plus:
- `userId`: (int)

### ExperienceCreate
```json
{
  "company": "Tech Corp",
  "jobRole": "Senior Engineer",
  "description": "Led a team of 5...",
  "fromDate": "2020-01-01",
  "toDate": "2023-01-01",
  "location": "New York, NY"
}
```

### ExperienceUpdate
Includes all fields from `ExperienceCreate` plus:
- `userId`: (int)

### ProjectCreate
```json
{
  "projectName": "OpenResume",
  "projectURL": "https://github.com/johndoe/openresume",
  "description": "A resume builder API",
  "fromDate": "2023-01-01",
  "toDate": null
}
```

### ProjectUpdate
Includes all fields from `ProjectCreate` plus:
- `userId`: (int)

### EducationCreate
```json
{
  "degreeLevel": 1,
  "stream": 1,
  "university": 1,
  "fromDate": "2016-08-01",
  "toDate": "2020-05-01",
  "cgpa": 3.8
}
```

### EducationUpdate
Includes all fields from `EducationCreate` plus:
- `userId`: (int)

### AchievementCreate
```json
{
  "achievementName": "Employee of the Year",
  "date": "2022-12-31"
}
```

### AchievementUpdate
Includes all fields from `AchievementCreate` plus:
- `userId`: (int)

### CertificationCreate
```json
{
  "courseName": "AWS Certified Solutions Architect",
  "issuedBy": "Amazon Web Services",
  "certificateURL": "https://aws.amazon.com/verify/..."
}
```

### CertificationUpdate
Includes all fields from `CertificationCreate` plus:
- `userId`: (int)
