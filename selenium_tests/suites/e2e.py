"""7. End-to-End Testing: browse -> cart -> checkout (stops before 'Finish', no order placed)"""
from selenium.webdriver.common.by import By

from framework import testcase, visible, click, wait_for
from selenium.webdriver.support import expected_conditions as EC
from helpers import *

CAT = "End-to-End"


@testcase("TC-E2E-01", "Login > sort > select 2 products > cart > checkout > overview > cancel > logout", CAT)
def e2e_01(c):
    d = c.driver
    # 1 login
    login_ok(c)
    c.verify("[1] logged in", INVENTORY, d.current_url)
    # 2 sort low to high and pick the two cheapest
    sort_by(d, "Price (low to high)")
    cheapest = names(d)[:2]
    cheapest_prices = prices(d)[:2]
    for card in d.find_elements(*ITEMS)[:2]:
        card.find_element(By.CSS_SELECTOR, "button").click()
    c.verify("[2] badge shows 2", 2, badge_count(d))
    # 3 cart
    open_cart(d)
    c.verify("[3] cart has the 2 chosen products", cheapest, cart_names(d))
    # 4 checkout info
    click(d, CHECKOUT)
    fill_checkout(d, "Muhammad Shiraz", "Kamran", "44000")
    click(d, CONTINUE)
    wait_for(d, EC.url_contains("checkout-step-two"))
    # 5 overview
    subtotal = float(visible(d, (By.CLASS_NAME, "summary_subtotal_label")).text.split("$")[1])
    c.verify("[5] overview subtotal", round(sum(cheapest_prices), 2), subtotal)
    c.verify("[5] payment info shown", "SauceCard #31337",
             d.find_element(By.CSS_SELECTOR, "[data-test='payment-info-value']").text)
    c.snap("overview")
    # 6 stop: cancel instead of Finish (no order placed)
    click(d, (By.ID, "cancel"))
    wait_for(d, EC.url_to_be(INVENTORY))
    c.verify("[6] cancelled back on inventory, cart kept", 2, badge_count(d))
    # 7 logout
    logout(d)
    c.verify("[7] logged out", BASE, d.current_url)
