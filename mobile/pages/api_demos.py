"""Page objects for ApiDemos, the official Appium sample app (io.appium.android.apis).

Elements are found by resource id where the app has one, and by visible text otherwise
(UiScrollable scrolls the list until the text is on screen).
"""

from __future__ import annotations

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

PACKAGE = "io.appium.android.apis"


class Screen:
    def __init__(self, driver, timeout: int = 10):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def by_id(self, resource_id: str):
        full = resource_id if ":" in resource_id else f"{PACKAGE}:id/{resource_id}"
        return self.wait.until(ec.presence_of_element_located((AppiumBy.ID, full)))

    def scroll_to_text(self, text: str):
        selector = ('new UiScrollable(new UiSelector().scrollable(true))'
                    f'.scrollIntoView(new UiSelector().text("{text}"))')
        return self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, selector)

    def tap_text(self, text: str) -> None:
        self.scroll_to_text(text).click()

    def has_text(self, text: str) -> bool:
        return bool(self.driver.find_elements(AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().text("{text}")'))


class MainMenu(Screen):
    """The first list: Accessibility, Animation, App, Content, Graphics, Media, NFC, OS, Preference, Text, Views."""

    def open(self, *path: str) -> None:
        for item in path:
            self.tap_text(item)


class ControlsScreen(Screen):
    """Views > Controls > 1. Light Theme: a text field, checkboxes, radio buttons and a toggle."""

    def type_text(self, text: str) -> str:
        field = self.by_id("edit")
        field.clear()
        field.send_keys(text)
        return field.text

    def check_first_checkbox(self) -> bool:
        box = self.by_id("check1")
        if box.get_attribute("checked") != "true":
            box.click()
        return box.get_attribute("checked") == "true"


class AlertDialogsScreen(Screen):
    """App > Alert Dialogs: buttons that open different dialogs."""

    def open_ok_cancel_dialog(self) -> str:
        self.by_id("two_buttons").click()
        return self.by_id("android:id/alertTitle").text

    def press_ok(self) -> None:
        self.by_id("android:id/button1").click()

    def dialog_open(self) -> bool:
        return bool(self.driver.find_elements(AppiumBy.ID, "android:id/alertTitle"))
