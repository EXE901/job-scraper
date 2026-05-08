# 🔍 Job Scraper

A Python web scraper that automates job searching on Indeed using Selenium. Searches by keyword and location, collects job listings across multiple pages, and exports results to CSV.

---

## 📸 Example Output

```
🔍 Searching for 'python developer' in 'remote'...
  📄 Scraping page 1...
  ✅ [1] Python Developer — TechCorp (Remote)
  ✅ [2] Backend Engineer (Python) — StartupXYZ (Remote)
  ✅ [3] Python Software Engineer — OpenSource Co (Remote)
  📄 Scraping page 2...
  ✅ [4] Junior Python Dev — DevAgency (Remote)
  ...
  ✅ No more pages.

💾 Saved 20 jobs to 'jobs_python_developer_20240115_143022.csv'

📊 Summary:
   Keyword:  python developer
   Location: remote
   Jobs found: 20
   Output: jobs_python_developer_20240115_143022.csv
```

CSV output:

| title | company | location | salary | url | scraped_at |
|---|---|---|---|---|---|
| Python Developer | TechCorp | Remote | $90,000/yr | https://indeed.com/... | 2024-01-15 14:30 |
| Backend Engineer | StartupXYZ | Remote | Not listed | https://indeed.com/... | 2024-01-15 14:30 |

---

## 🛠️ Tech Stack

- **Python 3.10+**
- **Selenium 4** — browser automation
- **webdriver-manager** — automatic ChromeDriver management
- **csv** — built-in CSV export

---

## ⚙️ Installation

**1. Clone the repo**
```bash
git clone https://github.com/YOUR_USERNAME/job-scraper.git
cd job-scraper
```

**2. Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Make sure Google Chrome is installed on your machine**

---

## 🚀 Usage

**Basic usage — uses defaults (python developer, remote, 20 jobs)**
```bash
python scraper.py
```

**Custom keyword and location**
```bash
python scraper.py --keyword "backend developer" --location "Cairo"
```

**Scrape more jobs**
```bash
python scraper.py --keyword "data engineer" --location "remote" --max 50
```

**Run headlessly (no browser window)**
```bash
python scraper.py --keyword "devops engineer" --headless
```

**Custom output filename**
```bash
python scraper.py --keyword "python" --output my_results.csv
```

**All options**
```bash
python scraper.py --keyword "software engineer" --location "remote" --max 30 --headless --output results.csv
```

---

## 📁 Project Structure

```
job-scraper/
├── scraper.py          # main scraper script
├── requirements.txt    # pip dependencies
├── .gitignore          # ignored files
└── README.md           # this file
```

---

## 🔧 How It Works

1. **Browser setup** — launches Chrome (visible or headless) with bot-detection avoidance options
2. **Search** — navigates to Indeed and fills in the search form with your keyword and location
3. **Scraping** — extracts title, company, location, salary, and URL from each job card
4. **Pagination** — automatically clicks Next and continues scraping until max jobs reached
5. **Export** — saves all results to a timestamped CSV file

---

## ⚠️ Notes

- Indeed occasionally changes their HTML structure which may require updating CSS selectors
- Add delays between requests to avoid rate limiting (`time.sleep` is already included)
- Scraped data is excluded from git via `.gitignore` — results stay local only
- For educational purposes — check Indeed's Terms of Service before large-scale use

---

## 📄 License

MIT
