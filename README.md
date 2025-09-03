# Gmail Cleaner (Python)

Bulk-clean your Gmail using safe, testable queries.  
Preview subjects/senders, count matches, then move messages to **Trash**—without clicking through thousands of emails.

> **Safety first:** Run in **dry-run** mode to verify counts and preview headers before you trash anything.

---

## ✨ Features

- 🔎 **Search by Gmail query** (e.g., `subject:("promo" OR "newsletter") older_than:30d -is:starred`)
- 🧮 **Dry-run** mode: show match count (and optional previews) without changing anything
- 📨 **Preview metadata**: Subject, From, To, Date
- 🗑️ **Bulk move to Trash** (reversible until Gmail auto-deletes after ~30 days)

---

## ⚠️ Safety Checklist

- Start with **dry-run** (`DRY_RUN=True`)  
- Exclude important mail: `-is:starred -label:important`  
- Add time bounds: `older_than:14d` (or `newer_than:30d`)  
- Review **Trash** before permanent deletion (Gmail auto-deletes after ~30 days)

---

## 📦 Requirements

- Python 3.8+
- Google Cloud project with **Gmail API** enabled
- OAuth 2.0 **Desktop App** credentials (`credentials.json`)

Install dependencies:

```bash
pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

---

## 🔐 OAuth Setup (one-time)

1. Go to **Google Cloud Console** → APIs & Services → **Enable APIs & Services** → enable **Gmail API**.  
2. APIs & Services → **Credentials** → **Create Credentials** → **OAuth client ID** → **Desktop App**.  
3. Download as `credentials.json` and place it in this repo folder.  
4. First run will open a browser to authorize; a `token.json` will be saved for future runs.

---

## 🧪 Quick Start (Script mode)

The main script supports **dry-run**, **preview**, and **trash**.

**`gmail_cleaner.py`** (structure expected):

```python
SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]

# Edit this to your search:
QUERY = 'subject:("promo" OR "newsletter") older_than:30d -is:starred -label:important'

DRY_RUN = True   # Start True to preview only; set False to actually move to Trash
MAX_PER_PAGE = 500
```

### 1) Dry-run: count matches (safe)
```bash
python gmail_cleaner.py
```
Output shows your query and the number of matching messages. No changes are made.

### 2) Preview a few matches (Subject/From/To/Date)
The script contains lines for printing preview metadata in the console (after counting):

### 3) Move matches to Trash (irreversible after 30 days)
Set `DRY_RUN = False` and re-run:
```bash
python gmail_cleaner.py
```

---

## 🧪 Example Gmail Queries

- Newsletters older than 30 days, excluding important/starred  
  ```
  subject:("promo" OR "newsletter") older_than:30d -is:starred -label:important
  ```
- Obvious spam phrases  
  ```
  "win a prize" OR "extended warranty"
  ```
- Specific sender domain, not starred  
  ```
  from:*@example.com -is:starred
  ```
- Marketing from multiple domains, older than 60 days  
  ```
  (from:*@mailchimp.com OR from:*@sendgrid.net OR from:*@hubspot.com) older_than:60d -is:starred
  ```

> Tip: You can test your query in Gmail’s search bar first to sanity-check results.

---

## 🔒 Privacy

- OAuth tokens are stored **locally** in `token.json`.  
- Email content is not uploaded anywhere; the script talks directly to Google’s Gmail API.

## 📄 License

MIT (see `LICENSE`)

---
