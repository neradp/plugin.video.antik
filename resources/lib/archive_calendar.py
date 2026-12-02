import calendar
from datetime import timedelta
import os

import xbmc
import xbmcgui


class ArchiveCalendar(xbmcgui.WindowXMLDialog):
    def setup(self, addon, label, today, days, weekdays, initial_day, on_ready, on_select, on_cancel):
        self.today = today
        self.first_day = today - timedelta(days=int(days))
        self.initial_day = initial_day if initial_day and self.first_day <= initial_day <= today else today
        self.month = self.initial_day.replace(day=1)
        self.heading = label
        self.weekdays = weekdays
        self.on_ready = on_ready
        self.on_select = on_select
        self.on_cancel = on_cancel
        self.transitioning = False
        self.fanart = os.path.join(addon.getAddonInfo('path'), 'resources', 'images', 'archive_fanart.jpg')

    def onInit(self):
        self.getControl(100).setLabel(xbmc.getLocalizedString(3) + ' / ' + self.heading)
        self.getControl(102).setImage(self.fanart)
        self.month_label = xbmcgui.ControlLabel(485, 115, 310, 55, '', font='font32_title', alignment=2)
        self.addControl(self.month_label)
        self.previous = xbmcgui.ControlButton(55, 115, 110, 55, '<', font='font32_title', alignment=6)
        self.next = xbmcgui.ControlButton(1115, 115, 110, 55, '>', font='font32_title', alignment=6)
        self.addControls([self.previous, self.next])
        for column, weekday in enumerate(self.weekdays):
            self.addControl(xbmcgui.ControlLabel(55 + column * 172, 180, 138, 45,
                                                 weekday, font='font30_title', alignment=2))
        self.buttons = []
        for index in range(42):
            button = xbmcgui.ControlButton(55 + index % 7 * 172, 235 + index // 7 * 73,
                                           138, 62, '', font='font30_title', alignment=6,
                                           disabledColor='0xFF777777')
            self.buttons.append(button)
        self.addControls(self.buttons)
        self.show_month()
        self.on_ready()

    def show_month(self):
        self.month_label.setLabel(self.month.strftime('%m.%Y'))
        previous_day = self.month - timedelta(days=1)
        next_month = (self.month + timedelta(days=32)).replace(day=1)
        self.previous.setEnabled(previous_day >= self.first_day)
        self.next.setEnabled(next_month <= self.today)
        first_weekday, count = calendar.monthrange(self.month.year, self.month.month)
        self.button_dates = {}
        available = []
        for index, button in enumerate(self.buttons):
            day = index - first_weekday + 1
            visible = 1 <= day <= count
            button.setVisible(visible)
            if not visible:
                button.setEnabled(False)
                continue
            value = self.month.replace(day=day)
            enabled = self.first_day <= value <= self.today
            button.setLabel(str(day))
            button.setEnabled(enabled)
            if enabled:
                self.button_dates[button.getId()] = value
                available.append(button)

        for index, button in enumerate(available):
            up = available[index - 7] if index >= 7 else (
                self.previous if previous_day >= self.first_day else
                self.next if next_month <= self.today else button)
            down = available[index + 7] if index + 7 < len(available) else button
            button.setNavigation(up, down, available[max(0, index - 1)],
                                 available[min(len(available) - 1, index + 1)])
        self.previous.setNavigation(self.previous, available[0], self.previous,
                                    self.next if next_month <= self.today else self.previous)
        self.next.setNavigation(self.next, available[-1],
                                self.previous if previous_day >= self.first_day else self.next, self.next)
        initial = next((button for button in available
                        if self.button_dates[button.getId()] == self.initial_day), available[-1])
        self.initial_day = None
        self.setFocus(initial)

    def onClick(self, control_id):
        if self.transitioning:
            return
        if control_id == self.previous.getId() and self.month > self.first_day.replace(day=1):
            self.month = (self.month - timedelta(days=1)).replace(day=1)
            self.show_month()
        elif control_id == self.next.getId() and self.month < self.today.replace(day=1):
            self.month = (self.month + timedelta(days=32)).replace(day=1)
            self.show_month()
        elif control_id in self.button_dates:
            self.transitioning = True
            try:
                if self.on_select(self.button_dates[control_id]):
                    self.close()
            finally:
                self.transitioning = False

    def onAction(self, action):
        if action.getId() in (9, 10, 92) and not self.transitioning:
            self.transitioning = True
            try:
                if self.on_cancel():
                    self.close()
            finally:
                self.transitioning = False


def choose_archive_day(addon, label, today, days, weekdays, initial_day, on_ready, on_select, on_cancel):
    dialog = ArchiveCalendar('archive-calendar.xml', addon.getAddonInfo('path'), 'Default', '720p')
    dialog.setup(addon, label, today, days, weekdays, initial_day, on_ready, on_select, on_cancel)
    dialog.doModal()
