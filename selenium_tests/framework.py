"""Tiny test framework built only on Selenium WebDriver (no JUnit/unittest/pytest).

Provides: driver factory, explicit-wait helpers, a test registry, soft
verification (expected vs actual), PASS / FAIL / BLOCKED reporting,
screenshot-on-failure named after the test-case ID, and exception handling.
"""
import csv
import json
import time
import traceback
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import (NoSuchElementException, TimeoutException,
                                        WebDriverException)
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

ROOT = Path(__file__).parent
SHOT_DIR = ROOT / "screenshots"
RESULT_DIR = ROOT / "results"
DEFAULT_TIMEOUT = 10


# ----------------------------------------------------------------- driver
def make_driver(browser="chrome", headless=True, size=(1280, 800)):
    if browser == "chrome":
        o = ChromeOptions()
        if headless:
            o.add_argument("--headless=new")
        o.add_argument("--no-sandbox")
        o.add_argument("--disable-dev-shm-usage")
        # silence Chrome's password-manager / breach popups on SauceDemo login
        o.add_experimental_option("prefs", {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False})
        o.add_argument("--disable-features=PasswordLeakDetection")
        d = webdriver.Chrome(options=o)
    elif browser == "firefox":
        o = FirefoxOptions()
        if headless:
            o.add_argument("-headless")
        # Firefox on this machine is a snap: point Selenium at the real binary
        snap_bin = "/snap/firefox/current/usr/lib/firefox/firefox"
        if Path(snap_bin).exists():
            o.binary_location = snap_bin
        gecko = Path("/snap/bin/geckodriver")
        svc = FirefoxService(executable_path=str(gecko)) if gecko.exists() else FirefoxService()
        d = webdriver.Firefox(options=o, service=svc)
    else:
        raise ValueError(f"unsupported browser: {browser}")
    d.set_window_size(*size)
    return d


# ---------------------------------------------------------- wait helpers
def wait_for(driver, condition, timeout=DEFAULT_TIMEOUT):
    return WebDriverWait(driver, timeout).until(condition)


def visible(driver, locator, timeout=DEFAULT_TIMEOUT):
    return wait_for(driver, EC.visibility_of_element_located(locator), timeout)


def clickable(driver, locator, timeout=DEFAULT_TIMEOUT):
    return wait_for(driver, EC.element_to_be_clickable(locator), timeout)


def present_all(driver, locator, timeout=DEFAULT_TIMEOUT):
    return wait_for(driver, EC.presence_of_all_elements_located(locator), timeout)


def is_displayed(driver, locator):
    els = driver.find_elements(*locator)
    return bool(els) and els[0].is_displayed()


def click(driver, locator, timeout=DEFAULT_TIMEOUT):
    clickable(driver, locator, timeout).click()


def type_into(driver, locator, text, timeout=DEFAULT_TIMEOUT):
    el = visible(driver, locator, timeout)
    el.clear()
    el.send_keys(text)
    return el


# ------------------------------------------------------------ test model
class BlockedError(Exception):
    """Raised when a prerequisite fails, so the test cannot be executed."""


@dataclass
class Check:
    description: str
    expected: str
    actual: str
    ok: bool


@dataclass
class Result:
    test_id: str
    title: str
    category: str
    browser: str
    status: str = "PASS"          # PASS | FAIL | BLOCKED
    checks: list = field(default_factory=list)
    message: str = ""
    screenshot: str = ""
    duration: float = 0.0

    @property
    def expected(self):
        return " | ".join(c.expected for c in self.checks)

    @property
    def actual(self):
        return " | ".join(c.actual for c in self.checks)


class Context:
    """Handed to every test function."""

    def __init__(self, driver, result, user="standard_user", run_label="run"):
        self.run_label = run_label
        self.driver = driver
        self.result = result
        self.user = user
        self.params = {}

    def snap(self, label):
        """Extra evidence screenshot named <test-id>_<label>.png"""
        return screenshot(self.driver, self.run_label, f"{self.result.test_id}", label)

    def verify(self, description, expected, actual):
        ok = expected == actual
        self.result.checks.append(Check(description, repr(expected), repr(actual), ok))
        if not ok:
            self.result.status = "FAIL"
            self.result.message += f"[{description}] expected {expected!r} but got {actual!r}. "
        return ok

    def verify_true(self, description, condition, detail=""):
        ok = bool(condition)
        self.result.checks.append(Check(description, "True", str(ok), ok))
        if not ok:
            self.result.status = "FAIL"
            self.result.message += f"[{description}] condition not met. {detail} "
        return ok

    def verify_in(self, description, needle, haystack):
        ok = needle in haystack
        self.result.checks.append(Check(description, f"contains {needle!r}", repr(haystack), ok))
        if not ok:
            self.result.status = "FAIL"
            self.result.message += f"[{description}] {needle!r} not found in {haystack!r}. "
        return ok

    def require(self, description, condition):
        """Prerequisite: if it fails the test is BLOCKED, not FAIL."""
        if not condition:
            raise BlockedError(description)


@dataclass
class TestCase:
    test_id: str
    title: str
    category: str
    func: object
    own_driver: bool = False       # test creates / resizes its own driver
    size: tuple = (1280, 800)


REGISTRY = []


def testcase(test_id, title, category, **kw):
    def deco(fn):
        REGISTRY.append(TestCase(test_id, title, category, fn, **kw))
        return fn
    return deco


# ---------------------------------------------------------------- runner
def screenshot(driver, run_label, test_id, status):
    folder = SHOT_DIR / run_label
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{test_id}_{status}.png"
    try:
        driver.save_screenshot(str(path))
        return str(path.relative_to(ROOT))
    except WebDriverException:
        return ""


def run_case(tc, browser, run_label, headless=True, user="standard_user"):
    res = Result(tc.test_id, tc.title, tc.category, browser)
    start = time.time()
    driver = None
    try:
        driver = make_driver(browser, headless, tc.size)
        ctx = Context(driver, res, user, run_label)
        tc.func(ctx)
    except BlockedError as e:
        res.status = "BLOCKED"
        res.message += f"Prerequisite failed: {e}. "
    except TimeoutException as e:
        res.status = "FAIL"
        res.message += f"Timed out waiting for element/condition. {(e.msg or '').strip()[:150]} "
    except NoSuchElementException as e:
        res.status = "FAIL"
        res.message += f"Element not found. {(e.msg or '').splitlines()[0][:150]} "
    except Exception as e:                       # any other automation error
        res.status = "FAIL"
        res.message += f"Unexpected {type(e).__name__}: {str(e).splitlines()[0][:200] if str(e) else ''} "
        res.message += "| " + traceback.format_exc().splitlines()[-3].strip() + " "
    finally:
        if driver is not None:
            # screenshot named by test-case ID; kept for every status as evidence,
            # and always taken on FAIL / BLOCKED (failure handling).
            res.screenshot = screenshot(driver, run_label, tc.test_id, res.status)
            try:
                driver.quit()
            except WebDriverException:
                pass
        res.duration = round(time.time() - start, 2)
    return res


def print_result(r):
    flag = {"PASS": "PASS   ", "FAIL": "FAIL   ", "BLOCKED": "BLOCKED"}[r.status]
    print(f"[{flag}] {r.test_id:<10} {r.title}  ({r.duration}s, {r.browser})")
    if r.status != "PASS":
        print(f"          -> {r.message.strip()}")
        if r.screenshot:
            print(f"          -> screenshot: {r.screenshot}")


def save_results(results, run_label):
    RESULT_DIR.mkdir(exist_ok=True)
    data = [dict(asdict(r), expected=r.expected, actual=r.actual) for r in results]
    (RESULT_DIR / f"{run_label}.json").write_text(json.dumps(data, indent=2))
    with open(RESULT_DIR / f"{run_label}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["test_id", "category", "title", "browser", "expected", "actual",
                    "status", "message", "screenshot", "seconds"])
        for r in results:
            w.writerow([r.test_id, r.category, r.title, r.browser, r.expected, r.actual,
                        r.status, r.message.strip(), r.screenshot, r.duration])


def summary(results, label=""):
    n = len(results)
    p = sum(r.status == "PASS" for r in results)
    f = sum(r.status == "FAIL" for r in results)
    b = sum(r.status == "BLOCKED" for r in results)
    print(f"\n==== {label} SUMMARY: total={n} PASS={p} FAIL={f} BLOCKED={b} "
          f"({datetime.now():%Y-%m-%d %H:%M:%S}) ====")
    return p, f, b


def run_all(cases, browser, run_label, headless=True, user="standard_user"):
    results = []
    for tc in cases:
        r = run_case(tc, browser, run_label, headless, user)
        print_result(r)
        results.append(r)
    save_results(results, run_label)
    summary(results, run_label)
    return results
