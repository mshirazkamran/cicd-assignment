"""3. Positive and Negative Testing"""
from selenium.webdriver.common.by import By

from framework import testcase, visible, click, type_into, wait_for
from selenium.webdriver.support import expected_conditions as EC
from helpers import *

CAT = "Positive/Negative"
NOMATCH = "Epic sadface: Username and password do not match any user in this service"


def _failed_login(c, user, pw, msg=None, contains=None):
    d = c.driver
    login(d, user, pw)
    err = visible(d, ERROR).text
    if msg is not None:
        c.verify("error message", msg, err)
    if contains:
        c.verify_in("error message", contains, err)
    c.verify_true("still on login page (not logged in)", "inventory" not in d.current_url)


@testcase("TC-PN-01", "Positive: valid credentials log in", CAT)
def pn_01(c):
    login(c.driver, "standard_user", PASSWORD)
    wait_for(c.driver, EC.url_contains("inventory"))
    c.verify("URL after login", INVENTORY, c.driver.current_url)


@testcase("TC-PN-02", "Negative: valid user, wrong password", CAT)
def pn_02(c):
    _failed_login(c, "standard_user", "wrong", NOMATCH)


@testcase("TC-PN-03", "Negative: invalid username", CAT)
def pn_03(c):
    _failed_login(c, "invalid_user", PASSWORD, NOMATCH)


@testcase("TC-PN-04", "Negative: mandatory username left empty", CAT)
def pn_04(c):
    _failed_login(c, "", PASSWORD, "Epic sadface: Username is required")


@testcase("TC-PN-05", "Negative: mandatory password left empty", CAT)
def pn_05(c):
    _failed_login(c, "standard_user", "", "Epic sadface: Password is required")


@testcase("TC-PN-06", "Negative: locked-out user is rejected", CAT)
def pn_06(c):
    _failed_login(c, "locked_out_user", PASSWORD, contains="locked out")


@testcase("TC-PN-07", "Unexpected input: SQL-injection string", CAT)
def pn_07(c):
    _failed_login(c, "' OR '1'='1", "' OR '1'='1", NOMATCH)


@testcase("TC-PN-08", "Unexpected input: script tag in username", CAT)
def pn_08(c):
    d = c.driver
    _failed_login(c, "<script>alert(1)</script>", PASSWORD, NOMATCH)
    c.verify("no JS alert triggered (page still usable)", "Swag Labs", d.title)


@testcase("TC-PN-09", "Unexpected input: 500-character username", CAT)
def pn_09(c):
    _failed_login(c, "a" * 500, PASSWORD, NOMATCH)


@testcase("TC-PN-10", "Negative: checkout with empty form is blocked", CAT)
def pn_10(c):
    d = c.driver
    login_ok(c)
    add_n(d, 1)
    open_cart(d)
    click(d, CHECKOUT)
    click(d, CONTINUE)
    c.verify("validation message", "Error: First Name is required", visible(d, ERROR).text)
    c.verify_true("still on checkout step one", "checkout-step-one" in d.current_url)
