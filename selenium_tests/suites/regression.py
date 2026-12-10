"""9. Regression suite: 6 critical, previously automated checks.

SauceDemo is a live third-party site that cannot be modified, so the
'application modification' is simulated with the site's own built-in
variant user `problem_user`, which exposes the same UI with known defects
(= a faulty new build). The same suite is run for `standard_user`
(baseline) and `problem_user` (modified build), then results are compared.
"""
from selenium.webdriver.common.by import By

from framework import testcase, visible, click, wait_for
from selenium.webdriver.support import expected_conditions as EC
from helpers import *

CAT = "Regression"
IDS = ["TC-REG-01", "TC-REG-02", "TC-REG-03", "TC-REG-04", "TC-REG-05", "TC-REG-06"]


@testcase("TC-REG-01", "Login reaches the inventory page", CAT)
def reg_01(c):
    login(c.driver, c.user)
    wait_for(c.driver, EC.url_contains("inventory"))
    c.verify("URL", INVENTORY, c.driver.current_url)


@testcase("TC-REG-02", "Product catalogue shows 6 distinct product images", CAT)
def reg_02(c):
    d = c.driver
    login_ok(c)
    c.verify("product count", 6, len(d.find_elements(*ITEMS)))
    srcs = [i.get_attribute("src") for i in d.find_elements(By.CSS_SELECTOR, ".inventory_item_img img")]
    c.verify("distinct images", 6, len(set(srcs)))


@testcase("TC-REG-03", "Sort by price low to high", CAT)
def reg_03(c):
    d = c.driver
    login_ok(c)
    sort_by(d, "Price (low to high)")
    p = prices(d)
    c.verify("ascending prices", sorted(p), p)


@testcase("TC-REG-04", "Add 3 products to cart updates badge and cart", CAT)
def reg_04(c):
    d = c.driver
    login_ok(c)
    for btn in d.find_elements(*ADD_BTNS)[:3]:
        btn.click()
    c.verify("badge", 3, badge_count(d))
    open_cart(d)
    c.verify("items in cart", 3, len(d.find_elements(*CART_ITEMS)))


@testcase("TC-REG-05", "Remove a product from the inventory page", CAT)
def reg_05(c):
    d = c.driver
    login_ok(c)
    add_n(d, 2)
    click(d, REMOVE_BTNS)
    c.verify("badge after removing one", 1, badge_count(d))


@testcase("TC-REG-06", "Checkout form accepts valid data and reaches overview", CAT)
def reg_06(c):
    d = c.driver
    login_ok(c)
    add_n(d, 1)
    open_cart(d)
    click(d, CHECKOUT)
    fill_checkout(d, "Shiraz", "Kamran", "44000")
    click(d, CONTINUE)
    wait_for(d, EC.url_contains("checkout-step-two"))
    c.verify("overview reached", "Checkout: Overview", visible(d, TITLE).text)
