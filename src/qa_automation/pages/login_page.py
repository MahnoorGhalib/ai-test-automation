from __future__ import annotations

from .base_page import BasePage


class LoginPage(BasePage):
    path = "index.html"
    USERNAME = BasePage.tid("username")
    PASSWORD = BasePage.tid("password")
    SUBMIT = BasePage.tid("login-button")
    ERROR = BasePage.tid("login-error")

    def login(self, username: str, password: str) -> None:
        self.el(self.USERNAME, "username field").fill(username)
        self.el(self.PASSWORD, "password field").fill(password)
        self.el(self.SUBMIT, "log in button").click()

    def error_text(self) -> str:
        return self.el(self.ERROR, "login error message").inner_text()
