# Keep Awake for NVDA

Keep Awake stops your computer from going to sleep, locking the screen, or showing you as "away" in apps like Teams or Slack. While it is on, it sends a harmless key press after a random wait, using NVDA's own key sending. Windows counts that key press as activity, so it does not go idle.

## Quick start

* Press **NVDA+Shift+K** to turn Keep Awake on. You hear a high beep and "Keep Awake on".
* Press **NVDA+Shift+K** again to turn it off. You hear a low beep and "Keep Awake off".
* If you set a duration, Keep Awake turns itself off when the time runs out and tells you.

## Settings

Open the NVDA menu, then Preferences, Settings, and choose the **Keep Awake** category.

* **Minimum** and **Maximum, in seconds**: before each key press, Keep Awake waits a random time between these two values. The default is 50 to 110 seconds. A random wait looks more natural than a fixed one, and stays well under the shortest Windows and Teams idle timeouts. The minimum can never be higher than the maximum.
* **Key to send**: the key that is pressed. Choose from:
  * **F15** (recommended). No normal keyboard has it, so programs ignore it, but Windows still counts it as activity.
  * F13, F14 or F16, if a program reacts to F15.
  * Shift or Control.
  * Scroll Lock, pressed twice, so its on or off state stays the same.
* **Duration in minutes**: how long Keep Awake stays on after you turn it on. 0 means it stays on until you turn it off. The maximum is 1440 minutes, which is 24 hours.
* **Beep each time a key is sent**: plays a short, quiet beep, so you can check that it is working.
* **Turn on automatically when NVDA starts**.

If you change settings while Keep Awake is on, they take effect right away. A new duration counts from when you turned Keep Awake on.

## Commands

You can change all of these in NVDA's Input gestures dialog, in the **Keep Awake** category.

* **NVDA+Shift+K**: turn Keep Awake on or off.
* Report status (no key by default): tells you if Keep Awake is on, how much time is left, when the next key press is due and how many keys were sent.
* Open settings (no key by default): opens the Keep Awake settings.

## Notes

* Keep Awake never runs on secure screens such as the Windows sign-in screen or User Account Control prompts.
* The key presses do not reach NVDA's own command handling, so NVDA does not speak them.
* The key is sent even while you are typing. F15 does nothing in almost every program, so it is the safest choice. Shift or Control could briefly change a key you press at the same moment.
* Keep Awake does not change your Windows power plan. It stops sending keys when you turn it off or close NVDA.
* Your organisation's policy may still lock the computer after a fixed time, whatever activity there is.

## Changes

### 1.0.0

* First release.
* Random wait between a minimum and maximum, a choice of keys, a time limit, and the NVDA+Shift+K command.
* Key presses are sent with NVDA's own KeyboardInputGesture.send(). No direct Windows API calls.
* Works with 32-bit and 64-bit NVDA, from version 2024.1.

## For developers

Run `python build.py` to build `dist/keepAwake-<version>.nvda-addon`. To publish a release, raise `version` in `addon/manifest.ini`, update `.github/release-notes.md`, then either push a matching tag (for example `git tag v1.0.1 && git push origin v1.0.1`) or open the Actions tab, choose "Build and release add-on" and press "Run workflow". GitHub Actions builds the add-on, creates the tag `v<version>` and attaches the add-on to the release.
