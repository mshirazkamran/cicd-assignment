"""1. User Interface Testing"""
from selenium.webdriver.common.by import By

from framework import testcase, visible, click, wait_for
from selenium.webdriver.support import expected_conditions as EC
from helpers import *

CAT = "UI Testing"


@testcase("TC-UI-01", "Homepage loads successfully", CAT)
def ui_01(c):
    c.driver.get(BASE)
    visible(c.driver, LOGIN_BTN)
    c.verify("page ready state", "complete", c.driver.execute_script("return document.readyState"))
    c.verify_true("login form is displayed", is_displayed(c.driver, LOGIN_BTN))


@testcase("TC-UI-02", "Page title and URL are correct", CAT)
def ui_02(c):
    open_login(c.driver)
    c.verify("page title", "Swag Labs", c.driver.title)
    c.verify("page URL", BASE, c.driver.current_url)


@testcase("TC-UI-03", "Login page UI elements are visible", CAT)
def ui_03(c):
    d = c.driver
    open_login(d)
    c.verify("logo text", "Swag Labs", d.find_element(By.CLASS_NAME, "login_logo").text)
    c.verify_true("username field displayed", is_displayed(d, USERNAME))
    c.verify_true("password field displayed", is_displayed(d, PASS))
    c.verify_true("login button displayed", is_displayed(d, LOGIN_BTN))
    c.verify("username placeholder", "Username", d.find_element(*USERNAME).get_attribute("placeholder"))
    c.verify("password placeholder", "Password", d.find_element(*PASS).get_attribute("placeholder"))
    c.verify("password is masked", "password", d.find_element(*PASS).get_attribute("type"))
    c.verify("login button label", "Login", d.find_element(*LOGIN_BTN).get_attribute("value"))
    c.verify_true("credentials hint box displayed", is_displayed(d, (By.ID, "login_credentials")))


@testcase("TC-UI-04", "Login inputs and button are enabled", CAT)
def ui_04(c):
    d = c.driver
    open_login(d)
    c.verify_true("username enabled", d.find_element(*USERNAME).is_enabled())
    c.verify_true("password enabled", d.find_element(*PASS).is_enabled())
    c.verify_true("login button enabled", d.find_element(*LOGIN_BTN).is_enabled())


@testcase("TC-UI-05", "Input is disabled, then enabled after explicit wait", CAT)
def ui_05(c):
    # SauceDemo has no disabled controls, so the-internet 'Dynamic Controls' is used.
    d = c.driver
    d.get("https://the-internet.herokuapp.com/dynamic_controls")
    box = (By.CSS_SELECTOR, "#input-example input")
    c.verify("input initially disabled", False, d.find_element(*box).is_enabled())
    click(d, (By.CSS_SELECTOR, "#input-example button"))
    wait_for(d, EC.element_to_be_clickable(box))          # explicit wait
    c.verify("input enabled after clicking Enable", True, d.find_element(*box).is_enabled())
    c.verify("status message", "It's enabled!", visible(d, (By.ID, "message")).text)


@testcase("TC-UI-06", "Inventory page UI elements are visible", CAT)
def ui_06(c):
    d = c.driver
    login_ok(c)
    c.verify("header title", "Products", visible(d, TITLE).text)
    c.verify("number of product cards", 6, len(d.find_elements(*ITEMS)))
    c.verify_true("menu button displayed", is_displayed(d, MENU_BTN))
    c.verify_true("cart link displayed", is_displayed(d, CART_LINK))
    c.verify_true("sort dropdown displayed", is_displayed(d, SORT))
    c.verify_true("footer displayed", is_displayed(d, (By.CLASS_NAME, "footer")))
    imgs = d.find_elements(By.CSS_SELECTOR, ".inventory_item_img img")
    wait_for(d, lambda dr: all(dr.execute_script("return arguments[0].complete && arguments[0].naturalWidth>0", i) for i in imgs))
    c.verify("all product images loaded and displayed", True, all(i.is_displayed() for i in imgs))
    c.verify("each card has an add-to-cart button", 6, len(d.find_elements(*ADD_BTNS)))


@testcase("TC-UI-07", "Footer social links are present with correct targets", CAT)
def ui_07(c):
    d = c.driver
    login_ok(c)
    def href(css):
        return d.find_element(By.CSS_SELECTOR, css).get_attribute("href")
    c.verify("X (Twitter) link", "https://x.com/saucelabs", href(".social_x a"))
    c.verify("Facebook link", "https://www.facebook.com/saucelabs", href(".social_facebook a"))
    c.verify("LinkedIn link", "https://www.linkedin.com/company/sauce-labs/", href(".social_linkedin a"))
