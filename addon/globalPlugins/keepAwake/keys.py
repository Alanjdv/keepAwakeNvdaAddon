# Keep Awake add-on for NVDA
# Copyright (C) 2026 alanjdv
# This file is covered by the GNU General Public License version 2 or later.
# See https://www.gnu.org/licenses/old-licenses/gpl-2.0.html for details.

"""The keys the user can choose to send, and the add-on's configuration spec."""

import addonHandler

addonHandler.initTranslation()

CONF_SECTION = "keepAwake"

DEFAULT_KEY = "f15"

#: (config id, gesture names sent in order). Names are NVDA keyboard gesture names.
_KEY_GESTURES: dict[str, tuple[str, ...]] = {
	"f15": ("f15",),
	"f13": ("f13",),
	"f14": ("f14",),
	"f16": ("f16",),
	"shift": ("shift",),
	"control": ("control",),
	# Toggle keys are pressed twice so their on/off state ends up unchanged.
	"scrollLockTwice": ("scrolllock", "scrolllock"),
}


def getKeyLabels() -> list[tuple[str, str]]:
	"""(config id, translated label) pairs in display order.

	Built on demand so labels follow NVDA's current language.
	"""
	return [
		# Translators: A key the add-on can send. F15 exists on no normal keyboard,
		# so apps ignore it, but Windows still counts it as activity.
		("f15", _("F15 (recommended: ignored by almost every program)")),
		# Translators: A key the add-on can send.
		("f13", _("F13")),
		# Translators: A key the add-on can send.
		("f14", _("F14")),
		# Translators: A key the add-on can send.
		("f16", _("F16")),
		# Translators: A key the add-on can send.
		("shift", _("Shift")),
		# Translators: A key the add-on can send.
		("control", _("Control")),
		# Translators: A key the add-on can send. It is pressed twice so the Scroll Lock state does not change.
		("scrollLockTwice", _("Scroll Lock, pressed twice (state stays the same)")),
	]


def getGestureNames(keyId: str) -> tuple[str, ...]:
	"""Gesture names for a config id, falling back to the default for unknown ids."""
	return _KEY_GESTURES.get(keyId, _KEY_GESTURES[DEFAULT_KEY])


MIN_INTERVAL_LIMIT = 5
MAX_INTERVAL_LIMIT = 7200
MAX_DURATION_MINUTES = 1440

confspec = {
	"minInterval": f"integer(default=50, min={MIN_INTERVAL_LIMIT}, max={MAX_INTERVAL_LIMIT})",
	"maxInterval": f"integer(default=110, min={MIN_INTERVAL_LIMIT}, max={MAX_INTERVAL_LIMIT})",
	# Stored as a plain string (validated in code) so a removed key id never breaks the config.
	"key": f'string(default="{DEFAULT_KEY}")',
	"durationMinutes": f"integer(default=0, min=0, max={MAX_DURATION_MINUTES})",
	"beepOnKeyPress": "boolean(default=False)",
	"autoStart": "boolean(default=False)",
}
