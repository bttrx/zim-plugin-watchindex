# Überwachen & Indexieren (`watchindex.py`)

[English](README.md) | **Deutsch**

Ein schlankes Plugin für [Zim Desktop Wiki](https://zim-wiki.org), das ausgewählte Wiki-Seiten auf externe Dateiänderungen überwacht und den Zim-Index automatisch im Hintergrund aktualisiert.

## Anwendungsfall

Zim lädt eine Seite automatisch von der Festplatte neu, wenn sie gerade im Editor geöffnet ist. Wird eine Seite jedoch extern geändert, während sie **nicht** geöffnet ist (beispielsweise durch ein Skript, ein Synchronisations-Tool oder eine mobile App), bleibt der Zim-Index – einschließlich **Aufgabenliste**, **Tags** und **Backlinks** – veraltet, bis die Seite manuell geöffnet oder der Index neu aufgebaut wird.

**Überwachen & Indexieren** überwacht konfigurierte Seiten über `Gio.FileMonitor` (`inotify`) und indexiert gezielt nur die geänderte Datei neu (`notebook.index.update_file`).

## Funktionen

* **Konfiguration pro Notizbuch:** Standardmäßig deaktiviert; für jedes Notizbuch individuell aktivierbar und konfigurierbar.
* **Inkrementelle Hintergrund-Indexierung:** Aktualisiert ausschließlich die geänderte Datei in Zims SQLite-Datenbank, ohne den gesamten Index neu aufzubauen.
* **Konfigurierbare Verzögerung (Debounce):** Verhindert unnötige Mehrfach-Indexierungen bei schnellen Schreibvorgängen in mehreren Schritten (Standard: `500 ms`).
* **Lebenszyklus-Erkennung:** Reagiert automatisch, wenn überwachte Seiten innerhalb von Zim neu angelegt, verschoben oder gelöscht werden, und zeigt pro Sitzung eine einmalige modale Warnung an, falls eine konfigurierte Seite nicht existiert.
* **Zweisprachige Oberfläche:** Unterstützt Deutsch und Englisch (Fallback) anhand der Systemsprache.

## Voraussetzungen

* **Betriebssystem:** Linux (`inotify` über GLib/GIO)
* **Zim Desktop Wiki:** Python-3- / GTK-3-Version (getestet mit Zim 0.77.x)

## Installation

1. Kopiere `watchindex.py` in dein lokales Zim-Plugin-Verzeichnis:
   ```bash
   mkdir -p ~/.local/share/zim/plugins
   cp watchindex.py ~/.local/share/zim/plugins/
   ```
2. Starte Zim neu (oder beende alle laufenden Zim-Instanzen im Hintergrund).
3. Öffne **Bearbeiten → Einstellungen → Plugins** und aktiviere **Überwachen & Indexieren**.

## Konfiguration

1. Öffne das gewünschte Notizbuch in Zim.
2. Gehe zu **Datei → Eigenschaften** und wähle in der Seitenleiste **Überwachen & Indexieren**.
3. Passe die Optionen an:
   * **Dateiüberwachung aktivieren:** Schaltet die Hintergrundüberwachung für dieses Notizbuch ein.
   * **Überwachte Seiten (kommagetrennt):** Seitennamen in Zims Doppelpunkt-Schreibweise (z. B. `Eingang, Projekte:Todo`).
   * **Verzögerung in ms:** Wartezeit nach einer Dateiänderung bis zur Neuindexierung (Bereich: `100`–`60000` ms, Standard: `500` ms).

## Änderungsprotokoll

Eine Übersicht aller wesentlichen Änderungen findest du in der Datei [CHANGELOG.de.md](CHANGELOG.de.md).

## Hinweis zur KI-Nutzung

Dieses Plugin und seine Dokumentation wurden mit Unterstützung eines KI-Sprachmodells (Google Gemini) für Code-Generierung, Fehlersuche und Übersetzung entwickelt. Der gesamte Code wurde manuell geprüft und getestet.

## Lizenz

Dieses Projekt steht unter der **GNU General Public License v2.0 oder neuer (GPLv2+)** – siehe die Datei [LICENSE](LICENSE) für Details.

