"""13. Session and Cookie Testing"""
from selenium.webdriver.common.by import By

from framework import testcase, visible, click, wait_for
from selenium.webdriver.support import expected_conditions as EC
from helpers import *

CAT = "Session/Cookie"
PROTECT_MSG = "Epic sadface: You can only access '/inventory.html' when you are logged in."


@testcase("TC-SES-01", "Login creates a session cookie", CAT)
def ses_01(c):
    login_ok(c)
    ck = c.driver.get_cookie("session-username")
    c.verify_true("session-username cookie exists", ck is not None)
    c.verify("cookie value", c.user, ck["value"] if ck else None)


@testcase("TC-SES-02", "Session persists after page refresh", CAT)
def ses_02(c):
    d = c.driver
    login_ok(c)
    d.refresh()
    c.verify("still on inventory", INVENTORY, d.current_url)
    c.verify("products still displayed", 6, len(present_all_safe(d)))


def present_all_safe(d):
    return d.find_elements(*ITEMS)


@testcase("TC-SES-03", "Deleting cookies ends the session", CAT)
def ses_03(c):
    d = c.driver
    login_ok(c)
    d.delete_all_cookies()
    d.refresh()
    wait_for(d, EC.url_to_be(BASE))
    c.verify("redirected to login", BASE, d.current_url)
    c.verify("access-denied message", PROTECT_MSG, visible(d, ERROR).text)


@testcase("TC-SES-04", "Logout terminates the session", CAT)
def ses_04(c):
    d = c.driver
    login_ok(c)
    logout(d)
    c.verify("on login page", BASE, d.current_url)
    c.verify("session cookie removed", None, d.get_cookie("session-username"))


@testcase("TC-SES-05", "Protected page blocked after logout (direct URL)", CAT)
def ses_05(c):
    d = c.driver
    login_ok(c)
    logout(d)
    d.get(INVENTORY)
    wait_for(d, EC.url_to_be(BASE))
    c.verify("redirected to login", BASE, d.current_url)
    c.verify("access-denied message", PROTECT_MSG, visible(d, ERROR).text)


@testcase("TC-SES-06", "Browser Back after logout cannot reopen protected page", CAT)
def ses_06(c):
    d = c.driver
    login_ok(c)
    logout(d)
    d.back()
    d.refresh()
    c.verify_true("inventory not shown", len(d.find_elements(*ITEMS)) == 0)
    c.verify_true("login form shown", is_displayed(d, LOGIN_BTN))


@testcase("TC-SES-07", "Protected cart page blocked without login", CAT)
def ses_07(c):
    d = c.driver
    d.get(CART)
    wait_for(d, EC.url_to_be(BASE))
    c.verify("redirected to login", BASE, d.current_url)
