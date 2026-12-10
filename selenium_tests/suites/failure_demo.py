"""14. Screenshot capture and failure handling (intentional failures, demo only)"""
from selenium.webdriver.common.by import By

from framework import testcase, visible
from helpers import *

CAT = "Failure Handling (demo)"


@testcase("TC-FH-01", "Intentional wrong expectation -> FAIL + screenshot", CAT)
def fh_01(c):
    open_login(c.driver)
    c.verify("page title (deliberately wrong expected value)", "Swag Labz", c.driver.title)


@testcase("TC-FH-02", "Missing element -> exception handled -> FAIL + screenshot", CAT)
def fh_02(c):
    open_login(c.driver)
    visible(c.driver, (By.ID, "does-not-exist"), timeout=3)      # raises TimeoutException


@testcase("TC-FH-03", "Prerequisite fails (locked-out user) -> BLOCKED", CAT)
def fh_03(c):
    login_ok(c, "locked_out_user")        # login impossible -> test cannot run
    c.verify("never reached", True, True)


@testcase("TC-FH-04", "Healthy control test -> PASS", CAT)
def fh_04(c):
    open_login(c.driver)
    c.verify("page title", "Swag Labs", c.driver.title)
