# Änderungsprotokoll (Changelog)

[English](CHANGELOG.md) | **Deutsch**

Alle wesentlichen Änderungen an diesem Projekt werden in dieser Datei dokumentiert.

Das Format basiert auf [Keep a Changelog](https://keepachangelog.com),
und dieses Projekt nutzt eine datumsbasierte Versionierung (`JJJJ-MM-TT`).

## [Unveröffentlicht]

## [2026-12-30]

### Hinzugefügt
- Hintergrund-Dateiüberwachung für ausgewählte Zim-Wiki-Seiten über `Gio.FileMonitor` (`inotify` unter Linux).
- Inkrementelle Neuindexierung geänderter Dateien über `notebook.index.update_file()`.
- Konfiguration pro Notizbuch (`enabled`, kommagetrennte `watched_pages` und `debounce_ms`-Verzögerung).
- Automatische Lebenszyklus-Erkennung für neu angelegte, verschobene und gelöschte Seiten innerhalb von Zim.
- Sitzungsbezogener modaler Warn-Dialog bei ungültigen oder nicht existierenden überwachten Seitennamen.
- Prüfung der Betriebssystem-Abhängigkeit für Linux (`check_dependencies`).
- Zweisprachige Benutzeroberfläche (Deutsch und Englisch) anhand der Systemsprache.

