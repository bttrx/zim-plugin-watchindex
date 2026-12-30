# Watch & Index (`watchindex.py`)

**English** | [Deutsch](README.de.md)

A lightweight plugin for [Zim Desktop Wiki](https://zim-wiki.org) that watches selected wiki pages for external file modifications and automatically updates the Zim index in the background.

## Use Case

Zim automatically reloads a page from disk when it is currently open in the editor. However, if a page is modified externally while it is **not** open (for example by a script, a sync tool, or a mobile app), Zim's index—including the **Task List**, **tags**, and **backlinks**—remains outdated until you manually open the page or rebuild the index.

**Watch & Index** monitors configured pages via `Gio.FileMonitor` (`inotify`) and incrementally re-indexes only the modified file (`notebook.index.update_file`).

## Features

* **Per-notebook configuration:** Disabled by default; enable and configure watched pages individually for each notebook.
* **Incremental background indexing:** Updates only the changed file in Zim's SQLite index without triggering a full rebuild.
* **Configurable debounce delay:** Prevents redundant index updates during rapid multi-step file writes (default: `500 ms`).
* **Lifecycle awareness:** Automatically reacts when watched pages are created, moved, or deleted inside Zim, and displays a one-time modal warning per session if a configured page does not exist.
* **Bilingual UI:** Supports English (default/fallback) and German based on system locale.

## Requirements

* **Operating System:** Linux (`inotify` via GLib/GIO)
* **Zim Desktop Wiki:** Python 3 / GTK 3 version (tested with Zim 0.77.x)

## Installation

1. Copy `watchindex.py` into your local Zim plugins directory:
   ```bash
   mkdir -p ~/.local/share/zim/plugins
   cp watchindex.py ~/.local/share/zim/plugins/
   ```
2. Restart Zim (or close all Zim instances if running in the background).
3. Open **Edit → Preferences → Plugins** and enable **Watch & Index**.

## Configuration

1. Open the target notebook in Zim.
2. Go to **File → Properties** and select **Watch & Index** in the sidebar.
3. Configure the options:
   * **Enable file watching:** Activates background monitoring for this notebook.
   * **Watched pages (comma-separated):** Page names using Zim's colon syntax (e.g., `Inbox, Projects:Todo`).
   * **Delay in ms:** Debounce delay before re-indexing after a file change (range: `100`–`60000` ms, default: `500` ms).

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for a history of notable changes.

## AI Disclosure

This plugin and its documentation were developed with the assistance of an AI language model (Google Gemini) for code generation, debugging, and translation. All code was reviewed and tested manually.

## License

This project is licensed under the **GNU General Public License v2.0 or later (GPLv2+)** — see the [LICENSE](LICENSE) file for details.

