"""2. Functional Testing (>= 5 major functionalities)"""
from selenium.webdriver.common.by import By

from framework import testcase, visible, click, present_all, wait_for
from selenium.webdriver.support import expected_conditions as EC
from helpers import *

CAT = "Functional Testing"


@testcase("TC-FUN-01", "User login with valid credentials", CAT)
def fun_01(c):
    d = c.driver
    login(d, c.user)
    wait_for(d, EC.url_contains("inventory"))
    c.verify("redirected to inventory", INVENTORY, d.current_url)
    c.verify("page heading", "Products", visible(d, TITLE).text)


@testcase("TC-FUN-02", "Sort products (all four sort options)", CAT)
def fun_02(c):
    d = c.driver
    login_ok(c)
    sort_by(d, "Name (A to Z)")
    n = names(d)
    c.verify("A-Z order", sorted(n), n)
    sort_by(d, "Name (Z to A)")
    n = names(d)
    c.verify("Z-A order", sorted(n, reverse=True), n)
    sort_by(d, "Price (low to high)")
    p = prices(d)
    c.verify("price low-high", sorted(p), p)
    sort_by(d, "Price (high to low)")
    p = prices(d)
    c.verify("price high-low", sorted(p, reverse=True), p)


@testcase("TC-FUN-03", "Add a product to the cart", CAT)
def fun_03(c):
    d = c.driver
    login_ok(c)
    c.verify("cart empty at start", 0, badge_count(d))
    click(d, ADD_BTNS)
    c.verify("cart badge after adding", 1, badge_count(d))
    c.verify("button turned into Remove", 1, len(d.find_elements(*REMOVE_BTNS)))


@testcase("TC-FUN-04", "Remove a product from the cart", CAT)
def fun_04(c):
    d = c.driver
    login_ok(c)
    add_n(d, 2)
    open_cart(d)
    c.verify("2 items in cart", 2, len(d.find_elements(*CART_ITEMS)))
    click(d, (By.CSS_SELECTOR, "button[data-test^='remove']"))
    c.verify("1 item left in cart page", 1, len(d.find_elements(*CART_ITEMS)))
    c.verify("badge updated", 1, badge_count(d))


@testcase("TC-FUN-05", "Checkout information form submission", CAT)
def fun_05(c):
    d = c.driver
    login_ok(c)
    add_n(d, 1)
    open_cart(d)
    click(d, CHECKOUT)
    fill_checkout(d, "Shiraz", "Kamran", "44000")
    click(d, CONTINUE)
    wait_for(d, EC.url_contains("checkout-step-two"))
    c.verify("overview page title", "Checkout: Overview", visible(d, TITLE).text)


@testcase("TC-FUN-06", "Logout from the application", CAT)
def fun_06(c):
    d = c.driver
    login_ok(c)
    logout(d)
    c.verify("back on login page", BASE, d.current_url)
    c.verify_true("login form displayed again", is_displayed(d, LOGIN_BTN))


@testcase("TC-FUN-07", "Reset App State clears the cart", CAT)
def fun_07(c):
    d = c.driver
    login_ok(c)
    add_n(d, 3)
    c.verify("badge before reset", 3, badge_count(d))
    click(d, MENU_BTN)
    click(d, (By.ID, "reset_sidebar_link"))
    d.refresh()
    c.verify("badge after reset", 0, badge_count(d))
