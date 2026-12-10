"""Builds the Word report from real run results/screenshots, re-using the
existing report (cover page, styles, page border, footer) as the template.
Standard library only.   uv run build_report.py
"""
import json, re, shutil, struct, zipfile
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
PROJ = HERE.parent
TEMPLATE = PROJ / "FA23-BSE-077(Lab Assignment-03).docx"
OUT = HERE / "FA23-BSE-077(AST Assignment-03).docx"
R = HERE / "results"
S = HERE / "screenshots"
FONT = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>'
MONO = '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/>'


def load(name):
    return json.loads((R / f"{name}.json").read_text())


MAIN = {r["test_id"]: r for r in load("main_chrome")}
FH = {r["test_id"]: r for r in load("failure_demo")}
CROSS = {"chrome": {r["test_id"]: r for r in load("cross_chrome")},
         "firefox": {r["test_id"]: r for r in load("cross_firefox")}}
REG = [load("regression_baseline"), load("regression_baseline_rerun"), load("regression_modified")]

# ------------------------------------------------------------ xml helpers
media, rels, fig_no = [], [], [0]


def esc(t):
    return escape(str(t), quote=False)


def para(text, bold=False, italic=False, size=None, align=None, keep=False, after=80, before=0):
    rpr = FONT + ("<w:b/>" if bold else "") + ("<w:i/>" if italic else "") + (f'<w:sz w:val="{size}"/>' if size else "")
    ppr = ("<w:keepNext/>" if keep else "") + f'<w:spacing w:before="{before}" w:after="{after}"/>' + (f'<w:jc w:val="{align}"/>' if align else "")
    return f'<w:p><w:pPr>{ppr}</w:pPr><w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>'


def h1(t):
    return ('<w:p><w:pPr><w:pStyle w:val="Heading1"/><w:keepNext/><w:spacing w:before="240" w:after="120"/></w:pPr>'
            f'<w:r><w:rPr>{FONT}<w:b/><w:color w:val="000000"/><w:sz w:val="32"/></w:rPr><w:t>{esc(t)}</w:t></w:r></w:p>')


def h2(t):
    return ('<w:p><w:pPr><w:pStyle w:val="Heading2"/><w:keepNext/><w:spacing w:before="240" w:after="80"/></w:pPr>'
            f'<w:r><w:rPr>{FONT}<w:b/><w:color w:val="000000"/><w:sz w:val="26"/></w:rPr><w:t>{esc(t)}</w:t></w:r></w:p>')


def body(t, keep=False):
    return para(t, keep=keep)


def bullets(items):
    return "".join(para("•  " + i, after=40) for i in items)


def code(text, size=15):
    """Shaded monospace block, one paragraph per line."""
    out = []
    for ln in text.rstrip("\n").split("\n"):
        ln = ln.replace("\t", "    ")
        out.append('<w:p><w:pPr><w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/><w:spacing w:before="0" w:after="0" w:line="220" w:lineRule="auto"/><w:ind w:left="60" w:right="60"/></w:pPr>'
                   f'<w:r><w:rPr>{MONO}<w:sz w:val="{size}"/></w:rPr><w:t xml:space="preserve">{esc(ln) if ln else " "}</w:t></w:r></w:p>')
    return "".join(out) + para("", after=60)


def png_size(p):
    with open(p, "rb") as f:
        f.seek(16)
        return struct.unpack(">II", f.read(8))


def figure(path, caption, max_w=5669280, max_h=4000000):
    path = Path(path)
    w, h = png_size(path)
    cx = max_w
    cy = int(cx * h / w)
    if cy > max_h:
        cy = max_h
        cx = int(cy * w / h)
    fig_no[0] += 1
    n = fig_no[0]
    name = f"fig{n}.png"
    media.append((name, path))
    rid = f"rIdFig{n}"
    rels.append((rid, name))
    pic = (f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="60" w:after="0"/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
           f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{3000+n}" name="Picture {3000+n}"/>'
           '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
           '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
           f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{3000+n}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
           f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
           f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
           '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
    cap = (f'<w:p><w:pPr><w:spacing w:before="60" w:after="240"/><w:jc w:val="center"/></w:pPr><w:r><w:rPr>{FONT}<w:i/><w:sz w:val="20"/></w:rPr>'
           f'<w:t xml:space="preserve">Figure {n}: {esc(caption)}</w:t></w:r></w:p>')
    return pic + cap


def table(header, rows, widths, size=16, status_col=None):
    def cell(text, w, bold=False, fill=None):
        color = ""
        if status_col is not None and text in ("PASS", "FAIL", "BLOCKED") and not bold:
            fill = {"PASS": "C6EFCE", "FAIL": "FFC7CE", "BLOCKED": "FFEB9C"}[text]
        shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>' if fill else ""
        b = "<w:b/>" if bold else ""
        return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shd}</w:tcPr><w:p><w:pPr><w:spacing w:before="20" w:after="20"/></w:pPr>'
                f'<w:r><w:rPr>{FONT}{b}<w:sz w:val="{size}"/></w:rPr><w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p></w:tc>')
    bd = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="000000"/>' for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    x = (f'<w:tbl><w:tblPr><w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>{bd}</w:tblBorders><w:tblLayout w:type="fixed"/>'
         '<w:tblCellMar><w:left w:w="60" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'
         + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + "</w:tblGrid>")
    x += '<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>' + "".join(cell(h, w, True, "D9E2F3") for h, w in zip(header, widths)) + "</w:tr>"
    for r in rows:
        x += '<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(cell(c, w) for c, w in zip(r, widths)) + "</w:tr>"
    return x + "</w:tbl>" + para("", after=80)


def short(s, n=110):
    s = s.replace("\n", " ")
    return s if len(s) <= n else s[: n - 1] + "…"


def exp_act(r):
    """Compact expected / actual text from the recorded checks."""
    chk = r["checks"]
    e = "; ".join(f"{c['description']}={c['expected']}" for c in chk[:2])
    a = "; ".join(c["actual"] for c in chk[:2])
    if len(chk) > 2:
        e += f" (+{len(chk)-2} more checks)"
        a += f" (+{len(chk)-2} more)"
    if r["status"] == "BLOCKED":
        a = "Blocked: " + r["message"].strip()
    elif not chk:
        a = r["message"].strip()
    return short(e, 120), short(a if r["status"] != "FAIL" or not r["message"] else r["message"].strip(), 120)


def results_table(rows_src, with_browser=False):
    rows = []
    for r in rows_src:
        e, a = exp_act(r)
        rows.append([r["test_id"], short(r["title"], 70), e, a, r["status"]])
    return table(["ID", "Test case", "Expected result", "Actual result", "Status"], rows,
                 [900, 2000, 2700, 2500, 926], size=14, status_col=4)


def by_cat(cat):
    return [r for r in MAIN.values() if r["category"] == cat]


def src_of(test_id):
    for f in sorted((HERE / "suites").glob("*.py")):
        t = f.read_text()
        m = re.search(r'@testcase\("%s".*?(?=\n\n\n|\Z)' % re.escape(test_id), t, flags=re.S)
        if m:
            return m.group(0)
    raise KeyError(test_id)


def func_src(file, name):
    t = (HERE / file).read_text()
    m = re.search(r"^def %s\(.*?(?=\n\n\n|\Z)" % name, t, flags=re.S | re.M)
    return m.group(0)


def shot(label, name):
    return S / label / name


def counts(rows):
    p = sum(r["status"] == "PASS" for r in rows)
    f = sum(r["status"] == "FAIL" for r in rows)
    b = sum(r["status"] == "BLOCKED" for r in rows)
    return len(rows), p, f, b


# ------------------------------------------------------------- content
B = []
add = B.append

add(h1("Introduction and Approach"))
add(h2("Application under test and justification"))
add(body("The assignment asks for a website that supports as many of the 14 testing activities as possible. SauceDemo (https://www.saucedemo.com) was selected because it is a public demo e-commerce site intended for test automation: it has login with several user types, a product list with sorting, product detail pages, a shopping cart, a multi-step checkout form with validation, a side menu, and a session cookie that protects its pages. Checkout is only taken as far as the order-overview page and then cancelled, so no purchase is ever completed."))
add(body("Three activities need something SauceDemo does not provide, so equivalent resources are used with justification: (a) Task 10 API testing uses the public JSONPlaceholder API (https://jsonplaceholder.typicode.com) because SauceDemo has no API; (b) Task 1 needs a disabled-then-enabled input, so the-internet.herokuapp.com “Dynamic Controls” is used; (c) Task 4 boundary testing on SauceDemo uses the limits of its own domain (cart quantity 0–6, price range, name-field length) and a numeric input on the-internet.herokuapp.com/inputs for numeric limits, because SauceDemo has no documented min/max text fields. SauceDemo is a third-party live site and cannot be modified, so the regression modification in Task 9 is simulated with its built-in defective user (details in that section)."))
add(h2("Tools, framework and AI use"))
add(bullets([
    "Language: Python 3.13, Selenium WebDriver 4.54 (managed with uv). Browsers: Google Chrome (headless) and Mozilla Firefox 162 with geckodriver.",
    "No JUnit, unittest or pytest is used, as required. A small framework (framework.py) provides the driver factory, explicit-wait helpers, a test registry, expected-vs-actual verification, PASS / FAIL / BLOCKED reporting, screenshots named by test-case ID, and exception handling.",
    "Locators used: ID, Name-style attributes, CSS selectors (data-test attributes, classes) and tag names; explicit waits (WebDriverWait with expected_conditions) are used instead of fixed sleeps.",
    "Reusable page actions (login, add_n, open_cart, fill_checkout, logout, …) are in helpers.py so no test duplicates them.",
    "AI use: the scripts, test design and this report were produced with AI assistance (Claude Code), as permitted by the assignment. All tests were executed for real and every result and screenshot in this report comes from those executions.",
]))
add(h2("Project structure and how to run"))
add(code("""selenium_tests/
  framework.py          driver factory, waits, verify(), PASS/FAIL/BLOCKED, screenshots
  helpers.py            reusable SauceDemo actions (login, cart, checkout, ...)
  run_tests.py          command-line runner
  suites/               ui, functional, posneg, boundary, navigation, integration,
                        e2e, ddt, regression, api, responsive, session, failure_demo
  data/                 login_data.csv, checkout_data.csv   (data-driven inputs)
  results/              JSON + CSV + console logs of every run
  screenshots/          <run>/<TestCaseID>_<STATUS>.png"""))
add(code("""uv run run_tests.py                      # all 83 tests, Chrome
uv run run_tests.py --failure-demo       # Task 14 demo (intentional FAIL / BLOCKED)
uv run run_tests.py --regression         # Task 9: baseline, re-run, modified build
uv run run_tests.py --cross-browser      # Task 12: Chrome vs Firefox"""))
tot = counts(list(MAIN.values()))
add(body(f"Overall result of the main run on Chrome: {tot[0]} test cases executed, {tot[1]} PASS, {tot[2]} FAIL, {tot[3]} BLOCKED. Intentional failure demonstrations (Task 14) and the regression run on the defective build (Task 9) are reported separately in their own sections."))
add(code(Path(R / "main_chrome.log").read_text().strip().splitlines()[-1].replace("====", "").strip(), 16))

# ---- 1 UI
add(h1("Task 1: User Interface Testing"))
add(body("These tests verify that the homepage loads, the title and URL are correct, important UI elements (logo, fields, buttons, menu, cart, sort dropdown, images, footer links) are visible, and that inputs/buttons are enabled or disabled as expected. SauceDemo has no disabled controls, so TC-UI-05 uses the Dynamic Controls page, where an input starts disabled and becomes enabled after an explicit wait."))
add(h2("1.1 Test cases and results"))
add(results_table(by_cat("UI Testing")))
add(h2("1.2 Code (TC-UI-03)"))
add(code(src_of("TC-UI-03")))
add(figure(shot("main_chrome", "TC-UI-06_PASS.png"), "TC-UI-06: inventory page with all UI elements visible"))

# ---- 2 Functional
add(h1("Task 2: Functional Testing"))
add(body("Seven major functionalities are automated: login, sorting (all four options), add to cart, remove from cart, checkout form submission, logout and reset app state. Each test checks the expected result (URL, text, order, badge count)."))
add(h2("2.1 Test cases and results"))
add(results_table(by_cat("Functional Testing")))
add(h2("2.2 Code (TC-FUN-02)"))
add(code(src_of("TC-FUN-02")))

# ---- 3 PN
add(h1("Task 3: Positive and Negative Testing"))
add(body("Valid credentials are compared with invalid ones (wrong password, unknown user), empty mandatory fields, a locked-out account, unexpected inputs (SQL-injection text, a script tag, a 500-character username) and an empty checkout form. For every negative case the expected validation message is verified and the test also asserts that the user was not logged in."))
add(h2("3.1 Test cases and results"))
add(results_table(by_cat("Positive/Negative")))
add(h2("3.2 Code (reusable negative-login check and TC-PN-02)"))
add(code(func_src("suites/posneg.py", "_failed_login") + "\n\n" + src_of("TC-PN-02")))
add(figure(shot("main_chrome", "TC-PN-02_PASS.png"), "TC-PN-02: error message for a valid user with a wrong password"))

# ---- 4 BVA
add(h1("Task 4: Boundary Value Testing"))
add(body("SauceDemo has six products, so the cart quantity domain is 0–6: the boundaries 0 (minimum), 1 (min+1), 5 (max−1), 6 (maximum) and removal back to 0 are tested, and the app must not allow more than 6. The price range minimum ($7.99) and maximum ($49.99) are verified through sorting. For the checkout first-name field, 0 characters is invalid while 1 and 200 characters are accepted. TC-BVA-08 checks a numeric input for the boundary values 0, −1, 2147483647 and 2147483648 (accepted) and letters (rejected)."))
add(h2("4.1 Test cases and results"))
add(results_table(by_cat("Boundary Value")))
add(h2("4.2 Code (TC-BVA-04)"))
add(code(src_of("TC-BVA-04")))

# ---- 5 NAV
add(h1("Task 5: Navigation Testing"))
add(body("Navigation between the login page, inventory, product detail, cart, checkout and external About link is automated. The tests verify the URL, page title or heading after each navigation, and the browser Back, Forward and Refresh operations."))
add(h2("5.1 Test cases and results"))
add(results_table(by_cat("Navigation")))
add(h2("5.2 Code (TC-NAV-05)"))
add(code(src_of("TC-NAV-05")))

# ---- 6 INT
add(h1("Task 6: Integration Testing"))
add(body("Five module pairs are verified: Login and Inventory (session cookie carries the user), Product Selection and Cart (name and price transfer), Product List and Product Details (data matches), Product Details and Cart, and Cart and Checkout Overview (same items; subtotal equals the sum of unit prices; total equals subtotal plus tax)."))
add(h2("6.1 Test cases and results"))
add(results_table(by_cat("Integration")))
add(h2("6.2 Code (TC-INT-02)"))
add(code(src_of("TC-INT-02")))

# ---- 7 E2E
add(h1("Task 7: End-to-End Testing"))
add(body("One complete shopping workflow is automated: login, sort by price, select the two cheapest products, verify the cart, enter checkout information, verify the overview (subtotal and payment information), cancel instead of finishing (no order is placed), and logout. Intermediate results are verified at each stage and the final state is validated."))
add(h2("7.1 Test case and result"))
add(results_table(by_cat("End-to-End")))
add(h2("7.2 Code (TC-E2E-01)"))
add(code(src_of("TC-E2E-01")))
add(figure(shot("main_chrome", "TC-E2E-01_overview.png"), "TC-E2E-01: checkout overview reached in the middle of the workflow"))

# ---- 8 DDT
add(h1("Task 8: Data-Driven Testing"))
add(body("Two functionalities, login and checkout form submission, are driven from CSV files (data/login_data.csv with 10 rows and data/checkout_data.csv with 7 rows). The CSV is read programmatically with the csv module; the same script runs once per row and every row is recorded independently as PASS or FAIL against its expected result."))
add(h2("8.1 Test data (login_data.csv)"))
import csv
rows = [[r["case_id"], r["username"] or "(empty)", r["password"] or "(empty)", short(r["expected"], 60)]
        for r in csv.DictReader(open(HERE / "data/login_data.csv"))]
add(table(["Case", "Username", "Password", "Expected"], rows, [700, 2300, 1700, 4326], size=14))
add(h2("8.2 Test data (checkout_data.csv)"))
rows = [[r["case_id"], r["first_name"] or "(empty)", r["last_name"] or "(empty)", r["postal_code"] or "(empty)", short(r["expected"], 40)]
        for r in csv.DictReader(open(HERE / "data/checkout_data.csv"))]
add(table(["Case", "First name", "Last name", "Postal code", "Expected"], rows, [700, 1800, 1800, 1800, 2926], size=14))
add(h2("8.3 Code"))
add(code(func_src("suites/ddt.py", "make_login_test") + "\n\n" + func_src("suites/ddt.py", "read_csv")))
add(h2("8.4 Results (one PASS/FAIL per data set)"))
add(results_table(by_cat("Data-Driven")))

# ---- 9 Regression
add(h1("Task 9: Regression Testing"))
add(body("A regression suite of six critical, previously automated tests is organised under category “Regression” (TC-REG-01 to TC-REG-06) so it can be executed collectively (uv run run_tests.py --regression): login, catalogue with six distinct images, sort by price, add three products to cart, remove a product, and checkout form to overview."))
add(body("Limitation: SauceDemo is a live third-party application and cannot be modified. To still demonstrate regression detection, the suite is (1) executed on the normal build (standard_user) to record initial results, (2) re-executed unchanged to show repeatable results, and (3) executed against SauceDemo’s own defective variant (problem_user), which serves the same UI with known defects and therefore acts as a faulty new build. The previous and current results are then compared."))
rows = []
for a, b, m in zip(*REG):
    verdict = "No change" if a["status"] == m["status"] else "REGRESSION"
    rows.append([a["test_id"], short(a["title"], 55), a["status"], b["status"], m["status"], verdict])
add(table(["ID", "Test case", "Initial", "Re-run", "Modified build", "Comparison"], rows, [900, 3000, 950, 950, 1250, 1976], size=14, status_col=None))
add(code(Path(R / "regression.log").read_text().split("=== REGRESSION")[1].join(["=== REGRESSION", ""]).strip(), 14))
add(body("Five of six tests that passed before now fail on the modified build. The reported causes were: all six products show the same image (1 distinct image instead of 6), price sorting leaves the list unsorted, only 2 of 3 add-to-cart clicks register, the Remove button does not update the cart, and the checkout form cannot proceed to the overview. Only login is unaffected. This shows the suite detects previously working functionality that has been broken."))
add(figure(shot("regression_modified", "TC-REG-03_FAIL.png"), "TC-REG-03 on the modified build: unsorted prices (FAIL, screenshot saved automatically)", max_h=2700000))

# ---- 10 API
add(h1("Task 10: API Testing"))
add(body("The public JSONPlaceholder API is accessed through Selenium WebDriver (driver.get). The JSON that Chrome displays in a <pre> element is read, parsed with json.loads, and checked for required fields and expected values. An invalid resource ID (/users/9999) is also requested and the empty-object body and HTTP 404 status are verified."))
add(h2("10.1 Test cases and results"))
add(results_table(by_cat("API Testing")))
add(h2("10.2 Code"))
add(code(func_src("suites/api.py", "get_json") + "\n\n" + src_of("TC-API-05")))
add(figure(shot("main_chrome", "TC-API-01_PASS.png"), "TC-API-01: JSON response of GET /users/1 shown in the browser", max_h=3000000))
add(h2("10.3 Limitations of API testing with Selenium compared with dedicated tools"))
add(bullets([
    "Only GET requests can be made, because the browser address bar issues GET; POST, PUT, PATCH and DELETE with request bodies are not possible without extra scripting.",
    "Custom request headers, authentication tokens and query/body construction cannot be controlled, whereas Postman, REST Assured or requests let you set all of them.",
    "The HTTP status code and response headers are not exposed by WebDriver; here the status had to be inferred from the browser’s Navigation Timing entry, and the response has to be scraped from the rendered page (the browser’s JSON viewer differs between Chrome and Firefox).",
    "It is slow and heavy (a full browser is started) compared with a lightweight HTTP client, and it offers no schema validation, response-time assertions, mocking or collection runners.",
]))

# ---- 11 RWD
add(h1("Task 11: Responsive Design Testing"))
add(body("The browser window is resized with driver.set_window_size() to Desktop 1920×1080, Tablet 768×1024 and Mobile 390×844. At every size the test verifies that the applied viewport width is correct, the login elements, six products, menu button, cart and sort dropdown are visible, no horizontal scrolling appears, Add to Cart still works, and the side menu opens."))
add(h2("11.1 Test cases and results"))
add(results_table(by_cat("Responsive")))
add(figure(shot("main_chrome", "TC-RWD-01_inventory.png"), "Desktop 1920×1080", max_h=2800000))
add(figure(shot("main_chrome", "TC-RWD-02_inventory.png"), "Tablet 768×1024", max_h=3600000))
add(figure(shot("main_chrome", "TC-RWD-03_inventory.png"), "Mobile 390×844", max_h=4300000))

# ---- 12 Cross-browser
add(h1("Task 12: Cross-Browser Testing"))
add(body("Seven previously automated tests (UI, functional, negative, navigation and integration) were executed in Google Chrome and Mozilla Firefox 162 and the results compared. Microsoft Edge is not installed on the test machine, so Firefox was used as the second browser."))
rows = []
for tid, c in CROSS["chrome"].items():
    f = CROSS["firefox"][tid]
    rows.append([tid, short(c["title"], 50), c["status"], f"{c['duration']}s", f["status"], f"{f['duration']}s", "Yes" if c["status"] == f["status"] else "NO"])
add(table(["ID", "Test case", "Chrome", "Time", "Firefox", "Time", "Same?"], rows, [900, 3000, 900, 800, 900, 800, 1000], size=14, status_col=None))
add(code(Path(R / "cross_browser.log").read_text().split("=== CROSS-BROWSER")[1].join(["=== CROSS-BROWSER", ""]).strip(), 14))
add(body("Findings: all seven tests produce identical results in both browsers, so no functional or compatibility defect was found for the tested paths. Firefox was noticeably slower in this setup (about 5.5–6.2 s per test versus 1.5–2.4 s in Chrome), because the snap-packaged Firefox needs more start-up time. Browser-specific differences found were in the test environment rather than in the website: the snap Firefox needed its real binary path and the snap geckodriver set explicitly in the driver factory, and the way each browser renders raw JSON differs (relevant for Task 10, which is therefore run in Chrome only)."))
add(figure(shot("cross_chrome", "TC-FUN-03_PASS.png"), "TC-FUN-03 in Chrome", max_h=2700000))
add(figure(shot("cross_firefox", "TC-FUN-03_PASS.png"), "TC-FUN-03 in Firefox", max_h=2700000))

# ---- 13 Session
add(h1("Task 13: Session and Cookie Testing"))
add(body("SauceDemo stores the logged-in user in the session-username cookie. The tests log in, check the cookie, refresh and confirm the session remains active, delete all cookies and confirm the user is sent back to the login page with an access-denied message, log out and confirm the cookie is removed, and then try to open protected pages (inventory and cart) by URL and with the browser Back button to confirm unauthorised access is prevented."))
add(h2("13.1 Test cases and results"))
add(results_table(by_cat("Session/Cookie")))
add(h2("13.2 Code (TC-SES-03)"))
add(code(src_of("TC-SES-03")))

# ---- 14 Failure handling
add(h1("Task 14: Automated Screenshot Capture and Failure Handling"))
add(body("The framework wraps every test case in the runner (framework.run_case). On any FAIL or BLOCKED result a screenshot is saved automatically as <TestCaseID>_<STATUS>.png (screenshots are also kept for passing tests as evidence). Each check records the description, expected value, actual value and outcome; exceptions raised during execution (TimeoutException, NoSuchElementException and any other error) are caught, converted into a FAIL with a meaningful message, and never stop the rest of the run. A failed prerequisite raises BlockedError and the test is reported BLOCKED instead of FAIL."))
add(h2("14.1 Failure-handling code"))
add(code(func_src("framework.py", "run_case")))
add(h2("14.2 Demonstration suite (intentional failures)"))
add(body("Four demonstration tests prove the mechanism: TC-FH-01 uses a deliberately wrong expected title; TC-FH-02 waits for a non-existent element and triggers a timeout; TC-FH-03 requires a login that is impossible for a locked-out user, so it is BLOCKED; TC-FH-04 is a healthy control test. The FAIL and BLOCKED results below are intentional."))
add(results_table(list(FH.values())))
add(code(Path(R / "failure_demo.log").read_text().strip(), 14))
add(figure(shot("failure_demo", "TC-FH-01_FAIL.png"), "TC-FH-01_FAIL.png: automatic screenshot of the failed title check", max_h=2700000))
add(figure(shot("failure_demo", "TC-FH-02_FAIL.png"), "TC-FH-02_FAIL.png: screenshot saved after the timeout exception was handled", max_h=2700000))
add(figure(shot("failure_demo", "TC-FH-03_BLOCKED.png"), "TC-FH-03_BLOCKED.png: screenshot saved when the prerequisite login failed", max_h=2700000))

# ---- summary
add(h1("Summary and Conclusion"))
cats = {}
for r in MAIN.values():
    cats.setdefault(r["category"], []).append(r)
rows = [[c, *map(str, counts(v))] for c, v in cats.items()]
rows.append(["Total (main run)", *map(str, counts(list(MAIN.values())))])
add(table(["Category", "Total", "PASS", "FAIL", "BLOCKED"], rows, [3800, 1300, 1300, 1300, 1326], size=16))
add(body("All 83 main-run tests pass on Chrome. The regression suite detected the five defects of the modified build, the cross-browser comparison showed identical behaviour in Chrome and Firefox, and the failure-handling demo confirmed that FAIL and BLOCKED outcomes produce meaningful messages and ID-named screenshots."))
add(h2("Limitations and notes"))
add(bullets([
    "SauceDemo is a third-party demo site: it cannot be modified, so regression uses its built-in defective user; its behaviour could change over time.",
    "SauceDemo has no search box or documented min/max text fields, so the sort dropdown and its own numeric domain (cart size, prices) were used, as allowed by the assignment note.",
    "No order is ever completed: checkout stops at the overview page and is cancelled.",
    "Selenium used for API checks only reads GET responses; see Task 10 for the limitations compared with dedicated API tools.",
]))

# ------------------------------------------------------------ assemble
def build():
    tmp = HERE / ".report_build"
    if tmp.exists():
        shutil.rmtree(tmp)
    with zipfile.ZipFile(TEMPLATE) as z:
        z.extractall(tmp)
    doc = (tmp / "word/document.xml").read_text(encoding="utf8")
    cut = doc.index("Task-01")
    start = doc.rfind("<w:p>", 0, cut)          # heading paragraph
    keep_cover = doc[:start]                    # cover + page-break paragraph
    sect = doc[doc.rindex("<w:sectPr>"):]
    cover = (keep_cover
             .replace("Lab Assignment 3 – CI/CD Pipeline", "Assignment 3 – Selenium WebDriver Automated Testing (CLO3)")
             .replace(">Cloud Computing<", ">Automated Software Testing<"))
    cover = re.sub(r"(<w:t[^>]*>)8(</w:t>)", r"\g<1>9\2", cover, count=1)
    # teacher name into the last (empty) table cell
    last_tc = cover.rindex("</w:rPr></w:r></w:p></w:tc></w:tr></w:tbl>")
    cover = cover[:last_tc] + '</w:rPr><w:t>Najmun Nisa</w:t></w:r></w:p></w:tc></w:tr></w:tbl>' + cover[last_tc + len("</w:rPr></w:r></w:p></w:tc></w:tr></w:tbl>"):]
    (tmp / "word/document.xml").write_text(cover + "".join(B) + sect, encoding="utf8")
    # media + relationships
    for p in (tmp / "word/media").glob("shot*.png"):
        p.unlink()
    for name, src in media:
        shutil.copy(src, tmp / "word/media" / name)
    rl = (tmp / "word/_rels/document.xml.rels").read_text()
    rl = re.sub(r'<Relationship Id="rIdShot\d+"[^>]*/>', "", rl)
    rl = rl.replace("</Relationships>", "".join(
        f'<Relationship Id="{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{n}"/>'
        for i, n in rels) + "</Relationships>")
    (tmp / "word/_rels/document.xml.rels").write_text(rl)
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        ct = tmp / "[Content_Types].xml"
        z.write(ct, "[Content_Types].xml")
        for p in sorted(tmp.rglob("*")):
            if p.is_file() and p != ct:
                z.write(p, p.relative_to(tmp).as_posix())
    shutil.rmtree(tmp)
    print("wrote", OUT, "figures:", fig_no[0])


build()
