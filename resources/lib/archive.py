# -*- coding: utf-8 -*-
import os
import sys
import xbmc
import xbmcgui
import xbmcplugin
import xbmcaddon
import json
    
from datetime import date, datetime, timedelta
import time
from urllib.parse import parse_qsl, urlsplit

from resources.lib.utils import get_url, day_translation, day_translation_short
from resources.lib.channels import Channels 
from resources.lib.epg import get_channel_epg, epg_listitem, search_archive_epg
from resources.lib.program_artwork import ProgramArtwork
from resources.lib.station_logos import channel_logo
from resources.lib.archive_calendar import choose_archive_day

if len(sys.argv) > 1:
    _handle = int(sys.argv[1])


def add_download_menu(list_item, epg, addon):
    download_url = get_url(action = 'download_archive', id = epg['channel_id'],
                           start = epg['start'], stop = epg['stop'], title = epg['title'])
    list_item.addContextMenuItems([
        (addon.getLocalizedString(300221), 'RunPlugin({})'.format(download_url))
    ])


def list_archive(label):
    addon = xbmcaddon.Addon()    
    xbmcplugin.setPluginCategory(_handle, label)
    addon_path = addon.getAddonInfo('path')
    fanart = os.path.join(addon_path, 'resources', 'images', 'archive_fanart.jpg')
    channels = Channels()
    channels_list = channels.get_channels_list('channel_number')
    for number in sorted(channels_list.keys()):  
        if 'archive' not in channels_list[number] or channels_list[number]['archive'] == True or 'archive_days' not in channels_list[number] or channels_list[number]['archive_days'] != 0:
            if 'archive_days' not in channels_list[number]:
                channels_list[number]['archive_days'] = 7
            list_item = xbmcgui.ListItem(label=channels_list[number]['name'])
            logo = channel_logo(channels_list[number], addon)
            item_art = {'fanart': fanart}
            if logo:
                item_art.update({'icon': logo, 'thumb': logo})
            list_item.setArt(item_art)
            url = get_url(action='list_archive_days', id = channels_list[number]['id'], days = channels_list[number]['archive_days'], label = label + ' / ' + channels_list[number]['name'])  
            xbmcplugin.addDirectoryItem(_handle, url, list_item, True)
    xbmcplugin.endOfDirectory(_handle, cacheToDisc = False)


def search_archive(label, query = None):
    addon = xbmcaddon.Addon()
    addon_path = addon.getAddonInfo('path')
    fanart = os.path.join(addon_path, 'resources', 'images', 'search_fanart.jpg')
    search_icon = os.path.join(addon_path, 'resources', 'images', 'search.png')
    if query is None:
        keyboard = xbmc.Keyboard('', addon.getLocalizedString(300113))
        keyboard.doModal()
        if not keyboard.isConfirmed():
            xbmcplugin.endOfDirectory(_handle, succeeded = False, cacheToDisc = False)
            return
        query = keyboard.getText()
    query = query.strip()
    if not query:
        xbmcgui.Dialog().notification('Antik TV', addon.getLocalizedString(300220), xbmcgui.NOTIFICATION_ERROR, 5000)
        xbmcplugin.endOfDirectory(_handle, succeeded = False, cacheToDisc = False)
        return
    xbmcplugin.setPluginCategory(_handle, label + ' / ' + query)
    xbmcplugin.setContent(_handle, 'twshows')
    channels_list = Channels().get_channels_list('id')
    channels = {str(channel['id']) : channel for channel in channels_list.values()
                if 'archive' not in channel or channel['archive'] == True
                or 'archive_days' not in channel or channel['archive_days'] != 0}
    try:
        results = search_archive_epg(channels, query, time.time())
    except (ValueError, KeyError, TypeError) as error:
        xbmc.log('Antik TV > Archive search failed: ' + str(error), xbmc.LOGERROR)
        xbmcgui.Dialog().notification('Antik TV', addon.getLocalizedString(300219), xbmcgui.NOTIFICATION_ERROR, 5000)
        xbmcplugin.endOfDirectory(_handle, succeeded = False, cacheToDisc = False)
        return
    with ProgramArtwork(addon) as artwork:
        for epg in results:
            start = datetime.fromtimestamp(epg['startts'])
            end = datetime.fromtimestamp(epg['endts'])
            channel = channels[str(epg['channel_id'])]
            day_label = day_translation_short[start.strftime('%w')] + ' ' + start.strftime('%d.%m')
            time_range = start.strftime('%H:%M') + ' - ' + end.strftime('%H:%M')
            list_item = epg_listitem(xbmcgui.ListItem(label = epg['title']), epg, None)
            broadcast = '{} {}'.format(day_label, time_range)
            list_item.setLabel2(broadcast)
            list_item.setProperty('Antik.SearchBroadcast', broadcast)
            duration_seconds = epg['endts'] - epg['startts']
            if duration_seconds > 0:
                minutes = int(duration_seconds // 60)
                list_item.setProperty('Antik.SearchDuration', '{:02d}:{:02d}'.format(minutes // 60, minutes % 60))
            else:
                xbmc.log('Antik TV > Invalid archive EPG interval for channel ' + str(epg['channel_id']), xbmc.LOGWARNING)
            logo = channel_logo(channel, addon)
            antik_art = artwork.get(epg)
            item_art = {'icon': logo or search_icon}
            if logo:
                item_art['thumb'] = logo
            item_art.update(antik_art)
            if not item_art.get('thumb'):
                item_art['thumb'] = item_art.get('poster') or logo or search_icon
            if not item_art.get('fanart'):
                item_art['fanart'] = fanart
            list_item.setArt(item_art)
            list_item.setProperty('IsPlayable', 'true')
            list_item.setContentLookup(False)
            metadata = {'title' : epg['title'], 'description' : epg.get('description') or '',
                        'genres' : epg.get('genres') or [], 'art' : antik_art or {}}
            url = get_url(action = 'play_archive', id = epg['channel_id'], start = epg['start'],
                          stop = epg['stop'], metadata = json.dumps(metadata, ensure_ascii = False))
            add_download_menu(list_item, epg, addon)
            xbmcplugin.addDirectoryItem(_handle, url, list_item, False)
    xbmcplugin.endOfDirectory(_handle, cacheToDisc = False)

def archive_day_label(day, today):
    day_min = (today - day).days
    if day_min == 0:
        return 'Dnes'
    if day_min == 1:
        return 'Včera'
    return day_translation_short[day.strftime('%w')] + ' ' + day.strftime('%d.%m')


def same_directory(left, right):
    a, b = urlsplit(left), urlsplit(right)
    return (a.scheme, a.netloc, a.path.rstrip('/'), sorted(parse_qsl(a.query))) == (
        b.scheme, b.netloc, b.path.rstrip('/'), sorted(parse_qsl(b.query)))


def list_archive_days(id, label, days):
    addon = xbmcaddon.Addon()
    today = date.today()
    weekdays = [day_translation_short[str(day)] for day in (1, 2, 3, 4, 5, 6, 0)]
    media_window_id = xbmcgui.getCurrentWindowId()
    xbmcplugin.setPluginCategory(_handle, label)
    for day_min in range(int(days) + 1):
        day = today - timedelta(days=day_min)
        den_label = archive_day_label(day, today)
        item = xbmcgui.ListItem(label=den_label)
        url = get_url(action='list_program', id=id, day_min=day_min, label=label + ' / ' + den_label)
        xbmcplugin.addDirectoryItem(_handle, url, item, True)
    directory = get_url(action='list_archive_days', id=id, days=days, label=label)
    window = xbmcgui.Window(10000)
    property_key = 'Antik.ArchiveCalendar.' + str(id)
    try:
        initial_day = date.fromisoformat(window.getProperty(property_key))
    except ValueError:
        initial_day = None

    def wait_for_directory(expected, match=True, attempts=100):
        monitor = xbmc.Monitor()
        for _ in range(attempts):
            current = xbmc.getInfoLabel('Container.FolderPath')
            if current and same_directory(current, expected) == match:
                return True
            if monitor.waitForAbort(0.1):
                return False
        xbmc.log('Antik TV > Archive calendar navigation timed out', xbmc.LOGWARNING)
        xbmcgui.Dialog().notification('Antik TV', addon.getLocalizedString(300219),
                                      xbmcgui.NOTIFICATION_ERROR, 5000)
        return False

    def select_day(day):
        if not wait_for_directory(directory):
            return False
        window.setProperty(property_key, day.isoformat())
        current_day = date.today()
        day_min = (current_day - day).days
        den_label = archive_day_label(day, current_day)
        url = get_url(action='list_program', id=id, day_min=day_min, label=label + ' / ' + den_label)
        xbmc.executebuiltin('Container.Update({})'.format(url))
        return wait_for_directory(url, attempts=1800)

    def cancel():
        if not wait_for_directory(directory):
            return False
        xbmc.executebuiltin('Action(Back,{})'.format(media_window_id))
        return wait_for_directory(directory, match=False, attempts=1800)

    choose_archive_day(addon, label, today, days, weekdays, initial_day,
                       lambda: xbmcplugin.endOfDirectory(_handle, cacheToDisc=False),
                       select_day, cancel)

def list_program(id, day_min, label):
    addon = xbmcaddon.Addon()
    fanart = os.path.join(addon.getAddonInfo('path'), 'resources', 'images', 'archive_fanart.jpg')
    channel = Channels().get_channels_list('id').get(id)
    logo = channel_logo(channel, addon) if channel else None
    label = label.replace(addon.getLocalizedString(300112) + ' /','')
    xbmcplugin.setPluginCategory(_handle, label)
    xbmcplugin.setContent(_handle, 'twshows')
    today_date = datetime.today()
    selected_date = today_date.date() - timedelta(days = int(day_min))
    next_date = selected_date + timedelta(days = 1)
    from_ts = int(time.mktime(datetime(selected_date.year, selected_date.month, selected_date.day).timetuple()))
    if int(day_min) == 0:
        to_ts = int(time.mktime(datetime.now().timetuple()))
    else:
        to_ts = int(time.mktime(datetime(next_date.year, next_date.month, next_date.day).timetuple())) - 1
    epg = get_channel_epg(id, from_ts, to_ts)
    with ProgramArtwork(addon) as artwork:
        for key in sorted(epg.keys(), reverse = False):
            if int(epg[key]['endts']) > int(time.mktime(datetime.now().timetuple()))-60*60*24*(int(day_min) + 1) and int(epg[key]['endts']) < int(time.mktime(datetime.now().timetuple())):
                start_time = datetime.fromtimestamp(epg[key]['startts']).strftime('%H:%M')
                end_time = datetime.fromtimestamp(epg[key]['endts']).strftime('%H:%M')
                program_label = epg[key]['title'] + '   ' + start_time + ' - ' + end_time
                list_item = xbmcgui.ListItem(label = program_label)
                list_item = epg_listitem(list_item = list_item, epg = epg[key], logo = None)
                list_item.setProperty('Antik.ArchiveStart', start_time)
                list_item.setProperty('Antik.ArchiveTitle', epg[key]['title'])
                antik_art = artwork.get(epg[key])
                item_art = {'fanart': fanart}
                item_art.update(antik_art)
                if not item_art.get('thumb'):
                    thumb = item_art.get('poster') or logo
                    if thumb:
                        item_art['thumb'] = thumb
                if logo and not item_art.get('poster') and not item_art.get('icon'):
                    item_art['icon'] = logo
                if not item_art.get('fanart'):
                    item_art['fanart'] = fanart
                list_item.setArt(item_art)
                list_item.setProperty('IsPlayable', 'true')
                list_item.setContentLookup(False)
                url = get_url(action='play_archive', id = epg[key]['channel_id'], start = epg[key]['start'], stop = epg[key]['stop'])
                add_download_menu(list_item, epg[key], addon)
                xbmcplugin.addDirectoryItem(_handle, url, list_item, False)
    xbmcplugin.endOfDirectory(_handle, cacheToDisc = False)
