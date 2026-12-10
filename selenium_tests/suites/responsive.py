"""11. Responsive Design Testing: resize the window with WebDriver"""
from selenium.webdriver.common.by import By

from framework import testcase, visible, click, wait_for, REGISTRY, TestCase
from helpers import *

CAT = "Responsive"
DEVICES = [("RWD-01", "Desktop", 1920, 1080), ("RWD-02", "Tablet", 768, 1024), ("RWD-03", "Mobile", 390, 844)]


def make(name, w, h):
    def run(c):
        d = c.driver
        d.set_window_size(w, h)                       # resize through WebDriver
        vw = d.execute_script("return window.innerWidth")
        c.verify("viewport width applied", w, vw)
        open_login(d)
        c.verify_true("login elements visible", all(is_displayed(d, x) for x in (USERNAME, PASS, LOGIN_BTN)))
        login(d, c.user)
        wait_for(d, lambda dr: "inventory" in dr.current_url)
        c.verify("6 products rendered", 6, len(d.find_elements(*ITEMS)))
        c.verify_true("menu button, cart and sort visible",
                      all(is_displayed(d, x) for x in (MENU_BTN, CART_LINK, SORT)))
        c.verify_true("first product + button visible without horizontal scroll",
                      d.execute_script("return document.documentElement.scrollWidth <= window.innerWidth"))
        click(d, ADD_BTNS)                             # still functional
        c.verify("add-to-cart works at this size", 1, badge_count(d))
        c.snap("inventory")
        click(d, MENU_BTN)
        c.verify_true("side menu opens", visible(d, LOGOUT).is_displayed())
    return run


for tid, name, w, h in DEVICES:
    REGISTRY.append(TestCase(f"TC-{tid}", f"{name} {w}x{h}: UI visible and functional", CAT, make(name, w, h)))
