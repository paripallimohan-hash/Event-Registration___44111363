# AI-23: Event Registration Insight & Mailer

A Streamlit application that analyses event registrations with Pandas and drafts targeted follow-up emails using the Groq API.

## Features
- CSV upload, required-column validation, and data preview
- Attendance rate and average feedback by event and department (computed with Pandas)
- Dashboard charts
- Groq-generated thank-you, we-missed-you, and new-event invitation email drafts
- Python-side placeholder replacement and unfilled-placeholder validation
- One-paragraph HOD event report
- Clear handling for missing keys, invalid CSVs, and API errors

## Tech stack
Python, Streamlit, Pandas, Groq API

## Project structure
```text
AI23_Event_Registration_Insight_Mailer/
├── app.py
├── utils.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── data/
│   └── event_registrations.csv
├── prompts/
│   ├── email_prompt.txt
│   └── hod_report_prompt.txt
└── tests/
    └── test_utils.py
```

## Setup (Windows)
1. Install Python 3.10 or newer.
2. Open Command Prompt in this project folder.
3. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .venv\\Scripts\\activate
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env` and add your Groq API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```
   Never commit `.env` or expose your API key.
6. Run:
   ```bash
   streamlit run app.py
   ```
7. Upload `data/event_registrations.csv` in the app.

## Groq model
Default model: `llama-3.3-70b-versatile`. You can change the model in the sidebar if your Groq account supports a different current model.

## AI workflow and prompts
- Email generation sends only the selected event name, department, email type, and generic placeholders. It does not send names, registration IDs, or email addresses.
- The model must include `{name}`, `{event}`, and `{department}` placeholders.
- Python fills placeholders locally and checks whether any `{placeholder}` remains.
- HOD report generation sends only the aggregate event metrics calculated by Pandas.
- See the `prompts/` directory for prompt templates.

## Dataset
`data/event_registrations.csv` is a synthetic sample dataset with 150 registrations. It contains the seven required columns from the assignment. No real personal information is included.

## Tests
Run:
```bash
python -m unittest discover -s tests -v
```
See `test-log.md` for the test cases and recorded results. Tests cover required columns, empty data, attendance validation, year and feedback ranges, metrics, zero-attendance events, one-registration departments, and placeholder safety.

## Deployment (Streamlit Community Cloud)
1. Push this project to a GitHub repository.
2. Create a Streamlit Community Cloud app pointing to `app.py`.
3. In the app's settings, add `GROQ_API_KEY` under Secrets:
   ```toml
   GROQ_API_KEY = "your_groq_api_key_here"
   ```
4. Deploy and test using the sample CSV.
5. Add the deployed URL to this README after deployment.

A live deployment cannot be created from this project package because it requires your GitHub and Streamlit accounts and your private Groq API key.

## Responsible AI checklist
- Use synthetic or approved data only.
- Do not upload confidential or personal contact details.
- No real email addresses are sent to Groq.
- Verify tone and factual details before using generated drafts.
- The app drafts emails only; it does not send them.
