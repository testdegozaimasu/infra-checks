# site-healthcheck

Automated health monitoring and audit suite for [rajanpaudel.dev](https://rajanpaudel.dev). Runs scheduled integration tests to verify uptime, DNS resolution, SSL validity, search engine indexing, cache behavior, and regional availability across EN/JP locales.

## Quick Start

```bash
pip install -r requirements.txt
make test
```

## Test Suites

| Suite | What it checks | Run locally |
|-------|---------------|-------------|
| **Uptime** | HTTP status, SSL, DNS, response times, cache headers | `make test-uptime` |
| **Ranking** | Search engine visibility, keyword coverage, competitor gaps | `make test-ranking` |
| **Outreach** | Backlink profile, entity mentions, social signals | `make test-outreach` |
| **Publish** | Directory listings, content syndication, crawler access | `make test-publish` |
| **i18n** | Japanese locale, regional platform presence | `make test-i18n` |

## CI Workflows

Scheduled tests run automatically via GitHub Actions:

- **CI** — lint and test collection on every push
- **Uptime** — availability probes (Mon/Wed/Fri + Tue/Thu)
- **Weekly Report** — ranking and outreach analysis (Mon + Thu)
- **Publish** — directory and content sync (Sun + Wed)
- **i18n** — Japanese locale validation (Sat)

## Usage

```bash
# Run all suites
pytest tests/ -v

# Run a single suite
pytest tests/test_uptime.py -v

# Generate JUnit XML report
pytest tests/ --junitxml=results/report.xml

# Dashboard
python3 site_audit.py --status

# Single task
python3 site_audit.py --task health

# Dry run (no network requests)
python3 site_audit.py --once --dry-run
```

## Project Structure

```
├── site_audit.py        # core monitoring engine
├── tests/
│   ├── conftest.py      # shared fixtures and state management
│   ├── test_uptime.py
│   ├── test_ranking.py
│   ├── test_outreach.py
│   ├── test_publish.py
│   └── test_i18n.py
├── pyproject.toml
├── Makefile
└── requirements.txt
```

## License

See [LICENSE](LICENSE).
