"""4. Boundary Value Testing

SauceDemo documents no min/max on text fields, so the limits of its *own*
numeric domain are used: cart quantity 0..6 (there are exactly 6 products),
the price range (min $7.99 / max $49.99) and the length of the checkout
first-name field (0 chars invalid, 1 char valid, very long accepted).
A numeric <input type=number> on the-internet.herokuapp.com is used for
large / non-numeric numeric boundaries.
"""
from selenium.webdriver.common.by import By

from framework import testcase, visible, click, type_into, wait_for
from selenium.webdriver.support import expected_conditions as EC
from helpers import *

CAT = "Boundary Value"


@testcase("TC-BVA-01", "Cart lower boundary: 0 items (no badge)", CAT)
def bva_01(c):
    login_ok(c)
    c.verify("badge count with empty cart", 0, badge_count(c.driver))


@testcase("TC-BVA-02", "Cart boundary: min+1 = 1 item", CAT)
def bva_02(c):
    login_ok(c)
    add_n(c.driver, 1)
    c.verify("badge count", 1, badge_count(c.driver))


@testcase("TC-BVA-03", "Cart boundary: max-1 = 5 items", CAT)
def bva_03(c):
    login_ok(c)
    add_n(c.driver, 5)
    c.verify("badge count", 5, badge_count(c.driver))
    c.verify("one add button remains", 1, len(c.driver.find_elements(*ADD_BTNS)))


@testcase("TC-BVA-04", "Cart upper boundary: max = 6 items (all products)", CAT)
def bva_04(c):
    login_ok(c)
    add_all(c.driver)
    c.verify("badge count", 6, badge_count(c.driver))
    c.verify("no add button left (cannot exceed max)", 0, len(c.driver.find_elements(*ADD_BTNS)))


@testcase("TC-BVA-05", "Cart boundary: remove back to 0 items", CAT)
def bva_05(c):
    d = c.driver
    login_ok(c)
    add_n(d, 1)
    click(d, REMOVE_BTNS)
    c.verify("badge disappears at 0", 0, badge_count(d))


@testcase("TC-BVA-06", "Price boundaries: min $7.99 and max $49.99", CAT)
def bva_06(c):
    d = c.driver
    login_ok(c)
    sort_by(d, "Price (low to high)")
    p = prices(d)
    c.verify("minimum price", 7.99, p[0])
    c.verify("maximum price", 49.99, p[-1])


@testcase("TC-BVA-07", "Checkout first-name length: 0 rejected, 1 and 200 accepted", CAT)
def bva_07(c):
    d = c.driver
    login_ok(c)
    add_n(d, 1)
    open_cart(d)
    click(d, CHECKOUT)
    fill_checkout(d, "", "K", "1")
    click(d, CONTINUE)
    c.verify("0 chars rejected", "Error: First Name is required", visible(d, ERROR).text)
    for n in (1, 200):
        fill_checkout(d, "x" * n, "K", "1")
        click(d, CONTINUE)
        wait_for(d, EC.url_contains("checkout-step-two"))
        c.verify(f"{n} chars accepted", True, "checkout-step-two" in d.current_url)
        d.back()
        visible(d, FIRST)


@testcase("TC-BVA-08", "Numeric input: boundary and invalid numbers", CAT)
def bva_08(c):
    d = c.driver
    d.get("https://the-internet.herokuapp.com/inputs")
    box = visible(d, (By.CSS_SELECTOR, "input[type=number]"))
    for v in ("0", "-1", "2147483647", "2147483648"):
        box.clear()
        box.send_keys(v)
        c.verify(f"number {v} accepted", v, box.get_attribute("value"))
    box.clear()
    box.send_keys("abc")
    c.verify("letters rejected by number field", "", box.get_attribute("value"))
