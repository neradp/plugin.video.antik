# -*- coding: utf-8 -*-
import os
import sys
import time
import xbmc
import xbmcgui
import xbmcplugin
import xbmcaddon

from resources.lib.channels import Channels 
from resources.lib.epg import get_live_epg, epg_listitem
from resources.lib.station_logos import channel_logo
from resources.lib.program_artwork import ProgramArtwork
from resources.lib.utils import get_url, get_kodi_version

if len(sys.argv) > 1:
    _handle = int(sys.argv[1])

def list_live(label):
    kodi_version = get_kodi_version()
    addon = xbmcaddon.Addon()
    fanart = os.path.join(addon.getAddonInfo('path'), 'resources', 'images', 'live_fanart.jpg')
    xbmcplugin.setPluginCategory(_handle, label)
    xbmcplugin.setContent(_handle, 'files')
    channels = Channels()
    channels_list = channels.get_channels_list('channel_number')
    epg = get_live_epg()
    with ProgramArtwork(addon) as artwork:
        for num in sorted(channels_list.keys()):
            logo = channel_logo(channels_list[num], addon)
            if channels_list[num]['id'] in epg:
                epg_item = epg[channels_list[num]['id']]
                list_item = xbmcgui.ListItem(label = epg_item['title'])
                list_item = epg_listitem(list_item = list_item, epg = epg_item, logo = None)
                start = epg_item['startts']
                end = epg_item['endts']
                if end > start:
                    progress = min(100, max(0, int((time.time() - start) * 100 / (end - start))))
                    list_item.setProperty('Antik.LiveProgress', str(progress))
                else:
                    xbmc.log('Antik TV > Invalid live EPG interval for channel ' + str(channels_list[num]['id']), xbmc.LOGWARNING)
                antik_art = artwork.get(epg_item)
                item_art = {'fanart': fanart}
                item_art.update(antik_art)
                if not item_art.get('fanart'):
                    item_art['fanart'] = fanart
            else:
                list_item = xbmcgui.ListItem(label = channels_list[num]['name'])
                item_art = {'fanart': fanart}
            if logo:
                item_art.update({'icon': logo, 'thumb': logo})
            list_item.setArt(item_art)
            if kodi_version >= 20:
                infotag = list_item.getVideoInfoTag()
                infotag.setMediaType('movie')
            else:
                list_item.setInfo('video', {'mediatype' : 'movie'})
            list_item.setOverlay(xbmcgui.ICON_OVERLAY_NONE)
            list_item.setContentLookup(False)
            list_item.setProperty('IsPlayable', 'true')
            url = get_url(action='play_live', id = channels_list[num]['id'], title = channels_list[num]['name'])
            xbmcplugin.addDirectoryItem(_handle, url, list_item, False)
    xbmcplugin.endOfDirectory(_handle, cacheToDisc = False)


