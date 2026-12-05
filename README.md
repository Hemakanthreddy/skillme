# UptimeWatch: Website Uptime Monitor

![Test](https://github.com/Hemakanthreddy/YOUR-REPO/actions/workflows/test.yml/badge.svg)

## Run locally
    pip install -r requirements.txt -r requirements-dev.txt
    python check.py
    pytest -v

## Run with Docker
    docker build -t uptimewatch .
    docker run -v ./results:/app/results uptimewatch

## Automation
- `test.yml` runs lint and tests on every push and pull request.
- `monitor.yml` checks the sites every 30 minutes (or manually) and commits `results/history.json`.
- Results are saved even when a site is down.
