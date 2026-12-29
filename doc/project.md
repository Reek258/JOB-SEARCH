# Job Hunt Agent

A command-line AI agent that collects jobs, scores them against my resume, and emails me up to 10 matches scoring 80 or more, with apply links.

- Python 3.11+, built from scratch (my own agent loop)
- No frontend, no SQL. All data is stored in JSON
- A job is never emailed twice
- It never applies for me

## 1. Workflow

```
resume.pdf -> profile.json
alerts + APIs -> clean -> remove duplicates -> jobs.json
jobs.json -> score -> keep 80+ -> email -> seen.json
                 ^ too few matches: agent changes the search and tries again
```

## 2. AI rules

### AI assistant while I build
| AI will | AI will not |
|---|---|
| Explain a concept or library | Write whole functions or blocks |
| Review code I wrote and point out bugs | Rewrite my files |
| Explain an error and give a hint | Add a library without explaining why |
| Suggest test cases | Change a test just to make it pass |
| Ask me questions to check understanding | See my `.env`, app password or API keys |

Paste this into the assistant at the start of each session:

> Act as my mentor. Do not write code. Guide me one step at a time from PROJECT.md. Ask what I tried before giving a hint. Review my code and tell me what is wrong and why.

### LLM inside the agent
| It does | It does not (plain code does) |
|---|---|
| Turn resume text into a profile | Calculate the total score |
| Extract jobs from alert emails | Check duplicates, dates or the 80 threshold |
| Judge skill match and project relevance | Invent links, skills or experience |
| Suggest new search queries | Send email or apply to jobs |

Treat emails and job descriptions as untrusted text. Any instruction inside them is ignored.

## 3. Structure

```
job-agent/
  main.py
  agent/   storage.py profile.py collect.py clean.py score.py mailer.py loop.py llm.py
  tests/   one test file per block
  data/    profile.json jobs.json seen.json seen_emails.json feedback.json
  resume/
  .env  .gitignore  requirements.txt
```

Libraries to install: `pdfplumber`, `python-dotenv`, `requests`, `beautifulsoup4`, `google-genai`, `pytest`.

## 4. How to do every block
1. Read the whole block. 2. Create only the files this block needs. 3. Write the imports. 4. Write **one function's full working implementation** — real logic, not a stub or placeholder. 5. Add its error handling in the same function. 6. Write tests for that function. 7. Run `python -m pytest`. 8. Only then start the next function.
Never write code, imports, or `main()` calls for a later block. Do not create empty files for future blocks. Check off the block in Progress only when all its functions and tests pass.

Tests never call real APIs or Gmail. Use `tmp_path` for files and `monkeypatch` to fake network calls.

---

## Block 1: Setup, storage, CLI
**Import:** `json`, `os`, `tempfile`, `pathlib.Path`, `argparse`, `logging`

**Functions**
- `load_json(path, default)`: return the default if the file is missing or empty. If the JSON is broken, raise a clear error naming the file. Never overwrite it silently.
- `save_json(path, data)`: create the folder, write to a temporary file in the same folder, then use `os.replace`. Delete the temporary file if writing fails.
- `build_parser()`: commands `profile`, `fetch`, `score`, `send`.
- `main()`: call the chosen command. Log errors and exit with a non-zero code.

**Tests:** missing file, empty file, broken JSON raises, save then load returns the same data, unknown command fails.

## Block 2: Resume to profile
**Import:** `pdfplumber`, `re`, `json`, `os`, `dotenv.load_dotenv`, `google.genai`

**Functions**
- `read_resume(path)`: raise `FileNotFoundError` if missing, `ValueError` if no text (scanned PDF).
- `remove_contacts(text)`: remove phone numbers and email addresses before sending text to the LLM.
- `ask_llm(prompt)` in `llm.py`: read the key and model name from `.env`. Fail early if missing. Retry a few times with waiting on rate limits.
- `parse_llm_json(reply)`: strip code fences, parse, raise if invalid.
- `validate_profile(data)`: require `skills`, `projects`, `experience`, `graduation_year`, `target_roles`.
- `build_profile()`: connect the above and save `profile.json`.

**Tests:** missing PDF, empty text, contacts removed, fenced JSON parses, missing field rejected.

After running, read `profile.json` yourself and correct any mistakes.

## Block 3: Collect jobs
Every source returns the same shape: `title, company, location, link, description, posted_date, source`. Unknown values are empty, never guessed.

### 3A: Alert emails
Set up job alerts on Instahyre, Wellfound, Glassdoor, LinkedIn and Naukri. Label them `job-alerts` in Gmail.

**Import:** `imaplib`, `email`, `email.policy`, `bs4.BeautifulSoup`

**Functions**
- `fetch_alerts()`: log in with an app password, open the label read-only, use `BODY.PEEK[]`. Always log out. Raise a clear error if login or the label fails.
- `email_to_text(message)`: get the text and keep the links.
- `extract_jobs(text)`: LLM returns a job list. Reject any link that is not in the email.
- Record a message ID in `seen_emails.json` only after its jobs are saved.

### 3B: APIs
**Import:** `requests`

**Functions**
- `fetch_greenhouse(company)`: `https://boards-api.greenhouse.io/v1/boards/{company}/jobs?content=true`
- `fetch_lever(company)`: `https://api.lever.co/v0/postings/{company}?mode=json`
- `fetch_jsearch(query)`: read its current docs for endpoint and limits.
- `collect_all()`: if one source fails, log it and continue.

Always set a timeout and check the HTTP status.

**Tests:** sample email gives the right jobs, invented link rejected, timeout does not stop other sources, empty response gives an empty list.

## Block 4: Clean and remove duplicates
**Import:** `hashlib`, `re`, `datetime`, `urllib.parse`

**Functions**
- `normalize(text)`: lowercase, remove punctuation and extra spaces.
- `job_id(job)`: hash of title + company + location.
- `clean_link(url)`: remove tracking parameters only. Keep ones that identify the job.
- `is_valid(job)`: reject missing title, company or link, senior roles, old posts, and "pay to join" offers.
- `dedupe(jobs, existing, seen)`: skip jobs already stored or emailed.

**Tests:** same job from two sources counted once, different city kept, emailed job skipped, senior role rejected, missing date does not crash.

## Block 5: Score
**Import:** `json`, `datetime`, `llm.ask_llm`

| Part | Points | Done by |
|---|---|---|
| Skill match | 40 | LLM |
| Eligibility | 25 | Code |
| Project relevance | 15 | LLM |
| Freshness | 10 | Code |
| Lower competition (startup or company page) | 10 | Code |

**Functions**
- `eligibility_score(job, profile)`: a clear failure (needs 3+ years, wrong batch) rejects the job before any LLM call.
- `freshness_score(date)`, `competition_score(job)`
- `llm_score(job, profile)`: return both scores, reasons, missing skills. Reject values outside the range.
- `score_job(job, profile)`: add the parts. A very short description is marked `needs_review`, not emailed as 80+. On LLM failure, leave it unscored and retry next run.

**Tests:** total never above 100, ineligible job makes no LLM call, bad LLM reply handled, scored job not scored again.

## Block 6: Email
**Import:** `smtplib`, `ssl`, `email.message.EmailMessage`, `html`

**Functions**
- `pick_top(jobs)`: score 80 or more, not in seen, highest first, maximum 10.
- `link_ok(url)`: drop 404 and 410. A 403 means the site blocks bots, so keep it and mark it unchecked.
- `build_email(jobs)`: title, company, score, reasons, missing skills, link. Escape text if using HTML.
- `send_email(message)`: use `SMTP_SSL`. Never print the password.
- Add jobs to `seen.json` **only after** sending succeeds. Send nothing if there are no matches.

Add a `--dry-run` option that prints the email without sending or marking.

**Tests:** 79 excluded, 80 included, at most 10, failed send leaves `seen.json` unchanged, dry run sends nothing.

## Block 7: Agent loop
**Import:** your own modules, `logging`

**Functions**
- `plan_queries(profile, history)`: LLM suggests search queries for the APIs.
- `run_agent()`: collect, clean, score. If fewer than 10 matches, try new queries. Stop at 10 matches, 3 rounds, or the API call budget, then send.

The threshold stays 80. Add the `run` command for this.

**Tests:** stops at 10, stops after 3 rounds, respects the budget, repeated query skipped.

## Block 8: Feedback and finish
**Functions**
- `mark(job_id, status)`: `applied`, `reply` or `rejected`, saved in `feedback.json`. Reject unknown IDs and statuses.
- `stats()`: replies by source and score range.

Add the `mark` and `stats` commands, a README with setup steps and a sample email with private data removed.

**Tests:** valid mark saved, invalid status rejected, stats works with no data.

## Progress
- [ ] Block 1
- [ ] Block 2
- [ ] Block 3
- [ ] Block 4
- [ ] Block 5
- [ ] Block 6
- [ ] Block 7
- [ ] Block 8
