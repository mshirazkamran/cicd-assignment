#!/bin/sh
# Re-runs every suite and saves logs (used to regenerate the report evidence).
cd "$(dirname "$0")"
rm -rf screenshots/* results/*
uv run run_tests.py 2>&1 | tee results/main_chrome.log
uv run run_tests.py --failure-demo > results/failure_demo.log 2>&1
uv run run_tests.py --regression > results/regression.log 2>&1
uv run run_tests.py --cross-browser 2>&1 | grep -vE "^\s+(File|~|\^|self|os\.|raise)|Traceback|PermissionError|Error terminating" > results/cross_browser.log
uv run build_report.py
