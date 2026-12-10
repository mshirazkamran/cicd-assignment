"""6. Integration Testing (module interaction & data transfer)"""
from selenium.webdriver.common.by import By

from framework import testcase, visible, click, wait_for
from selenium.webdriver.support import expected_conditions as EC
from helpers import *

CAT = "Integration"


@testcase("TC-INT-01", "Login <-> Inventory: session user is carried over", CAT)
def int_01(c):
    d = c.driver
    login_ok(c)
    cookie = d.get_cookie("session-username")
    c.verify_true("session cookie created by login", cookie is not None)
    c.verify("cookie holds the logged-in user", c.user, cookie["value"] if cookie else None)
    c.verify("inventory loaded for that session", 6, len(d.find_elements(*ITEMS)))


@testcase("TC-INT-02", "Product Selection <-> Cart: name and price transfer", CAT)
def int_02(c):
    d = c.driver
    login_ok(c)
    card = d.find_elements(*ITEMS)[1]
    name = card.find_element(By.CSS_SELECTOR, ".inventory_item_name").text
    price = card.find_element(By.CSS_SELECTOR, ".inventory_item_price").text
    card.find_element(By.CSS_SELECTOR, "button").click()
    open_cart(d)
    row = d.find_element(*CART_ITEMS)
    c.verify("cart item name", name, row.find_element(By.CSS_SELECTOR, ".inventory_item_name").text)
    c.verify("cart item price", price, row.find_element(By.CSS_SELECTOR, ".inventory_item_price").text)


@testcase("TC-INT-03", "Product List <-> Product Details: data matches", CAT)
def int_03(c):
    d = c.driver
    login_ok(c)
    card = d.find_elements(*ITEMS)[2]
    name = card.find_element(By.CSS_SELECTOR, ".inventory_item_name").text
    price = card.find_element(By.CSS_SELECTOR, ".inventory_item_price").text
    desc = card.find_element(By.CSS_SELECTOR, ".inventory_item_desc").text
    card.find_element(By.CSS_SELECTOR, ".inventory_item_name").click()
    c.verify("detail name", name, visible(d, (By.CSS_SELECTOR, ".inventory_details_name")).text)
    c.verify("detail price", price, d.find_element(By.CSS_SELECTOR, ".inventory_details_price").text)
    c.verify("detail description", desc, d.find_element(By.CSS_SELECTOR, ".inventory_details_desc").text)


@testcase("TC-INT-04", "Product Details <-> Cart: add from details page", CAT)
def int_04(c):
    d = c.driver
    login_ok(c)
    name = d.find_elements(*ITEM_NAMES)[0].text
    d.find_elements(*ITEM_NAMES)[0].click()
    click(d, (By.CSS_SELECTOR, "button[data-test^='add-to-cart']"))
    c.verify("badge", 1, badge_count(d))
    open_cart(d)
    c.verify("cart contents", [name], cart_names(d))


@testcase("TC-INT-05", "Cart <-> Checkout Overview: items and totals", CAT)
def int_05(c):
    d = c.driver
    login_ok(c)
    add_n(d, 3)
    open_cart(d)
    items_in_cart = cart_names(d)
    click(d, CHECKOUT)
    fill_checkout(d, "Shiraz", "Kamran", "44000")
    click(d, CONTINUE)
    wait_for(d, EC.url_contains("checkout-step-two"))
    overview = [e.text for e in d.find_elements(By.CSS_SELECTOR, ".cart_item .inventory_item_name")]
    c.verify("overview lists same items as cart", items_in_cart, overview)
    unit = [float(e.text.replace("$", "")) for e in d.find_elements(By.CSS_SELECTOR, ".cart_item .inventory_item_price")]
    subtotal = float(d.find_element(By.CLASS_NAME, "summary_subtotal_label").text.split("$")[1])
    tax = float(d.find_element(By.CLASS_NAME, "summary_tax_label").text.split("$")[1])
    total = float(d.find_element(By.CLASS_NAME, "summary_total_label").text.split("$")[1])
    c.verify("item subtotal", round(sum(unit), 2), subtotal)
    c.verify("total = subtotal + tax", round(subtotal + tax, 2), total)
