"""8. Data-Driven Testing: same script, many CSV rows, each row = own PASS/FAIL"""
import csv

from selenium.webdriver.common.by import By

from framework import ROOT, testcase, visible, click, wait_for, REGISTRY, TestCase
from selenium.webdriver.support import expected_conditions as EC
from helpers import *

CAT = "Data-Driven"


def read_csv(name):
    with open(ROOT / "data" / name, newline="") as f:      # data read programmatically
        return list(csv.DictReader(f))


def make_login_test(row):
    def run(c):
        d = c.driver
        login(d, row["username"], row["password"])
        if row["expected"] == "success":
            wait_for(d, EC.url_contains("inventory"))
            c.verify("outcome", "success", "success" if "inventory" in d.current_url else "not logged in")
        else:
            c.verify("error message", row["expected"], visible(d, ERROR).text)
    return run


def make_checkout_test(row):
    def run(c):
        d = c.driver
        login_ok(c)
        add_n(d, 1)
        open_cart(d)
        click(d, CHECKOUT)
        fill_checkout(d, row["first_name"], row["last_name"], row["postal_code"])
        click(d, CONTINUE)
        if row["expected"] == "success":
            wait_for(d, EC.url_contains("checkout-step-two"))
            c.verify("outcome", "success", "success" if "checkout-step-two" in d.current_url else "rejected")
        else:
            c.verify("error message", row["expected"], visible(d, ERROR).text)
    return run


for r in read_csv("login_data.csv"):
    REGISTRY.append(TestCase(f"TC-DDT-{r['case_id']}", f"Login data set: {r['description']}", CAT,
                             make_login_test(r)))
for r in read_csv("checkout_data.csv"):
    REGISTRY.append(TestCase(f"TC-DDT-{r['case_id']}", f"Checkout data set: {r['description']}", CAT,
                             make_checkout_test(r)))
