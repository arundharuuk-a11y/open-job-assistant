# Open Job Assistant

A free, open-source, local-first assistant for organizing job applications and comparing a CV with a vacancy. This early MVP is designed around jobseekers' privacy and human decision-making.

## What works in the first version

- Paste a CV or import a UTF-8 plain-text (.txt) CV.
- Paste a vacancy and compare recognized skill terms using a transparent rule-based matcher.
- Highlight possible gaps and sponsorship wording, without claiming to establish visa eligibility.
- Save job title, employer, match summary and application status in browser storage.
- Export or clear the tracker, and load a fictional demo.

This version does **not** use a language model, generate tailored CVs, scrape job sites, check sponsor registers, or submit applications. Its limited keyword dictionary is not an ATS evaluation or a prediction of hiring success; context and negation may be missed. Sponsorship is a wording clue only, not confirmation of a licence, an employer's intentions, or visa eligibility. Verify details directly with an employer and official sources.

## Run locally

Requires Python 3.10 or newer; no third-party packages or API keys are needed.

1. Download or clone the repository and open a terminal in its folder.
2. Run:

   ```sh
   python app.py
   ```

   On Windows, use `py app.py` if the `python` command is unavailable.

3. Open <http://127.0.0.1:8765> in your browser.
4. Click **Load fictional example**, then **Compare CV**. Save a job and change its status to try the tracker.
5. Stop the server with Ctrl+C when finished.

To choose a different port, run `python app.py --port 8766`.

## Privacy and safety

The server binds to your computer's loopback interface. CV and job description text are sent only to the local process for matching; the app does not log or persist that text. The browser stores only tracker metadata. Browser extensions, operating-system features, and browser backups may have their own data behavior; use a trusted device and clear the tracker if shared. Do not publish CVs, personal records, credentials, or API keys in a public repository. Do not expose this development server publicly.

The app never contacts employers or submits applications. All application decisions remain with you.

## Tests

```sh
python -m unittest discover -s tests -v
```

Tests exercise the skill matcher, sponsorship wording, error handling, localhost HTTP API, and cross-origin restrictions.

## Roadmap

Planned, not implemented:

- More diverse skill dictionaries and better context-aware matching.
- Optional local-model integration for truthful CV tailoring (no fabricated qualifications).
- PDF/DOCX CV import and accessible export formats.
- User-configurable job sources and sponsor-register lookup with clear source dates.
- Manual review of every application before any submission.

## Contribute

Try the sample flow and open an issue with reproducible, anonymized steps. Contributions should include tests for changed behavior and clearly distinguish verified facts from suggestions. Never include real CVs or jobseekers' personal data in issues, tests, or pull requests.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the review process.

## Licence

MIT; see [LICENSE](LICENSE).
