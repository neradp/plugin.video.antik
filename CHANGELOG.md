# Changelog

## v0.0.5 - 2026-12-02

- Add a calendar for choosing archive days and optional Estuary archive timelines.
- Move archive search to the main menu, update its artwork and improve result details.
- Add live programme progress and optional Estuary progress bars.

## v0.0.4 - 2026-11-25

- Fix live playback on servers that require a Referer, including JOJ, by
  sending manifest headers through InputStream Adaptive.

## v0.0.3 - 2026-11-25

- Refresh main-menu icons and fanart with original artwork.
- Add archive-search icon and fanart fallback while preserving programme artwork.
- Keep plugin fanart available while navigating and use it when programme artwork is missing.
- Use the station logo for archive programmes without their own thumbnail.
- Replace Live TV and archive menu icons with original cinematic artwork.
- Add matching section fanart for Live TV and Archive while keeping the main-menu fanart.
- Simplify archive search to a film-strip magnifier icon.

## v0.0.2 - 2026-11-25

- Align with the original add-on version 1.2.0: add request timeouts and improve EPG parsing and scheduled generation.
- Write XMLTV programme times in UTC and guard channel-number changes against collisions.
- Save channel visibility after applying a group and add IPTV Merge integration.
- Retain the fork's FFmpegDirect playlist settings.

## v0.0.1 - 2026-11-24

- Initial release of the personal fork, based on the original add-on version 1.1.9 by waladir.
- Add archive search and remote access through Kodi JSON-RPC.
- Show programme artwork and station logos, including in IPTV exports.
- Support archive downloads with the optional `script.stream.saver` add-on.
- Estimate archive playback start and preserve Kodi resume and programme metadata.
