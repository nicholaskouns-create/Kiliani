# Bibliotheca Vivens

Live interoperable bridge from Google Drive to independent research consumers.

Google Drive retains originals and permissions. This package provides portable Python adapters that discover resources incrementally and expose them to GitHub viewers, Linear tasks, Notion notebooks, IIIF resolution, and W3C Web Annotations.

## Installation

```bash
cd bibliotheca-vivens
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp config.example.json config.json
# Edit config.json with your credentials and IDs
```

## Configuration

- Drive: OAuth credentials.json (from Google Cloud Console) and token.json (generated on first run).
- GitHub: personal access token with contents and actions scopes.
- Linear: API key and team ID.
- Notion: integration token and database ID.

Private documents remain private. No public sharing required.

## Usage

Full discovery (initial corpus):

```bash
python -m sync --full
```

Incremental (subsequent runs, suitable for GitHub Actions or local cron):

```bash
python -m sync
```

Each adapter can be imported and used independently.

## What becomes possible

- Persistent identifiers survive file moves in Drive (Drive file IDs are stable).
- New uploads become discoverable without migration.
- High-resolution manuscripts retrieve into existing instruments via IIIF or direct links.
- Linear issues generated from new documentary material.
- Notion pages linked to original witnesses.
- Portable, locally executable copies of every integration script.
- Reuse across Mathematical City repositories.

## Execution pathways

All free within existing quotas and accounts:

- Google Drive REST + Changes API
- Google Apps Script (optional native complement)
- GitHub Actions (schedule the sync)
- Linear GraphQL
- Notion API
- Local Python
- Google Drive Desktop (filesystem alternative)

## Tests

```bash
pytest tests/
```

## License

Additive to the parent Kiliani repository. See parent LICENSE.
