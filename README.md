# 🚀 SkillPath AI
### AI-Powered Competency Gap Analysis & Personalized Learning Platform

<p align="center">
  <strong>Discover Your Skill Gaps. Build Your Future. Learn Smarter.</strong>
</p>

<p align="center">
  An intelligent learning platform that evaluates your technical competencies, identifies skill gaps, and generates personalized learning pathways to help you achieve your career goals.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-Framework-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Google-Gemini_AI-4285F4?style=for-the-badge&logo=google&logoColor=white" alt="Gemini AI">
  <img src="https://img.shields.io/badge/Status-Active_Development-success?style=for-the-badge" alt="Status">
</p>

<p align="center">
  <a href="#-overview">Overview</a> •
  <a href="#-features">Features</a> •
  <a href="#-how-it-works">Workflow</a> •
  <a href="#-technology-stack">Tech Stack</a> •
  <a href="#-installation--setup">Installation</a>
</p>

---

## 📌 Overview

**SkillPath AI** is an AI-powered competency assessment and personalized learning platform designed to bridge the gap between a learner's current skills and their desired career requirements.

Traditional learning platforms provide courses without necessarily understanding what an individual needs to improve.

SkillPath AI takes a different approach.

It evaluates a learner's knowledge through role-specific assessments, calculates competency scores, identifies areas requiring improvement, and uses AI to generate personalized learning plans.

Whether someone wants to become a Frontend Developer, Data Analyst, Backend Developer, or pursue another technical career, SkillPath AI helps them understand what to learn next.

### 🎯 Our Mission

To make technical learning more personalized, measurable, and career-oriented through intelligent competency analysis and AI-driven recommendations.

---

## ✨ Key Features

### 1. 👤 User Authentication & Profile
- User registration and login.
- Personalized learner profiles.
- Session-based navigation.
- Individual learning workflows.

### 2. 🎯 Career-Based Competency Assessment
- Select your desired technical career.
- Take role-specific diagnostic assessments.
- Evaluate knowledge across multiple competencies.
- Questions organized by difficulty levels.

### 3. 📊 Intelligent Skill Gap Analysis
- Calculate competency scores using Python.
- Compare current performance against target competency requirements.
- Identify strengths and weaknesses.
- Assign priorities to skill gaps.

### 4. 🤖 AI-Powered Personalized Learning Plans
- Gemini-powered learning-plan generation.
- Personalized recommendations based on verified assessment results.
- Structured learning activities.
- Rule-based fallback when AI services are unavailable.

### 5. 📚 Curated Learning Resources
- Role-specific learning materials.
- Resources organized by skill and module.
- Search and filtering options.
- Difficulty levels and estimated learning duration.
- Direct access to curated learning links.

### 6. 🧠 AI-Generated Practice Questions
- Generate personalized practice questions using Gemini.
- Use a local question bank when AI is unavailable.
- Validate generated outputs before displaying them.
- Reinforce weak competencies through practice.

### 7. 📈 Learning Progress & Analytics
- Track completed learning tasks.
- Record assessment attempts.
- Monitor learning progress.
- Visualize progress through analytics and charts.

---

## 🔄 How It Works

The platform follows a structured learning journey:

```mermaid
flowchart TD
    A([Start]) --> B[Register / Login]
    B --> C[Create Learner Profile]
    C --> D[Select Target Career]
    D --> E[Take Diagnostic Assessment]
    E --> F[Calculate Competency Scores]
    F --> G[Identify Skill Gaps]
    G --> H[Generate Personalized Learning Plan]
    H --> I[Explore Curated Resources]
    I --> J[Practice with AI / Question Bank]
    J --> K[Track Learning Progress]
    K --> L[Review Analytics]
    L --> M([Continuous Improvement])
```

### Learning Cycle

| Stage | Description |
|---|---|
| Assess | Evaluate existing technical knowledge |
| Analyze | Identify competency gaps |
| Recommend | Generate personalized learning plans |
| Learn | Explore curated learning resources |
| Practice | Attempt practice questions |
| Track | Monitor progress and performance |

---

## 💼 Supported Career Paths

The platform currently includes competency frameworks and role-specific question banks for the following careers:

| # | Career Path |
|---|---|
| 01 | Frontend Developer |
| 02 | Data Analyst |
| 03 | Backend Developer |
| 04 | Full Stack Developer |
| 05 | DevOps Engineer |
| 06 | UI/UX Designer |
| 07 | Machine Learning Engineer |
| 08 | Cloud Architect |
| 09 | Cybersecurity Analyst |

**Note:** Frontend Developer and Data Analyst have fuller question banks. Other career paths currently contain starter/example questions that can be expanded.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic and calculations |
| Streamlit | Interactive web application |
| Google Gemini API | AI-powered learning plans and practice questions |
| Pandas | Structured data processing |
| CSV | Competency, assessment, resource and progress data |
| Matplotlib / Plotting libraries | Data visualization and analytics |
| Pytest | Automated testing |

---

## 🏗️ Project Architecture

The application follows a modular architecture that separates user interface, competency calculations, AI services, recommendations, and data storage.

```text
SkillPath_AI/
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── competencies.csv
│   ├── questions.csv
│   ├── resources.csv
│   └── questions/
│       ├── frontend_developer.csv
│       ├── data_analyst.csv
│       ├── backend_developer.csv
│       ├── full_stack_developer.csv
│       ├── devops_engineer.csv
│       ├── ui_ux_designer.csv
│       ├── machine_learning_engineer.csv
│       ├── cloud_architect.csv
│       └── cybersecurity_analyst.csv
│
├── modules/
│   ├── scoring.py
│   ├── gap_analysis.py
│   ├── simulation.py
│   ├── ai_service.py
│   ├── prompts.py
│   ├── recommendations.py
│   ├── analytics.py
│   └── storage.py
│
├── utils/
│   ├── auth.py
│   ├── session.py
│   ├── ui.py
│   └── resources_view.py
│
├── scripts/
│   ├── build_dataset.py
│   └── check_links.py
│
└── tests/
```

### Core Modules

- **scoring.py** – Calculates competency assessment scores.
- **gap_analysis.py** – Identifies competency gaps and priority levels.
- **ai_service.py** – Integrates Gemini AI services.
- **prompts.py** – Manages prompts for AI-generated content.
- **recommendations.py** – Matches learning resources to identified gaps.
- **analytics.py** – Handles learning progress analytics.
- **storage.py** – Manages local progress and assessment data.
- **simulation.py** – Supports assessment simulation functionality.

---

## ⚙️ Installation & Setup

Follow these steps to run SkillPath AI locally.

### Prerequisites

- Python 3.10 or later recommended.
- pip package manager.
- Git.
- Google Gemini API key (optional).

### 1. Clone the Repository

```bash
git clone https://github.com/hemanth-arc5/AI-Powered-Competency-Gap-Personalized-Learning-Platform.git
```

### 2. Navigate to the Project

```bash
cd AI-Powered-Competency-Gap-Personalized-Learning-Platform
```

### 3. Create a Virtual Environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows**

```bash
py -m venv .venv
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal, usually:

```text
http://localhost:8501
```

---

## 🔑 Gemini API Configuration

Gemini integration is optional.

The application can operate without an API key using its rule-based learning-plan fallback and local practice question bank.

To enable Gemini-powered functionality:

**Step 1:** Obtain an API key from Google AI Studio:

https://aistudio.google.com/apikey

**Step 2:** Create the Streamlit secrets directory and file:

```bash
mkdir -p .streamlit
touch .streamlit/secrets.toml
```

**Step 3:** Add your API key:

```toml
GEMINI_API_KEY = "YOUR_API_KEY_HERE"
```

**Step 4:** Restart the application.

⚠️ **Security Notice**

- Never upload your actual API key to GitHub.
- Keep `.streamlit/secrets.toml` out of version control.
- Use the provided `secrets.toml.example` as a configuration reference.
- Never expose API credentials in screenshots or public documentation.

---

## 🧪 Testing

We use Pytest to validate application functionality and data integrity.

Run the test suite:

```bash
python -m pytest -q
```

Check curated resource links:

```bash
python scripts/check_links.py
```

The resource checker identifies links as:
- `OK` – Link is accessible.
- `BLOCKED` – Website prevents automated checking.
- `BROKEN` – Link appears to be unavailable.

---

## 👥 Team Contributions

This project was developed collaboratively, with each member contributing to a different part of the platform.

| Team Member | Responsibility | Contributions |
|---|---|---|
| Member 1 | UI & Integration | Streamlit interface, authentication, navigation and workflow integration |
| Member 2 | Competency Analysis | Competency framework, assessments, scoring and gap analysis |
| Member 3 | Agentic AI & Prompt Engineering | Gemini integration, prompt engineering, learning-plan generation, practice-question generation and output validation |
| Member 4 | Recommendations & Analytics | Curated learning resources, recommendations, progress tracking and analytics |

---

## 🔮 Future Enhancements

Potential improvements for future versions include:

- Advanced learner performance analytics.
- Adaptive assessments based on learner performance.
- Expanded question banks for all career paths.
- More detailed learning recommendations.
- Long-term learner progress history.
- Production-ready authentication and database integration.
- Deployment as a publicly accessible web application.

---

## ⚠️ Project Limitations

- This project is currently a prototype.
- Authentication is intended for demonstration and is not production-grade.
- Progress data is stored locally using CSV files.
- Some career paths have starter question banks that need further expansion.
- AI-generated content and external learning resources should be reviewed before use.

---

## 🌟 Why SkillPath AI?

SkillPath AI brings together competency assessment, skill-gap identification, AI-assisted learning recommendations, and progress tracking in one platform.

Instead of asking learners to figure out what to study next, it helps them identify their weaknesses and follow a structured learning journey toward their career goals.

**Learn with direction. Improve with purpose. Grow with confidence.**

---

<p align="center">
  <strong>Built with ❤️ by Team SkillPath AI</strong>
  <br>
  <sub>Turning skill gaps into learning opportunities.</sub>
</p>

<p align="center">
  ⭐ If you find this project interesting, consider giving the repository a star!
</p>
