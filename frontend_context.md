# Frontend Implementation Context

This file contains all the necessary information to build the frontend for the **Mailer Backend** application. Use this context to generate the code for the frontend.

## 1. Project Overview
**Name**: Mailer Frontend
**Purpose**: A web interface to manage an email database and generate cold emails using AI from PDF resumes.
**Backend**: FastAPI (Python) hosting REST endpoints.

## 2. Technology Stack & Design
- **Framework**: React (Vite)
- **Styling**: Tailwind CSS (v3.4+) + `clsx` + `tailwind-merge`
- **Icons**: Lucide React
- **HTTP Client**: Axios
- **Design System**:
  - **Theme**: Dark Mode default, Vibrant, Glassmorphism.
  - **Font**: Inter or Outfit (Google Fonts).
  - **Aesthetics**: Premium, smooth transitions, gradients, and micro-interactions.

## 3. API Specification
**Base URL**: `http://localhost:8000` (or the deployed Railway URL)

### Endpoints

#### `GET /emails`
- **Purpose**: Fetch all saved emails.
- **Response Type**: `Array<EmailResponse>`

#### `POST /emails`
- **Purpose**: Save a generated email or add a new one manually.
- **Payload**: `EmailCreate`
- **Response Type**: `EmailResponse`

#### `DELETE /emails`
- **Purpose**: Delete an email record.
- **Payload**: `{ email: string }`

#### `POST /generate-email`
- **Purpose**: Generate a cold email from a resume PDF.
- **Payload**: `FormData`
  - `resume`: File (PDF)
  - `job_name`: string
- **Response**: `{ email: string }`

### Data Types (TypeScript Interfaces)

```typescript
export interface EmailResponse {
  id: number;
  email: string;
  name: string;
  company_name: string;
  created_at: string;
}

export interface EmailCreate {
  email: string;
  name: string;
  company_name: string;
}
```

## 4. Required Components & Features

### A. Layout / Shell
- **Navbar**: Glassmorphism effect, logo, navigation links.
- **Footer**: Simple copyright, social links.

### B. Dashboard (Home)
- **Hero Section**: Welcome text with a call to action.
- **Email List Table**:
  - Display columns: Name, Email, Company, Date.
  - Actions: Delete button (with confirmation).
  - Empty state: "No emails found. Generate one now!"

### C. Generator Page (`/generate`)
- **File Upload Area**: Drag & drop zone for PDF resumes.
- **Job Description Input**: Text input for "Job Name/Role".
- **Generate Button**: Loading state with spinner/animation.
- **Result Display**:
  - Markdown renderer for the generated email.
  - "Save to Database" button (calls `POST /emails`).
  - "Copy to Clipboard" button.

## 5. Development Rules
- Use functional components and Hooks.
- Ensure responsive design (Mobile/Desktop).
- Handle API errors gracefully (Toast notifications).
- Use environment variables for the API Base URL.
