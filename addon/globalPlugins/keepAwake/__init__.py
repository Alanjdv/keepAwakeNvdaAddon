# Keep Awake add-on for NVDA
# Copyright (C) 2026 alanjdv
# This file is covered by the GNU General Public License version 2 or later.
# See https://www.gnu.org/licenses/old-licenses/gpl-2.0.html for details.

"""Keep Awake: stops Windows from sleeping, locking or showing you as "away".

While on, it sends a harmless key press (F15 by default) with NVDA's own
KeyboardInputGesture.send(), after a random wait between a minimum and maximum
number of seconds. NVDA+Shift+K turns it on or off.
"""

import random
import time

import addonHandler
import config
import globalPluginHandler
import globalVars
import gui
import tones
import ui
import wx
from gui.settingsDialogs import NVDASettingsDialog
from keyboardHandler import KeyboardInputGesture
from logHandler import log
from scriptHandler import script

from . import settingsPanel
from .keys import CONF_SECTION, DEFAULT_KEY, confspec, getGestureNames, getKeyLabels
from .settingsPanel import KeepAwakeSettingsPanel

addonHandler.initTranslation()

# Translators: Category of Keep Awake commands in NVDA's Input gestures dialog.
SCRIPT_CATEGORY = _("Keep Awake")


def _formatDuration(seconds: float) -> str:
	"""Speakable duration such as "1 hour 5 minutes" or "40 seconds"."""
	seconds = max(0, int(round(seconds)))
	hours, rest = divmod(seconds, 3600)
	minutes, secs = divmod(rest, 60)
	parts = []
	if hours:
		# Translators: Part of a spoken duration, e.g. "2 hours".
		parts.append(ngettext("{n} hour", "{n} hours", hours).format(n=hours))
	if minutes:
		# Translators: Part of a spoken duration, e.g. "5 minutes".
		parts.append(ngettext("{n} minute", "{n} minutes", minutes).format(n=minutes))
	if secs and not hours:
		# Translators: Part of a spoken duration, e.g. "30 seconds".
		parts.append(ngettext("{n} second", "{n} seconds", secs).format(n=secs))
	if not parts:
		# Translators: Part of a spoken duration, e.g. "0 seconds".
		parts.append(ngettext("{n} second", "{n} seconds", 0).format(n=0))
	return " ".join(parts)


def _keyName(keyId: str) -> str:
	"""Short spoken name of the chosen key, without the explanation in brackets."""
	labels = dict(getKeyLabels())
	return labels.get(keyId, labels[DEFAULT_KEY]).split(" (")[0]


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	def __init__(self, *args, **kwargs) -> None:
		super().__init__(*args, **kwargs)
		self._active = False
		self._timer: wx.CallLater | None = None
		self._startTime: float | None = None
		self._endTime: float | None = None
		self._nextPressTime: float | None = None
		self._pressCount = 0
		# Never run on secure screens (sign-in, UAC): no settings, no key presses there.
		if globalVars.appArgs.secure:
			return
		config.conf.spec[CONF_SECTION] = confspec
		NVDASettingsDialog.categoryClasses.append(KeepAwakeSettingsPanel)
		settingsPanel.onSettingsSaved = self._onSettingsSaved
		if config.conf[CONF_SECTION]["autoStart"]:
			# Wait until NVDA has finished starting before announcing anything.
			wx.CallAfter(self._start, announce=False)

	def terminate(self) -> None:
		self._stop()
		settingsPanel.onSettingsSaved = None
		try:
			NVDASettingsDialog.categoryClasses.remove(KeepAwakeSettingsPanel)
		except ValueError:
			pass
		super().terminate()

	# --- Core logic ---

	@property
	def _cfg(self):
		return config.conf[CONF_SECTION]

	def _start(self, announce: bool = True) -> None:
		self._active = True
		self._startTime = time.monotonic()
		self._pressCount = 0
		self._updateEndTime()
		self._scheduleNext()
		log.info(
			"Keep Awake on: key=%s, interval=%s-%ss, duration=%s min",
			self._cfg["key"],
			self._cfg["minInterval"],
			self._cfg["maxInterval"],
			self._cfg["durationMinutes"],
		)
		if announce:
			tones.beep(880, 60)
			ui.message(self._describeOn())

	def _stop(self, announce: bool = False, expired: bool = False) -> None:
		wasActive = self._active
		self._active = False
		self._cancelTimer()
		self._startTime = self._endTime = self._nextPressTime = None
		if wasActive:
			log.info("Keep Awake off after %d key presses", self._pressCount)
		if announce:
			tones.beep(440, 60)
			if expired:
				# Translators: Spoken when the chosen duration has run out.
				ui.message(_("Keep Awake finished. Your computer can sleep again."))
			else:
				# Translators: Spoken when the user turns Keep Awake off.
				ui.message(_("Keep Awake off"))

	def _updateEndTime(self) -> None:
		minutes = self._cfg["durationMinutes"]
		if minutes > 0 and self._startTime is not None:
			self._endTime = self._startTime + minutes * 60
		else:
			self._endTime = None

	def _cancelTimer(self) -> None:
		if self._timer is not None:
			self._timer.Stop()
			self._timer = None

	def _scheduleNext(self) -> None:
		self._cancelTimer()
		if not self._active:
			return
		low, high = sorted((self._cfg["minInterval"], self._cfg["maxInterval"]))
		delay = random.uniform(low, high)
		now = time.monotonic()
		if self._endTime is not None and now + delay >= self._endTime:
			self._nextPressTime = None
			callback = self._onExpired
			delay = max(0.0, self._endTime - now)
		else:
			self._nextPressTime = now + delay
			callback = self._onTimer
		self._timer = wx.CallLater(max(1, int(delay * 1000)), callback)

	def _onTimer(self) -> None:
		self._timer = None
		if not self._active:
			return
		try:
			self._pressKey()
		except Exception:
			log.exception("Keep Awake: error while sending the key press")
		self._scheduleNext()

	def _onExpired(self) -> None:
		self._timer = None
		if self._active:
			self._stop(announce=True, expired=True)

	def _pressKey(self) -> None:
		cfg = self._cfg
		gestureNames = getGestureNames(cfg["key"])
		for name in gestureNames:
			KeyboardInputGesture.fromName(name).send()
		self._pressCount += 1
		if cfg["beepOnKeyPress"]:
			tones.beep(1200, 15, left=15, right=15)
		log.debug("Keep Awake: sent %s", "+".join(gestureNames))

	def _onSettingsSaved(self) -> None:
		if not self._active:
			return
		# Apply new settings right away; a new duration counts from when Keep Awake was turned on.
		self._updateEndTime()
		self._scheduleNext()

	# --- Messages ---

	def _describeOn(self) -> str:
		if self._endTime is not None:
			# Translators: Spoken when Keep Awake is turned on for a limited time. {duration} is e.g. "30 minutes".
			msg = _("Keep Awake on for {duration}").format(
				duration=_formatDuration(self._endTime - time.monotonic()),
			)
		else:
			# Translators: Spoken when Keep Awake is turned on with no time limit.
			msg = _("Keep Awake on until you turn it off")
		return msg

	def _describeStatus(self) -> str:
		if not self._active:
			# Translators: Status report when Keep Awake is off.
			return _("Keep Awake is off. Press NVDA+Shift+K to turn it on.")
		now = time.monotonic()
		cfg = self._cfg
		parts = []
		if self._endTime is not None:
			# Translators: Status report. {duration} is e.g. "12 minutes 30 seconds".
			parts.append(_("Keep Awake on, {duration} left").format(duration=_formatDuration(self._endTime - now)))
		else:
			# Translators: Status report when there is no time limit.
			parts.append(_("Keep Awake on with no time limit"))
		if self._nextPressTime is not None:
			# Translators: Status report. {key} is the key name, {duration} e.g. "40 seconds".
			parts.append(_("next {key} in {duration}").format(
				key=_keyName(cfg["key"]),
				duration=_formatDuration(self._nextPressTime - now),
			))
		# Translators: Status report. {count} is how many keys were sent since Keep Awake was turned on.
		parts.append(ngettext("{count} key sent", "{count} keys sent", self._pressCount).format(
			count=self._pressCount,
		))
		return ", ".join(parts)

	# --- Scripts ---

	@script(
		# Translators: Description of a command in NVDA's Input gestures dialog.
		description=_("Turns Keep Awake on or off"),
		category=SCRIPT_CATEGORY,
		gesture="kb:NVDA+shift+k",
	)
	def script_toggleKeepAwake(self, gesture) -> None:
		if globalVars.appArgs.secure:
			return
		if self._active:
			self._stop(announce=True)
		else:
			self._start(announce=True)

	@script(
		# Translators: Description of a command in NVDA's Input gestures dialog.
		description=_("Reports whether Keep Awake is on, the time left and when the next key will be sent"),
		category=SCRIPT_CATEGORY,
	)
	def script_reportKeepAwakeStatus(self, gesture) -> None:
		if globalVars.appArgs.secure:
			return
		ui.message(self._describeStatus())

	@script(
		# Translators: Description of a command in NVDA's Input gestures dialog.
		description=_("Opens the Keep Awake settings"),
		category=SCRIPT_CATEGORY,
	)
	def script_openKeepAwakeSettings(self, gesture) -> None:
		if globalVars.appArgs.secure:
			return
		wx.CallAfter(gui.mainFrame.popupSettingsDialog, NVDASettingsDialog, KeepAwakeSettingsPanel)
