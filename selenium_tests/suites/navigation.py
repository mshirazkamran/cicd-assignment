"""5. Navigation Testing"""
from selenium.webdriver.common.by import By

from framework import testcase, visible, click, wait_for
from selenium.webdriver.support import expected_conditions as EC
from helpers import *

CAT = "Navigation"


@testcase("TC-NAV-01", "Login redirects to the inventory page", CAT)
def nav_01(c):
    login_ok(c)
    c.verify("URL", INVENTORY, c.driver.current_url)
    c.verify("title", "Swag Labs", c.driver.title)


@testcase("TC-NAV-02", "Product name opens the product detail page", CAT)
def nav_02(c):
    d = c.driver
    login_ok(c)
    first = present = d.find_elements(*ITEM_NAMES)[0]
    name = first.text
    first.click()
    wait_for(d, EC.url_contains("inventory-item.html"))
    c.verify_in("detail URL", "inventory-item.html?id=", d.current_url)
    c.verify("detail page product name", name,
             visible(d, (By.CSS_SELECTOR, ".inventory_details_name")).text)


@testcase("TC-NAV-03", "'Back to products' returns to the inventory", CAT)
def nav_03(c):
    d = c.driver
    login_ok(c)
    d.find_elements(*ITEM_NAMES)[0].click()
    click(d, (By.ID, "back-to-products"))
    wait_for(d, EC.url_to_be(INVENTORY))
    c.verify("URL", INVENTORY, d.current_url)


@testcase("TC-NAV-04", "Cart icon opens the cart; Continue Shopping returns", CAT)
def nav_04(c):
    d = c.driver
    login_ok(c)
    open_cart(d)
    c.verify("cart URL", CART, d.current_url)
    c.verify("cart heading", "Your Cart", visible(d, TITLE).text)
    click(d, (By.ID, "continue-shopping"))
    wait_for(d, EC.url_to_be(INVENTORY))
    c.verify("back on inventory", INVENTORY, d.current_url)


@testcase("TC-NAV-05", "Browser back, forward and refresh", CAT)
def nav_05(c):
    d = c.driver
    login_ok(c)
    open_cart(d)
    d.back()
    wait_for(d, EC.url_to_be(INVENTORY))
    c.verify("after back", INVENTORY, d.current_url)
    d.forward()
    wait_for(d, EC.url_to_be(CART))
    c.verify("after forward", CART, d.current_url)
    d.refresh()
    c.verify("after refresh (same page)", CART, d.current_url)
    c.verify("heading after refresh", "Your Cart", visible(d, TITLE).text)


@testcase("TC-NAV-06", "Side menu: All Items and About links", CAT)
def nav_06(c):
    d = c.driver
    login_ok(c)
    open_cart(d)
    click(d, MENU_BTN)
    click(d, (By.ID, "inventory_sidebar_link"))
    wait_for(d, EC.url_to_be(INVENTORY))
    c.verify("All Items goes to inventory", INVENTORY, d.current_url)
    click(d, MENU_BTN)
    click(d, (By.ID, "about_sidebar_link"))
    wait_for(d, EC.url_contains("saucelabs.com"))
    c.verify_in("About goes to saucelabs.com", "saucelabs.com", d.current_url)


@testcase("TC-NAV-07", "Checkout navigation flow and Cancel", CAT)
def nav_07(c):
    d = c.driver
    login_ok(c)
    open_cart(d)
    click(d, CHECKOUT)
    c.verify_in("step one URL", "checkout-step-one", d.current_url)
    click(d, (By.ID, "cancel"))
    wait_for(d, EC.url_to_be(CART))
    c.verify("cancel returns to cart", CART, d.current_url)
