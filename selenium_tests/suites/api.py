"""10. API Testing via Selenium WebDriver (public demo API: JSONPlaceholder)"""
import json

from selenium.webdriver.common.by import By

from framework import testcase, visible
from helpers import *

CAT = "API Testing"
API = "https://jsonplaceholder.typicode.com"


def get_json(d, path):
    d.get(API + path)                       # 1. access endpoint with WebDriver
    raw = visible(d, (By.TAG_NAME, "pre")).text   # 2. JSON shown in browser
    return json.loads(raw)


@testcase("TC-API-01", "GET /users/1 returns required fields", CAT)
def api_01(c):
    data = get_json(c.driver, "/users/1")
    for f in ("id", "name", "username", "email", "address", "phone", "website", "company"):
        c.verify_true(f"field '{f}' present", f in data)


@testcase("TC-API-02", "GET /users/1 returns expected values", CAT)
def api_02(c):
    data = get_json(c.driver, "/users/1")
    c.verify("id", 1, data.get("id"))
    c.verify("name", "Leanne Graham", data.get("name"))
    c.verify("username", "Bret", data.get("username"))
    c.verify("email", "Sincere@april.biz", data.get("email"))


@testcase("TC-API-03", "GET /posts/1 fields and linked userId", CAT)
def api_03(c):
    data = get_json(c.driver, "/posts/1")
    c.verify("keys", ["body", "id", "title", "userId"], sorted(data))
    c.verify("userId", 1, data["userId"])


@testcase("TC-API-04", "GET /users returns a list of 10 users", CAT)
def api_04(c):
    data = get_json(c.driver, "/users")
    c.verify("list size", 10, len(data))
    c.verify("ids are 1..10", list(range(1, 11)), [u["id"] for u in data])


@testcase("TC-API-05", "Invalid resource ID /users/9999 returns empty object (404)", CAT)
def api_05(c):
    d = c.driver
    data = get_json(d, "/users/9999")
    c.verify("body is an empty JSON object", {}, data)
    status = d.execute_script("return performance.getEntriesByType('navigation')[0].responseStatus")
    c.verify("HTTP status (from Navigation Timing)", 404, status)
