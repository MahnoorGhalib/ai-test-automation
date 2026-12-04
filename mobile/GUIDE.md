# Mobile testing with Appium (Android)

This folder has **Appium (Python) end-to-end tests** for **ApiDemos**, the official free sample app of the
Appium project, written with the same page-object pattern as the web tests.

> **Status: guide + code, not run in CI.** The tests need an Android emulator (or phone) and a running Appium
> server, which a normal CI runner doesn't have. They were checked with `ruff` and compile, but **they have not
> been run against a device yet**. Without `APPIUM_SERVER` set, pytest skips them.

| File | What it does |
|---|---|
| `mobile/pages/api_demos.py` | Page objects: `MainMenu`, `ControlsScreen`, `AlertDialogsScreen` |
| `mobile/conftest.py` | `driver` fixture (UiAutomator2), skips cleanly if Appium isn't set up |
| `mobile/tests/test_api_demos.py` | 3 tests: menu navigation, typing + checkbox, open/close a dialog |

## Setup (Windows, all free)

1. **Java:** install a JDK 17 (for example Eclipse Temurin) and set `JAVA_HOME`.
2. **Android Studio:** install it, open **More Actions > SDK Manager** and install an Android SDK (API 34).
   Set `ANDROID_HOME` to the SDK folder (shown in the SDK Manager), and add `%ANDROID_HOME%\platform-tools` to `PATH`.
3. **Emulator:** in Android Studio open **Device Manager > Create device**, choose a Pixel phone with API 34, and start it.
   Check with `adb devices`; it should list `emulator-5554`.
4. **Node.js** (LTS), then the Appium server and the Android driver:
   ```
   npm install -g appium
   appium driver install uiautomator2
   ```
   Optional check: `npm install -g @appium/doctor` and then `appium-doctor --android`.
5. **The app:** download `ApiDemos-debug.apk` from the releases page of
   [github.com/appium/android-apidemos](https://github.com/appium/android-apidemos/releases) and save it as
   `mobile/apps/ApiDemos-debug.apk` (the `.apk` is git-ignored).
6. **Python client:** in the project venv run `pip install -e ".[mobile]"`.

## Run

Terminal 1:
```
appium
```
Terminal 2 (project folder, venv active):
```
set APPIUM_SERVER=http://127.0.0.1:4723
pytest mobile -v
```
On macOS/Linux use `APPIUM_SERVER=http://127.0.0.1:4723 pytest mobile -v`.
Optional settings: `ANDROID_DEVICE` (default `emulator-5554`) and `APP_PATH` (another `.apk`).

## Finding locators

Use **Appium Inspector** (free desktop app) with the same capabilities as in `mobile/conftest.py`
(`platformName=Android`, `appium:automationName=UiAutomator2`, `appium:app=<path to apk>`). Prefer, in this order:
resource id (`io.appium.android.apis:id/edit`), accessibility id, and visible text with `UiSelector`.
Avoid XPath on mobile: it is slow and breaks easily.

## For a client's own app

Replace the `.apk` and write one page object per screen, the same pattern as here. For iOS, the same structure
works with the XCUITest driver (`appium driver install xcuitest`) on a Mac.
