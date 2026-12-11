# Wuseltrupp – Puzzle-Spiel für Android

Ein eigenständiges Puzzle-Spiel im Stil der klassischen „Wuselmassen“-Spiele: Kleine Wusel laufen stur
geradeaus, und du verteilst Fähigkeiten an einzelne Wusel, damit genug von ihnen das Ziel-Häuschen erreichen.

## Installieren

`release/Wuseltrupp.apk` aufs Handy laden und öffnen (vorher „Installation aus unbekannten Quellen“ erlauben).
Android 7.0 oder neuer.

## Steuerung

- Fähigkeit unten antippen, dann einen Wusel antippen
- Wischen auf dem Spielfeld oder Tippen auf die Minikarte (oben rechts) verschiebt die Ansicht
- `−`/`+`: Wie schnell neue Wusel herauskommen
- ⏸ Pause, ⏩ dreifache Geschwindigkeit, ☢️ zweimal tippen = alle sprengen, ☰ Menü
- Zurück-Taste öffnet das Pausenmenü

## Fähigkeiten

| | Fähigkeit | Wirkung |
|---|---|---|
| 🧗 | Klettern | Klettert senkrechte Wände hoch (dauerhaft) |
| ☂️ | Schirm | Überlebt jeden Sturz (dauerhaft) |
| 💣 | Bombe | Explodiert nach 5 Sekunden und sprengt ein Loch |
| ✋ | Stopper | Bleibt stehen, andere drehen an ihm um |
| 🧱 | Bauen | Baut eine schräge Brücke aus 12 Steinen |
| ⛏️ | Tunnel | Gräbt sich waagerecht durch Erde |
| 🕳️ | Graben | Gräbt sich senkrecht nach unten |

Stahl lässt sich nicht zerstören. Stürze aus mehr als 50 Pixeln Höhe überlebt ein Wusel ohne Schirm nicht.

8 Level, der Fortschritt wird auf dem Gerät gespeichert.

## Aufbau

- `app/src/main/assets/index.html` – das komplette Spiel (HTML5 Canvas + JavaScript, ohne Abhängigkeiten).
  Läuft auch direkt im Browser.
- `app/src/main/java/.../MainActivity.java` – Vollbild-WebView, Querformat, Zurück-Taste, Pause im Hintergrund.

## Selbst bauen

```
./gradlew assembleDebug      # benötigt Android SDK (ANDROID_HOME oder local.properties)
```
Die APK liegt dann unter `app/build/outputs/apk/debug/app-debug.apk`.
