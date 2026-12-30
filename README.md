\# Job Application Tracker



A Streamlit app to track job applications and compare job descriptions with your skills.



\*\*Live app:\*\* https://nishi-jobs-tracker.streamlit.app/



\## Features



\- Add, update and delete job applications

\- Dashboard: total, interviews, offers and response rate

\- Filter by stage and search by company or role

\- Job description analyzer with two modes:

&#x20; - \*\*Keyword mode:\*\* matches a fixed list of tech skills, no API key needed

&#x20; - \*\*AI mode:\*\* uses Groq (`openai/gpt-oss-120b`), and falls back to keyword mode if it fails



\## Built with



Python, Streamlit, SQLite and the Groq API



\## Run locally (Windows PowerShell)



```powershell

git clone https://github.com/Nishithayb/job-tracker.git

cd job-tracker

python -m venv .venv

.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt

.\\.venv\\Scripts\\python.exe -m streamlit run app.py

```



For AI mode, create `.streamlit/secrets.toml` (see `secrets.toml.example`):



```toml

GROQ\_API\_KEY = "your-key"

```



\## Note



The online demo uses a temporary SQLite database shared by all visitors. Do not enter private information.

