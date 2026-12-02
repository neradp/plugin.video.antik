import importlib.util
import sys
import types
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import MagicMock, patch


class Control:
    next_id = 1

    def __init__(self, *args, **kwargs):
        self.id = Control.next_id
        Control.next_id += 1
        self.enabled = True
        self.visible = True
        self.label = args[4]

    def getId(self):
        return self.id

    def setLabel(self, label):
        self.label = label

    def setImage(self, image):
        self.image = image

    def setEnabled(self, enabled):
        self.enabled = enabled

    def setVisible(self, visible):
        self.visible = visible

    def setNavigation(self, *controls):
        self.navigation = controls

class Window:
    def __init__(self, *args):
        self.controls = []
        self.xml_controls = {control_id: Control(0, 0, 0, 0, '')
                             for control_id in (100, 102)}

    def getControl(self, control_id):
        return self.xml_controls[control_id]

    def addControl(self, control):
        self.controls.append(control)

    def addControls(self, controls):
        self.controls.extend(controls)

    def doModal(self):
        self.onInit()
        self.onAction(types.SimpleNamespace(getId=lambda: 10))

    def setFocus(self, control):
        self.focus = control

    def close(self):
        self.closed = True


class ArchiveCalendarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        gui = types.SimpleNamespace(WindowXMLDialog=Window, ControlButton=Control,
                                    ControlLabel=Control, ControlImage=Control)
        xbmc = types.SimpleNamespace(getLocalizedString=lambda id: 'Videos')
        path = Path(__file__).resolve().parents[1] / 'resources' / 'lib' / 'archive_calendar.py'
        spec = importlib.util.spec_from_file_location('test_archive_calendar_module', path)
        cls.module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {'xbmcgui': gui, 'xbmc': xbmc}):
            spec.loader.exec_module(cls.module)

    def calendar(self, today, days):
        addon = MagicMock()
        addon.getAddonInfo.return_value = 'addon-path'
        addon.getLocalizedString.return_value = 'Cancel'
        dialog = self.module.ArchiveCalendar()
        dialog.setup(addon, 'Archive / One', today, days,
                     ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'], None,
                     MagicMock(), MagicMock(return_value=True), MagicMock(return_value=True))
        dialog.onInit()
        return dialog

    def test_xml_dialog_initializes_controls_before_selection(self):
        addon = MagicMock()
        addon.getAddonInfo.return_value = 'addon-path'
        result = self.module.choose_archive_day(
            addon, 'Archive / One', date(2026, 1, 5), 8,
            ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'], None,
            MagicMock(), MagicMock(), MagicMock(return_value=True))
        self.assertIsNone(result)

    def test_heading_and_directory_ready(self):
        dialog = self.calendar(date(2026, 1, 5), 8)
        self.assertEqual(dialog.getControl(100).label, 'Videos / Archive / One')
        dialog.on_ready.assert_called_once_with()

    def test_month_grid_bounds_and_navigation_across_year(self):
        dialog = self.calendar(date(2026, 1, 5), 8)
        self.assertEqual(dialog.month_label.label, '01.2026')
        self.assertEqual(list(dialog.button_dates.values()), [date(2026, 1, day) for day in range(1, 6)])
        self.assertTrue(dialog.previous.enabled)
        self.assertFalse(dialog.next.enabled)
        first_button = dialog.buttons[dialog.month.weekday()]
        self.assertIs(first_button.navigation[0], dialog.previous)
        dialog.onClick(dialog.buttons[dialog.month.weekday() + 5].getId())
        dialog.on_select.assert_not_called()
        dialog.onClick(dialog.previous.getId())
        self.assertEqual(dialog.month_label.label, '12.2025')
        self.assertEqual(list(dialog.button_dates.values()), [date(2025, 12, day) for day in range(28, 32)])
        self.assertFalse(dialog.previous.enabled)
        self.assertTrue(dialog.next.enabled)
        dialog.onClick(dialog.next.getId())
        self.assertEqual(dialog.month_label.label, '01.2026')
        dialog.onClick(dialog.previous.getId())
        dialog.onClick(dialog.buttons[dialog.month.weekday() + 30].getId())
        dialog.on_select.assert_called_once_with(date(2025, 12, 31))
        self.assertTrue(dialog.closed)

    def test_leap_day_and_cancel(self):
        dialog = self.calendar(date(2024, 3, 1), 2)
        dialog.onClick(dialog.previous.getId())
        self.assertEqual(list(dialog.button_dates.values()), [date(2024, 2, 28), date(2024, 2, 29)])
        dialog.onAction(types.SimpleNamespace(getId=lambda: 10))
        dialog.on_cancel.assert_called_once_with()
        self.assertTrue(dialog.closed)

    def test_only_today_is_selectable(self):
        dialog = self.calendar(date(2026, 2, 1), 0)
        self.assertEqual(list(dialog.button_dates.values()), [date(2026, 2, 1)])
        self.assertFalse(dialog.previous.enabled)
        self.assertFalse(dialog.next.enabled)
        self.assertIs(dialog.focus, dialog.buttons[dialog.month.weekday()])
        dialog.onAction(types.SimpleNamespace(getId=lambda: 10))
        dialog.on_cancel.assert_called_once_with()
        self.assertTrue(dialog.closed)

    def test_reopens_selected_date_and_ignores_expired_date(self):
        addon = MagicMock()
        for selected, expected in ((date(2025, 12, 31), date(2025, 12, 31)),
                                   (date(2025, 12, 1), date(2026, 1, 5))):
            dialog = self.module.ArchiveCalendar()
            dialog.setup(addon, 'Archive / One', date(2026, 1, 5), 8,
                         ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'], selected,
                         MagicMock(), MagicMock(), MagicMock())
            dialog.onInit()
            self.assertEqual(dialog.button_dates[dialog.focus.getId()], expected)

    def test_calendar_remains_visible_until_transition_succeeds(self):
        dialog = self.calendar(date(2026, 1, 5), 8)
        button = dialog.buttons[dialog.month.weekday() + 4]
        dialog.on_select.side_effect = lambda day: not hasattr(dialog, 'closed')
        dialog.onClick(button.getId())
        self.assertTrue(dialog.closed)
        dialog = self.calendar(date(2026, 1, 5), 8)
        dialog.on_select.return_value = False
        dialog.onClick(dialog.buttons[dialog.month.weekday() + 4].getId())
        self.assertFalse(hasattr(dialog, 'closed'))
