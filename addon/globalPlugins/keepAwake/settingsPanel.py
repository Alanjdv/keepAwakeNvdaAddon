# Keep Awake add-on for NVDA
# Copyright (C) 2026 alanjdv
# This file is covered by the GNU General Public License version 2 or later.
# See https://www.gnu.org/licenses/old-licenses/gpl-2.0.html for details.

"""The Keep Awake category in NVDA's Settings dialog."""

from collections.abc import Callable

import addonHandler
import config
import wx
from gui import guiHelper, nvdaControls
from gui.settingsDialogs import SettingsPanel

from .keys import (
	CONF_SECTION,
	DEFAULT_KEY,
	MAX_DURATION_MINUTES,
	MAX_INTERVAL_LIMIT,
	MIN_INTERVAL_LIMIT,
	getKeyLabels,
)

addonHandler.initTranslation()

#: Called after the user saves settings, so a running session picks them up. Set by the plugin.
onSettingsSaved: Callable[[], None] | None = None


class KeepAwakeSettingsPanel(SettingsPanel):
	# Translators: Title of the Keep Awake category in NVDA's Settings dialog.
	title = _("Keep Awake")

	def makeSettings(self, settingsSizer: wx.BoxSizer) -> None:
		cfg = config.conf[CONF_SECTION]
		helper = guiHelper.BoxSizerHelper(self, sizer=settingsSizer)

		# --- Interval group ---
		# Translators: Label of a group of settings for how often a key is sent.
		intervalSizer = wx.StaticBoxSizer(wx.VERTICAL, self, label=_("Time between key presses"))
		intervalBox = intervalSizer.GetStaticBox()
		intervalGroup = guiHelper.BoxSizerHelper(intervalBox, sizer=intervalSizer)
		helper.addItem(intervalGroup)

		self.minSpin = intervalGroup.addLabeledControl(
			# Translators: Label of a spin box. A random wait between minimum and maximum is used each time.
			_("Mi&nimum, in seconds:"),
			nvdaControls.SelectOnFocusSpinCtrl,
			min=MIN_INTERVAL_LIMIT,
			max=MAX_INTERVAL_LIMIT,
			initial=cfg["minInterval"],
		)
		self.maxSpin = intervalGroup.addLabeledControl(
			# Translators: Label of a spin box. A random wait between minimum and maximum is used each time.
			_("Ma&ximum, in seconds:"),
			nvdaControls.SelectOnFocusSpinCtrl,
			min=MIN_INTERVAL_LIMIT,
			max=MAX_INTERVAL_LIMIT,
			initial=cfg["maxInterval"],
		)
		# Keep minimum <= maximum while the user adjusts either one.
		self.minSpin.Bind(wx.EVT_SPINCTRL, self._onMinChanged)
		self.maxSpin.Bind(wx.EVT_SPINCTRL, self._onMaxChanged)

		# --- Key ---
		self._keyIds = [keyId for keyId, _label in getKeyLabels()]
		self.keyChoice = helper.addLabeledControl(
			# Translators: Label of a list of keys the add-on can send.
			_("&Key to send:"),
			wx.Choice,
			choices=[label for _keyId, label in getKeyLabels()],
		)
		try:
			keyIndex = self._keyIds.index(cfg["key"])
		except ValueError:
			keyIndex = self._keyIds.index(DEFAULT_KEY)
		self.keyChoice.SetSelection(keyIndex)

		# --- Duration ---
		self.durationSpin = helper.addLabeledControl(
			# Translators: Label of a spin box for how long Keep Awake stays on after it is turned on.
			_("&Duration in minutes (0 = until you turn it off):"),
			nvdaControls.SelectOnFocusSpinCtrl,
			min=0,
			max=MAX_DURATION_MINUTES,
			initial=cfg["durationMinutes"],
		)

		# --- Options ---
		self.beepCheckBox = helper.addItem(
			# Translators: Check box. Plays a short, quiet beep every time a key is sent.
			wx.CheckBox(self, label=_("&Beep each time a key is sent")),
		)
		self.beepCheckBox.SetValue(cfg["beepOnKeyPress"])

		self.autoStartCheckBox = helper.addItem(
			# Translators: Check box. Turns Keep Awake on automatically every time NVDA starts.
			wx.CheckBox(self, label=_("Turn on &automatically when NVDA starts")),
		)
		self.autoStartCheckBox.SetValue(cfg["autoStart"])

	def _onMinChanged(self, evt: wx.SpinEvent) -> None:
		if self.maxSpin.GetValue() < self.minSpin.GetValue():
			self.maxSpin.SetValue(self.minSpin.GetValue())
		evt.Skip()

	def _onMaxChanged(self, evt: wx.SpinEvent) -> None:
		if self.minSpin.GetValue() > self.maxSpin.GetValue():
			self.minSpin.SetValue(self.maxSpin.GetValue())
		evt.Skip()

	def onSave(self) -> None:
		cfg = config.conf[CONF_SECTION]
		# Values typed (rather than spun) skip the live check above, so order them here too.
		low, high = sorted((self.minSpin.GetValue(), self.maxSpin.GetValue()))
		cfg["minInterval"] = low
		cfg["maxInterval"] = high
		cfg["key"] = self._keyIds[max(0, self.keyChoice.GetSelection())]
		cfg["durationMinutes"] = self.durationSpin.GetValue()
		cfg["beepOnKeyPress"] = self.beepCheckBox.GetValue()
		cfg["autoStart"] = self.autoStartCheckBox.GetValue()
		if onSettingsSaved is not None:
			onSettingsSaved()
