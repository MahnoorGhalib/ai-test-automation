"""Appium driver fixture. The mobile tests need a running Appium server and an Android emulator or device,
so they are skipped unless APPIUM_SERVER is set (see mobile/GUIDE.md). They are not part of CI."""

import os
from pathlib import Path

import pytest

APK = Path(__file__).parent / "apps" / "ApiDemos-debug.apk"


@pytest.fixture
def driver():
    if not os.getenv("APPIUM_SERVER"):
        pytest.skip("Set APPIUM_SERVER (e.g. http://127.0.0.1:4723) and start an emulator; see mobile/GUIDE.md")
    from appium import webdriver
    from appium.options.android import UiAutomator2Options

    app = Path(os.getenv("APP_PATH", str(APK))).resolve()
    if not app.exists():
        pytest.skip(f"App not found: {app}. Download ApiDemos-debug.apk (see mobile/GUIDE.md).")
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = os.getenv("ANDROID_DEVICE", "emulator-5554")
    options.app = str(app)
    options.new_command_timeout = 120
    drv = webdriver.Remote(os.environ["APPIUM_SERVER"], options=options)
    drv.implicitly_wait(2)
    yield drv
    drv.quit()
