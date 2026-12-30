# Changelog

**English** | [Deutsch](CHANGELOG.de.md)

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com),
and this project uses date-based versioning (`YYYY-MM-DD`).

## [Unreleased]

## [2026-12-30]

### Added
- Background file monitoring for selected Zim wiki pages using `Gio.FileMonitor` (`inotify` on Linux).
- Incremental re-indexing of modified files via `notebook.index.update_file()`.
- Per-notebook configuration (`enabled`, comma-separated `watched_pages`, and `debounce_ms` delay).
- Automatic lifecycle tracking for created, moved, and deleted pages inside Zim.
- Session-scoped modal warning dialog for invalid or non-existent watched page names.
- Linux platform dependency check (`check_dependencies`).
- Bilingual user interface (English and German) based on system locale.

