# Frontend Developer Guide

This document outlines the API endpoints and requirements for building the frontend of the Mailer application.

## Base URL
The backend is deployed on Railway. You will need to get the deployment URL from the deployment logs or dashboard.
Development URL: `http://localhost:8000`

## API Endpoints

### 1. List Emails
Fetch all stored email records.
- **Endpoint**: `GET /emails`
- **Response**: Array of email objects.

```typescript
interface EmailResponse {
  id: number;
  email: string;
  name: string;
  company_name: string;
  created_at: string; // ISO 8601 datetime
}
```

### 2. Add Email
Add a new email record to the database.
- **Endpoint**: `POST /emails`
- **Content-Type**: `application/json`
- **Body**:

```typescript
interface EmailCreate {
  email: string;
  name: string;
  company_name: string;
}
```

### 3. Delete Email
Remove an email record.
- **Endpoint**: `DELETE /emails`
- **Content-Type**: `application/json`
- **Body**:

```typescript
interface EmailDelete {
  email: string;
}
```

### 4. Generate Cold Email
Generate a cold email using AI by uploading a resume PDF.
- **Endpoint**: `POST /generate-email`
- **Content-Type**: `multipart/form-data`
- **Body**:
  - `resume`: File (Must be a PDF)
  - `job_name`: string (The job title or description)

- **Response**:
```json
{
  "email": "Generated email content..."
}
```

## Recommended Frontend Stack
- **Framework**: React, Next.js, or Vue.
- **HTTP Client**: Axios or Fetch API.
- **Styling**: Tailwind CSS (recommended).

## Notes
- The backend has CORS enabled for all origins (`*`), so you should not face CORS issues during development.
- Ensure to handle loading states, especially for the `/generate-email` endpoint as AI generation might take a few seconds.
