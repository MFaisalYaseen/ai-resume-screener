# AI Resume Screener 🤖

A Django REST API that uses **GPT-4** to automatically screen resumes against job descriptions. Upload a PDF or DOCX resume, provide a job description, and get an instant AI-powered match score with detailed breakdown.

## Features

- 📄 Resume upload (PDF & DOCX support)
- 📦 Bulk resume upload — screen multiple resumes at once, ranked by score
- 🤖 GPT-4 powered analysis
- 📊 Match score (0–100) with detailed breakdown
- ✅ Matched skills & missing skills detection
- 💼 Recommendation: Shortlist / Consider / Reject
- 📈 Dashboard stats — totals, average score, top skills
- 📥 CSV export — download screenings with filters
- 🔐 JWT Authentication
- 📁 SQL Server database
- 📖 Swagger API documentation

## Tech Stack

- **Backend:** Django 4.2 + Django REST Framework
- **AI:** OpenAI GPT-4
- **Database:** Microsoft SQL Server (mssql-django)
- **Auth:** JWT (SimpleJWT)
- **Docs:** drf-yasg (Swagger)

## Project Structure

```
AIResumeScreener/
├── AIResumeScreener/        # Main Django app
│   ├── models.py            # ResumeScreening, JobDescription models
│   ├── serializers.py       # DRF serializers
│   ├── views.py             # API views (GenericAPIView)
│   ├── functions.py         # AI logic (PDF extract + GPT-4)
│   ├── urls.py              # App URL patterns
│   └── admin.py             # Django admin config
├── _AIResumeScreener/       # Django project config
│   ├── settings.py
│   └── urls.py
├── .env.example             # Environment variables template
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone & Install

```bash
git clone https://github.com/yourusername/ai-resume-screener.git
cd ai-resume-screener
pip install -r requirements.txt
```

### 2. Environment Variables

```bash
cp .env.example .env
```

Edit `.env`:
```
SECRET_KEY=your-secret-key
OPENAI_API_KEY=sk-proj-your-key
DB_NAME=AIResumeDB
DB_HOST=localhost
DB_TRUSTED=yes
```

### 3. Database Setup

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 4. Run

```bash
python manage.py runserver
```

API Docs: `http://localhost:8000/swagger/`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/resume/screenresume` | Upload single resume + screen with AI |
| POST | `/api/resume/bulkscreenresume` | Upload multiple resumes — returns ranked list |
| GET | `/api/resume/screenings` | List all screenings (filter by status, job_title) |
| GET | `/api/resume/screening/{id}` | Get single screening detail |
| DELETE | `/api/resume/screening/{id}` | Soft delete a screening |
| GET | `/api/resume/screeningsexport` | Download screenings as CSV |
| GET | `/api/resume/jobdescriptions` | List job descriptions |
| POST | `/api/resume/jobdescriptions` | Create job description |
| GET | `/api/resume/dashboardstats` | Summary stats — totals, avg score, top skills |
| POST | `/api/token` | Get JWT token |
| POST | `/api/token/refresh` | Refresh JWT token |

## Sample Requests

### Single Resume Screen
**POST** `/api/resume/screenresume`

```
Headers:
  Authorization: Bearer <your_jwt_token>
  Content-Type: multipart/form-data

Body (form-data):
  candidate_name: John Doe
  email: john@example.com
  job_title: Python Developer
  resume_file: [upload PDF/DOCX]
  job_description: We are looking for a Python Django developer with 3+ years experience...
```

**Response:**
```json
{
  "msg": "Resume screened successfully.",
  "data": {
    "id": 1,
    "candidate_name": "John Doe",
    "match_score": 78,
    "status": "Shortlist",
    "ai_analysis": {
      "match_score": 78,
      "candidate_summary": "Experienced Python developer with strong Django background.",
      "matched_skills": ["Python", "Django", "REST APIs", "SQL"],
      "missing_skills": ["Docker", "AWS"],
      "experience_match": "Good",
      "strengths": ["Strong backend skills", "API development experience"],
      "weaknesses": ["No cloud experience mentioned"],
      "recommendation": "Shortlist",
      "recommendation_reason": "Strong technical match, minor gaps in DevOps."
    }
  }
}
```

---

### Bulk Resume Screen
**POST** `/api/resume/bulkscreenresume`

```
Headers:
  Authorization: Bearer <your_jwt_token>
  Content-Type: multipart/form-data

Body (form-data):
  resumes: [file1.pdf, file2.pdf, file3.docx]   ← multiple files
  job_title: Backend Engineer
  job_description: Looking for a Python Django developer...
```

**Response:**
```json
{
  "msg": "3 resume(s) screened successfully.",
  "total_uploaded": 3,
  "total_screened": 3,
  "total_failed": 0,
  "ranked_results": [
    {
      "id": 6,
      "candidate_name": "ali_resume",
      "match_score": 90,
      "status": "Shortlist",
      "matched_skills": ["Python", "Django", "FastAPI"],
      "missing_skills": [],
      "recommendation_reason": "Excellent match across all required skills."
    },
    {
      "id": 7,
      "candidate_name": "sara_resume",
      "match_score": 72,
      "status": "Consider",
      "matched_skills": ["Python", "Django"],
      "missing_skills": ["FastAPI", "Redis"],
      "recommendation_reason": "Good core skills, some gaps in async stack."
    }
  ],
  "failed": []
}
```

---

### Dashboard Stats
**GET** `/api/resume/dashboardstats`

```
Headers:
  Authorization: Bearer <your_jwt_token>
```

**Response:**
```json
{
  "total_screened": 5,
  "total_shortlist": 1,
  "total_consider": 1,
  "total_reject": 2,
  "total_pending": 1,
  "average_score": 43.8,
  "top_missing_skills": [
    { "skill": "FastAPI", "count": 2 },
    { "skill": "Docker", "count": 1 }
  ],
  "top_matched_skills": [
    { "skill": "Python", "count": 4 },
    { "skill": "Django", "count": 4 }
  ]
}
```

---

### CSV Export
**GET** `/api/resume/screeningsexport`

Optional filters:
```
?status=Shortlist
?job_title=Backend Engineer
?status=Shortlist&job_title=Backend Engineer
```

Returns a downloadable `resume_screenings.csv` file.

## License

MIT