# Watch & Index (watchindex.py)
# Watches Zim wiki pages for external changes and updates the index.
# SPDX-FileCopyrightText: 2026 Robert Riebisch <rr@bttr-software.de>
# SPDX-License-Identifier: GPL-2.0-or-later

import locale
import logging
import sys
from gi.repository import Gio, GLib, Gtk
from zim.plugins import PluginClass
from zim.notebook import Path, NotebookExtension
from zim.gui.widgets import ErrorDialog

logger = logging.getLogger('zim.plugins.watchindex')

TRANSLATIONS = {
    'en': {
        'name': 'Watch & Index',
        'description': (
            'Watches selected files for external changes and updates the Zim index '
            'automatically in the background (Linux only). Must be enabled per '
            'notebook with watched page names configured in the notebook properties.'
        ),
        'dep_linux': 'Linux operating system',
        'prop_enabled': 'Enable file watching',
        'prop_watched_pages': 'Watched pages (comma-separated)',
        'prop_debounce_ms': 'Delay in ms',
        'err_title': 'Watch & Index: Invalid Page Names',
        'err_body': 'The following watched pages do not exist or are invalid:',
        'err_footer': (
            'This warning appears only once per page and session.\n'
            'Please check the notebook and/or the plugin configuration.'
        ),
    },
    'de': {
        'name': 'Überwachen & Indexieren',
        'description': (
            'Überwacht ausgewählte Dateien auf externe Änderungen und aktualisiert '
            'den Zim-Index automatisch im Hintergrund (nur für Linux). Muss je '
            'Notizbuch aktiviert und die Seitennamen in den Notizbuch-Eigenschaften '
            'festgelegt werden.'
        ),
        'dep_linux': 'Betriebssystem Linux',
        'prop_enabled': 'Dateiüberwachung aktivieren',
        'prop_watched_pages': 'Überwachte Seiten (kommagetrennt)',
        'prop_debounce_ms': 'Verzögerung in ms',
        'err_title': 'Überwachen & Indexieren: Ungültige Seitennamen',
        'err_body': 'Folgende überwachte Seiten existieren nicht oder sind ungültig:',
        'err_footer': (
            'Diese Warnung erscheint für jede Seite nur einmal pro Sitzung.\n'
            'Prüfen Sie das Notizbuch und/oder die Konfiguration der Erweiterung.'
        ),
    },
}


def _get_translator():
    # Determine UI language from system locale with English as fallback
    lang = locale.getlocale()[0] or ''
    lang_code = lang.split('_')[0].lower()
    strings = TRANSLATIONS.get(lang_code, TRANSLATIONS['en'])
    return lambda key: strings.get(key, TRANSLATIONS['en'][key])


_t = _get_translator()


class WatchIndexPlugin(PluginClass):

    plugin_info = {
        'name': _t('name'),
        'description': _t('description'),
        'author': 'Robert',
    }

    plugin_notebook_properties = (
        ('enabled', 'bool', _t('prop_enabled'), False),
        ('watched_pages', 'string', _t('prop_watched_pages'), ''),
        ('debounce_ms', 'int', _t('prop_debounce_ms'), 500, (100, 60000)),
    )

    @classmethod
    def check_dependencies(cls):
        # Gio.FileMonitor event behavior is tuned for Linux (inotify)
        is_linux = sys.platform.startswith('linux')
        return is_linux, [(_t('dep_linux'), is_linux, False)]

class WatchIndexNotebookExtension(NotebookExtension):

    def __init__(self, plugin, notebook):
        super().__init__(plugin, notebook)
        self._monitors = {}
        self._timeouts = {}
        self._dialog_pending = False
        self._last_config_snapshot = None
        self._warned_missing_pages = set()
        self._notebook_props = self.plugin.notebook_properties(self.notebook)
        self._setup_monitors(notify_user=True)

        # Listen to notebook property changes
        self.connectto(self._notebook_props, 'changed', self._on_config_changed)
        if hasattr(self.notebook, 'config') and self.notebook.config is not None:
            self.connectto(self.notebook.config, 'changed', self._on_config_changed)

        # Track page lifecycle inside Zim to react to deletions, moves, or creations
        self.connectto(self.notebook, 'deleted-page', self._on_page_removed_or_moved)
        self.connectto(self.notebook, 'moved-page', self._on_page_removed_or_moved)
        self.connectto(self.notebook, 'stored-page', self._on_page_stored)

    def _is_enabled(self):
        return bool(self._notebook_props.get('enabled'))

    def _get_watched_pages(self):
        if not self._is_enabled():
            return []
        raw = (self._notebook_props.get('watched_pages') or '').strip()
        return [p.strip() for p in raw.split(',') if p.strip()]

    def _get_debounce_ms(self):
        ms = self._notebook_props.get('debounce_ms')
        return int(ms) if ms is not None else 500

    def _on_config_changed(self, *args):
        # Ignore duplicate signals if relevant settings did not actually change
        snapshot = (
            self._is_enabled(),
            self._notebook_props.get('watched_pages'),
            self._get_debounce_ms(),
        )
        if snapshot == self._last_config_snapshot:
            return
        self._warned_missing_pages.clear()
        self._clear_monitors()
        self._setup_monitors(notify_user=True)

    def _on_page_removed_or_moved(self, notebook, *args):
        if not self._is_enabled():
            return
        # Re-evaluate monitors and warn once for any watched page that disappeared
        self._clear_monitors()
        self._setup_monitors(notify_user=True, only_unwarned=True)

    def _on_page_stored(self, notebook, page, *args):
        if not self._is_enabled() or not self._warned_missing_pages:
            return
        # Activate monitoring immediately if a previously missing watched page is created
        if page.name in self._warned_missing_pages:
            self._clear_monitors()
            self._setup_monitors(notify_user=False)

    def _setup_monitors(self, notify_user=False, only_unwarned=False):
        self._last_config_snapshot = (
            self._is_enabled(),
            self._notebook_props.get('watched_pages'),
            self._get_debounce_ms(),
        )
        invalid_pages = []

        for page_name in self._get_watched_pages():
            try:
                path = Path(page_name)
                page = self.notebook.get_page(path)
            except Exception as err:
                logger.warning('Invalid watched page name "%s": %s', page_name, err)
                if not only_unwarned or page_name not in self._warned_missing_pages:
                    invalid_pages.append(f'• {page_name}')
                    self._warned_missing_pages.add(page_name)
                continue

            # Zim returns a Page object even for non-existent pages; verify it exists on disk
            if not page.exists() or not hasattr(page, 'source_file') or page.source_file is None:
                logger.warning('Watched page "%s" does not exist', page_name)
                if not only_unwarned or page_name not in self._warned_missing_pages:
                    invalid_pages.append(f'• {page_name}')
                    self._warned_missing_pages.add(page_name)
                continue

            try:
                gfile = Gio.File.new_for_path(page.source_file.path)
                monitor = gfile.monitor_file(Gio.FileMonitorFlags.NONE, None)
                monitor.connect('changed', self._on_file_changed, page_name)
                self._monitors[page_name] = monitor
                self._warned_missing_pages.discard(page_name)
            except Exception as err:
                logger.warning('Failed to monitor page "%s": %s', page_name, err)
                if not only_unwarned or page_name not in self._warned_missing_pages:
                    invalid_pages.append(f'• {page_name}')
                    self._warned_missing_pages.add(page_name)

        # Schedule warning dialog via idle_add to avoid blocking signal handlers
        if notify_user and invalid_pages and not self._dialog_pending:
            self._dialog_pending = True
            GLib.idle_add(self._show_error_dialog, invalid_pages)

    def _get_parent_window(self):
        # Prefer any open modal/settings dialog so the warning stays stacked above it
        visible_windows = [w for w in Gtk.Window.list_toplevels() if w.get_visible()]
        for win in reversed(visible_windows):
            if isinstance(win, Gtk.Dialog):
                return win
        app = Gtk.Application.get_default()
        if app is not None:
            win = app.get_active_window()
            if win is not None:
                return win
        return visible_windows[0] if visible_windows else None

    def _show_error_dialog(self, invalid_pages):
        self._dialog_pending = False
        details = '\n'.join(invalid_pages)
        parent = self._get_parent_window()
        dialog = Gtk.MessageDialog(
            transient_for=parent,
            modal=True,
            message_type=Gtk.MessageType.WARNING,
            buttons=Gtk.ButtonsType.OK,
            text=_t('err_title'),
        )
        dialog.set_keep_above(True)
        dialog.format_secondary_text(
            f"{_t('err_body')}\n\n{details}\n\n{_t('err_footer')}"
        )
        dialog.run()
        dialog.destroy()
        return False

    def _on_file_changed(self, monitor, file, other_file, event_type, page_name):
        if event_type in (
            Gio.FileMonitorEvent.CHANGES_DONE_HINT,
            Gio.FileMonitorEvent.CREATED,
            Gio.FileMonitorEvent.MOVED_IN,
        ):
            # Debounce rapid write events before updating the SQLite index
            if page_name in self._timeouts:
                GLib.source_remove(self._timeouts[page_name])
            self._timeouts[page_name] = GLib.timeout_add(
                self._get_debounce_ms(), self._reindex_page, page_name
            )

    def _reindex_page(self, page_name):
        self._timeouts.pop(page_name, None)
        try:
            path = Path(page_name)
            page = self.notebook.get_page(path)
            # Incrementally update only this single file in Zim's index
            if hasattr(self.notebook.index, 'update_file') and page.source_file:
                self.notebook.index.update_file(page.source_file)
        except Exception as err:
            logger.warning('Failed to reindex watched page "%s": %s', page_name, err)

        return False

    def _clear_monitors(self):
        for timeout_id in self._timeouts.values():
            GLib.source_remove(timeout_id)
        self._timeouts.clear()

        for monitor in self._monitors.values():
            monitor.cancel()
        self._monitors.clear()

    def teardown(self):
        # Called automatically by Zim when the plugin is disabled or the notebook closes
        self._clear_monitors()

