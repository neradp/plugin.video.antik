# Estuary list icons

This optional, local skin modification displays station logos in place of
watched-status icons in Antik TV's live listing and archive search results.
It also hides status icons in the programme list for an individual archive day.
The live listing was tested with Estuary on Kodi 22 for Windows; the archive
search extension still needs visual verification. This modification is not
part of the add-on installation.

Estuary's list views use `ListWatchedIconVar` for the small image beside each
item, rather than the item's icon. The following change gives the item icon
priority in the Antik live listing and archive search. It does not change
programme artwork or fanart. Other listings and the parent-folder item retain
Estuary's original behaviour. When the add-on supplies no icon, the original
rules apply; archive search uses its search icon if no station logo is found.

## Apply the modification

1. Close Kodi.
2. Find Estuary's `xml\Variables.xml`. For a standard Windows installation,
   this is `C:\Program Files\Kodi\addons\skin.estuary\xml\Variables.xml`.
   The location may differ for other installations.
3. Back up `Variables.xml` before editing. Editing under `Program Files`
   requires administrator permission.
4. Find `<variable name="ListWatchedIconVar">` and insert these lines immediately
   below it, before the existing `<value>` entries:

   ```xml
   <value condition="String.StartsWith(Container.FolderPath,plugin://plugin.video.antik/) + [String.Contains(Container.FolderPath,action=list_live) | String.Contains(Container.FolderPath,action=search_archive)] + !ListItem.IsParentFolder + !String.IsEmpty(ListItem.Art(icon))">$INFO[ListItem.Art(icon)]</value>
   <value condition="String.StartsWith(Container.FolderPath,plugin://plugin.video.antik/) + [String.Contains(Container.FolderPath,action=list_program) | String.Contains(Container.FolderPath,action=list_archive_days)]"></value>
   ```

5. Save the file, start Kodi and open **Antik TV > Live TV** or search the
   archive. The lists should show station logos beside programmes. The add-on
   must have a local logo or a configured Picons server for each channel.

If you previously applied a version of this modification, replace its existing
Antik entries with the two lines above instead of adding duplicates.

Kodi or skin updates may overwrite this modification, and future versions of
Estuary may use a different layout. If the icons revert after an update, check
the current skin file and reapply the line only if the variable is still
present and the line is missing.

## Archive timeline

The optional timeline patches for [List](estuary-archive-timeline.patch) and
[Wide List](estuary-archive-timeline-wide.patch) show an archive programme's
start time instead of the status icon, followed by its title without the time
range. They use the archive timeline properties supplied by this add-on. Other
views and skins retain the original title and time range.

The patches were prepared for Estuary 4.1.0. Close Kodi and back up
`View_50_List.xml` or `View_55_WideList.xml` before applying the corresponding
patch. In an administrator PowerShell, set `$patch` to the absolute path of
the desired patch, then run:

```powershell
cd "C:\Program Files\Kodi\addons\skin.estuary"
git -c core.autocrlf=false apply --check --ignore-space-change $patch
if ($LASTEXITCODE -eq 0) {
    git -c core.autocrlf=false apply --ignore-space-change $patch
}
```

If the check fails, do not apply the patch: the skin file has changed. Select
the corresponding view in the archive and restart Kodi to load the modified
skin.

## Search result broadcast times

Archive search supplies the programme title as the main label and the
weekday, date and broadcast time range as the secondary label. The optional
[Wide List search patch](estuary-search-results-wide.patch) displays compact,
single-line titles and station logos. The [search info bar patch](estuary-search-infobar.patch)
shows the selected programme's date, broadcast time and EPG duration in the
bottom-right media flags bar. Duration is calculated from EPG times and may
differ from the actual recording. Other listings keep their layouts; other
skins and views decide how to display the secondary label.

The patches target Estuary 4.1.0 and can be combined with the archive timeline
and live progress patches. Back up `View_55_WideList.xml` and `Includes.xml`,
then apply the patches with the checked commands above and restart Kodi.
Select Wide List for the compact search results. The info bar follows Estuary's
media flag visibility setting and is hidden when media flags are disabled.
If the earlier two-line search patch is installed, reverse that version first.

## Live programme progress

The add-on displays live programme titles without their start and end times.
The optional progress patches for [List](estuary-live-progress-list.patch) and
[Wide List](estuary-live-progress-wide.patch) add a bar on the right.
The [Icon Wall patch](estuary-live-progress-icons.patch) adds a thin bar close to
the bottom of each live programme tile, including the selected tile. The bars use the
current programme's EPG times. Without EPG or with an invalid time interval,
the bar is hidden. Progress is calculated when the list is loaded; reopen or
refresh it to update the bar and programme information. It does not update
continuously like Kodi's PVR TV view.

These patches target Estuary 4.1.0 and can be used alongside the archive
timeline patches. Close Kodi and back up the corresponding skin XML file, then
apply each desired patch with the same checked commands shown above. Select
List, Wide List or Icon Wall in live TV and restart Kodi. Other views and skins display
the title without the bar. Skin updates can overwrite the modification.

## Remove the modification

Close Kodi and remove the two added `<value>` lines, or restore your backup if it
matches the currently installed Estuary version. Then restart Kodi. Do not
restore an old backup over a newer skin version, as it may undo update changes.
