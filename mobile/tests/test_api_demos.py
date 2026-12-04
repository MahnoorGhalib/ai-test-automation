"""Appium end-to-end tests for the ApiDemos Android app.

Run (with an emulator and the Appium server running, see mobile/GUIDE.md):
    APPIUM_SERVER=http://127.0.0.1:4723 pytest mobile -v
"""

import pytest

pytest.importorskip("appium", reason="pip install -e '.[mobile]'")

from mobile.pages.api_demos import AlertDialogsScreen, ControlsScreen, MainMenu  # noqa: E402


def test_views_menu_lists_controls(driver):
    MainMenu(driver).open("Views")
    assert MainMenu(driver).scroll_to_text("Controls").is_displayed()


def test_type_text_and_check_a_checkbox(driver):
    MainMenu(driver).open("Views", "Controls", "1. Light Theme")
    screen = ControlsScreen(driver)
    assert screen.type_text("Hello from Appium") == "Hello from Appium"
    assert screen.check_first_checkbox()


def test_ok_cancel_dialog_opens_and_closes(driver):
    MainMenu(driver).open("App", "Alert Dialogs")
    dialogs = AlertDialogsScreen(driver)
    title = dialogs.open_ok_cancel_dialog()
    assert title  # the dialog shows a title
    dialogs.press_ok()
    assert not dialogs.dialog_open()
