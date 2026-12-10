"""CLI runner.

  uv run run_tests.py                       # all normal suites, Chrome
  uv run run_tests.py --browser firefox --ids TC-UI-01 TC-FUN-01
  uv run run_tests.py --category "UI Testing"
  uv run run_tests.py --failure-demo        # Task 14 demo suite
  uv run run_tests.py --regression          # baseline vs modified build
  uv run run_tests.py --cross-browser       # chrome vs firefox comparison
"""
import argparse
import importlib
import sys

import framework as fw

SUITES = ["ui", "functional", "posneg", "boundary", "navigation", "integration",
          "e2e", "ddt", "api", "responsive", "session", "regression", "failure_demo"]
for s in SUITES:
    importlib.import_module(f"suites.{s}")

CROSS_IDS = ["TC-UI-02", "TC-UI-03", "TC-FUN-01", "TC-FUN-03", "TC-PN-02", "TC-NAV-05", "TC-INT-02"]


def select(args):
    cases = fw.REGISTRY
    if args.failure_demo:
        return [t for t in cases if t.category.startswith("Failure Handling")]
    cases = [t for t in cases if not t.category.startswith("Failure Handling")]
    if args.ids:
        cases = [t for t in cases if t.test_id in args.ids]
    if args.category:
        cases = [t for t in cases if t.category == args.category]
    return cases


def regression(headless):
    ids = [t for t in fw.REGISTRY if t.category == "Regression"]
    base1 = fw.run_all(ids, "chrome", "regression_baseline", headless, "standard_user")
    base2 = fw.run_all(ids, "chrome", "regression_baseline_rerun", headless, "standard_user")
    mod = fw.run_all(ids, "chrome", "regression_modified", headless, "problem_user")
    print("\n=== REGRESSION COMPARISON (baseline vs modified build) ===")
    print(f"{'ID':<11}{'Baseline':<10}{'Re-run':<10}{'Modified':<10}Verdict")
    for a, b, m in zip(base1, base2, mod):
        verdict = "OK" if a.status == m.status else "REGRESSION (was PASS, now %s)" % m.status
        print(f"{a.test_id:<11}{a.status:<10}{b.status:<10}{m.status:<10}{verdict}")


def cross_browser(headless):
    cases = [t for t in fw.REGISTRY if t.test_id in CROSS_IDS]
    res = {b: fw.run_all(cases, b, f"cross_{b}", headless) for b in ("chrome", "firefox")}
    print("\n=== CROSS-BROWSER COMPARISON ===")
    print(f"{'ID':<11}{'Chrome':<10}{'Firefox':<10}Same?")
    for a, b in zip(res["chrome"], res["firefox"]):
        print(f"{a.test_id:<11}{a.status:<10}{b.status:<10}{'yes' if a.status == b.status else 'NO'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--browser", default="chrome", choices=["chrome", "firefox"])
    ap.add_argument("--headed", action="store_true")
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--category")
    ap.add_argument("--label", default=None)
    ap.add_argument("--failure-demo", action="store_true")
    ap.add_argument("--regression", action="store_true")
    ap.add_argument("--cross-browser", action="store_true")
    a = ap.parse_args()
    hl = not a.headed
    if a.regression:
        regression(hl)
    elif a.cross_browser:
        cross_browser(hl)
    else:
        label = a.label or ("failure_demo" if a.failure_demo else f"main_{a.browser}")
        res = fw.run_all(select(a), a.browser, label, hl)
        sys.exit(0 if all(r.status == "PASS" for r in res) or a.failure_demo else 1)
