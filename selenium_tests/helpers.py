"""Reusable SauceDemo page actions (shared by all suites)."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from framework import (click, clickable, is_displayed, present_all, type_into, visible, wait_for)
from selenium.webdriver.support import expected_conditions as EC

BASE = "https://www.saucedemo.com/"
INVENTORY = BASE + "inventory.html"
CART = BASE + "cart.html"
PASSWORD = "secret_sauce"

USERNAME = (By.ID, "user-name")
PASS = (By.ID, "password")
LOGIN_BTN = (By.ID, "login-button")
ERROR = (By.CSS_SELECTOR, "[data-test='error']")
ITEMS = (By.CSS_SELECTOR, ".inventory_item")
ITEM_NAMES = (By.CSS_SELECTOR, ".inventory_item_name")
ITEM_PRICES = (By.CSS_SELECTOR, ".inventory_item_price")
SORT = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
ADD_BTNS = (By.CSS_SELECTOR, "button[data-test^='add-to-cart']")
REMOVE_BTNS = (By.CSS_SELECTOR, "button[data-test^='remove']")
BADGE = (By.CSS_SELECTOR, ".shopping_cart_badge")
CART_LINK = (By.CSS_SELECTOR, ".shopping_cart_link")
CART_ITEMS = (By.CSS_SELECTOR, ".cart_item")
CHECKOUT = (By.ID, "checkout")
FIRST = (By.ID, "first-name")
LAST = (By.ID, "last-name")
ZIP = (By.ID, "postal-code")
CONTINUE = (By.ID, "continue")
FINISH = (By.ID, "finish")
MENU_BTN = (By.ID, "react-burger-menu-btn")
LOGOUT = (By.ID, "logout_sidebar_link")
TITLE = (By.CSS_SELECTOR, ".title")


def open_login(d):
    d.get(BASE)
    visible(d, LOGIN_BTN)


def login(d, user="standard_user", password=PASSWORD):
    open_login(d)
    type_into(d, USERNAME, user)
    type_into(d, PASS, password)
    click(d, LOGIN_BTN)


def login_ok(ctx, user=None):
    """Login as a prerequisite: failure => test BLOCKED."""
    user = user or ctx.user
    login(ctx.driver, user)
    ctx.require(f"login as {user}", "inventory" in ctx.driver.current_url)
    present_all(ctx.driver, ITEMS)          # wait until the product list has rendered


def names(d):
    return [e.text for e in present_all(d, ITEM_NAMES)]


def prices(d):
    return [float(e.text.replace("$", "")) for e in present_all(d, ITEM_PRICES)]


def sort_by(d, text):
    Select(visible(d, SORT)).select_by_visible_text(text)


def add_all(d):
    # re-find each loop: the DOM re-renders after every click
    while d.find_elements(*ADD_BTNS):
        d.find_elements(*ADD_BTNS)[0].click()


def badge_count(d):
    els = d.find_elements(*BADGE)
    return int(els[0].text) if els else 0


def add_n(d, n):
    for _ in range(n):
        clickable(d, ADD_BTNS).click()


def open_cart(d):
    click(d, CART_LINK)
    wait_for(d, EC.url_contains("cart.html"))
    visible(d, (By.CLASS_NAME, "cart_list"))        # cart contents rendered


def cart_names(d):
    return [e.text for e in d.find_elements(By.CSS_SELECTOR, ".cart_item .inventory_item_name")]


def fill_checkout(d, first, last, zip_):
    type_into(d, FIRST, first)
    type_into(d, LAST, last)
    type_into(d, ZIP, zip_)


def logout(d):
    click(d, MENU_BTN)
    click(d, LOGOUT)
    visible(d, LOGIN_BTN)
