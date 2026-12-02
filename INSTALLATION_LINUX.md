# Universal Model Catalog & API Discovery V2.2

## Installations- und Bedienungsanleitung für Linux

Für Ubuntu, Debian, Raspberry Pi OS und Ubuntu unter WSL2. Docker ist nicht erforderlich.

## 1. Voraussetzungen

```bash
sudo apt update
sudo apt install -y git bash python3 python3-venv curl jq zip unzip ca-certificates
git --version
python3 --version
curl --version
jq --version
```

## 2. Repository klonen

[GitHub-Repository](https://github.com/dwhr-pi/Universal_Model_Catalog_-_API_Discovery)

```bash
cd ~
git clone https://github.com/dwhr-pi/Universal_Model_Catalog_-_API_Discovery.git
cd ~/Universal_Model_Catalog_-_API_Discovery
ls -lah
```

Bei einer vorhandenen Installation folge [Abschnitt 14](#14-zukünftige-updates)
im Hauptverzeichnis deines Git-Checkouts. Der Ordnername kann abweichen.
Falls `origin` dort noch auf die bisherige Repository-Adresse zeigt, stelle
ihn im vorhandenen Checkout um:

```bash
git remote set-url origin https://github.com/dwhr-pi/Universal_Model_Catalog_-_API_Discovery.git
```

## 3. Versionsstand prüfen

Der Hauptordner enthält den aktuellen Launcher. Die Versionsunterordner enthalten ältere Paketstände.

```bash
git status -sb
git log -1 --oneline
```

## 4. Skript starten

```bash
cd ~/Universal_Model_Catalog_-_API_Discovery
bash model_catalog.sh
```

Nicht mit `sudo` starten.

## 5. Anbieter und Hauptmenü V1.1

| Nr. | Anbieter |
|---:|---|
| 1 | openai |
| 2 | openrouter |
| 3 | requesty |
| 4 | requesty-eu |
| 5 | gemini |
| 6 | ollama-cloud |
| 7 | ollama-local |
| 8 | anthropic |
| 9 | mistral |
| 10 | groq |
| 11 | deepseek |
| 12 | xai |
| 13 | cerebras |
| 14 | together |
| 15 | fireworks |
| 16 | nvidia |
| 17 | lm-studio |
| 18 | vllm |
| 19 | litellm |
| 20 | llama-cpp |
| 21 | alibaba-beijing |
| 22 | alibaba-frankfurt |
| 23 | alibaba-virginia |
| 24 | alibaba-singapore |
| 25 | alibaba-hongkong |
| 26 | alibaba-tokyo |

| Auswahl | Funktion |
|---|---|
| A | Alle Anbieter |
| B | Alibaba-Regionen |
| L | Lokale Server |
| N | Neuer Anbieter |
| U | Anbieter-URLs und API-Key-Portale |
| E | Export |
| 0 | Ende |

## 6. Modellkataloge erfassen

Mit `U` die Anbieter-Websites und API-Key-Portale anzeigen. Mit `A` alle Anbieter nacheinander abfragen, mit `B` alle Alibaba-Regionen und mit `L` die lokalen Server. Alternativ die jeweilige Anbieternummer wählen.

Beispiel:

```text
openai
Website: https://openai.com
API-Key-Portal: https://platform.openai.com/api-keys
API Base URL: https://api.openai.com/v1
Abfragen? [j/N]: j
API-Key (leer nur bei optional):
```

Die Key-Eingabe bleibt unsichtbar. Enter bei der Abfrage überspringt den Anbieter. Lokale Modellserver müssen bereits laufen. Keine Schlüssel in GitHub oder im Chat veröffentlichen.

## 7. Ergebnisse überprüfen

```bash
cd ~/ai-model-catalog/discovery
ls -lah
for FILE in *.catalog.json; do
    [ -f "$FILE" ] || continue
    jq -r '"\(.provider.id): \(.model_count) Modelle"' "$FILE"
done
```

Modell-IDs anzeigen:

```bash
for FILE in *.catalog.json; do
    [ -f "$FILE" ] || continue
    echo "=== $FILE ==="
    jq -r '.data[].id' "$FILE" | sort
done
```

## 8. Auf V2.2 aktualisieren und veröffentlichen

Das zuvor bereitgestellte `Universal_Model_Catalog_V2.2.zip` herunterladen. Es enthält `model_catalog.sh`, `apply_config.py` und `README.md`. Bei WSL gegebenenfalls den Windows-Downloadpfad anstelle von `~/Downloads` verwenden.

```bash
cd ~/Universal_Model_Catalog_-_API_Discovery
```

Die folgenden Schritte in einer Subshell ausführen, damit bei Fehlern keine weiteren Schritte erfolgen. Vorhandene ungesicherte Änderungen vorher mit `git status` prüfen.

```bash
(
    set -e
    TMP=$(mktemp -d)
    trap 'rm -rf "$TMP"' EXIT
    unzip ~/Downloads/Universal_Model_Catalog_V2.2.zip -d "$TMP"
    for FILE in model_catalog.sh apply_config.py README.md; do
        SOURCE=$(find "$TMP" -type f -name "$FILE" -print -quit)
        test -n "$SOURCE" || { echo "FEHLER: $FILE fehlt"; exit 1; }
    done
    for FILE in model_catalog.sh apply_config.py README.md; do
        SOURCE=$(find "$TMP" -type f -name "$FILE" -print -quit)
        cp "$SOURCE" .
    done
    chmod 700 model_catalog.sh
    bash -n model_catalog.sh
    python3 -m py_compile apply_config.py
    git status
)
```

Nach erfolgreicher Prüfung und Kontrolle, dass keine privaten Zugangsdaten enthalten sind:

```bash
git add README.md model_catalog.sh apply_config.py
git commit -m "Update V2.2 - Jan.ai, FreeLLMs and Auto Configuration"
git push origin master
```

Für den Push ist GitHub-Authentifizierung erforderlich.

## 9. V2.2 starten

```bash
cd ~/Universal_Model_Catalog_-_API_Discovery
./model_catalog.sh
```

Zusätzliche vorkonfigurierte Zugänge (Nummern bei unveränderter Registrierung):

| Nr. | Anbieter |
|---:|---|
| 27 | jan |
| 28 | modelscope |
| 29 | siliconflow |
| 30 | zai |
| 31 | sambanova |
| 32 | llm7 |
| 33 | ovh-anonymous |
| 34 | opencode-zen |
| 35 | kilo |
| 36 | axforge |
| 37 | runcrate |
| 38 | huggingface |

Zusätzliche Menüpunkte:

| Auswahl | Funktion |
|---|---|
| P | Anbieterliste mit 25 Einträgen pro Seite, `W` weiter, `V` zurück, `0` Hauptmenü |
| I | Vorhandenen V4-Modellkatalog importieren |
| C | Konfigurationsvorschau in eigener Ansicht. Enter kehrt nach dem Ergebnis zum Hauptmenü zurück. |
| F | FreeLLMs-Quellen herunterladen |
| G | Free-API-Kandidaten abfragen |

## 10. Empfohlene Einrichtungsreihenfolge

- [ ] I – Vorhandenen V4-Katalog importieren, sofern vorhanden.
- [ ] F – FreeLLMs-Quellen herunterladen.
- [ ] U – API-Key-Portale anzeigen.
- [ ] G – Free-API-Kandidaten abfragen.
- [ ] A – Weitere Cloud-Anbieter erfassen.
- [ ] L – Lokale Modellserver inklusive Jan.ai erfassen.
- [ ] E – Gesamten Modellkatalog exportieren.
- [ ] C – Automatische Konfigurationsvorschau erzeugen.

## 11. Qwen Code konfigurieren

Im Menü `C` wählen. Sortierung: `a` nach Anbieter, `m` nach Modell, `k` nach Kosten. Zunächst nur die Vorschau erzeugen.

### Linux

```bash
cd ~/Universal_Model_Catalog_-_API_Discovery
python3 apply_config.py qwen ~/.qwen/settings.json
```

Nach Prüfung übernehmen:

```bash
python3 apply_config.py qwen ~/.qwen/settings.json --apply
```

### Windows über WSL

```bash
WINHOME=$(cmd.exe /c "echo %USERPROFILE%" 2>/dev/null | tr -d '\r')
QWEN_SETTINGS="$(wslpath "$WINHOME")/.qwen/settings.json"
python3 apply_config.py qwen "$QWEN_SETTINGS"
```

Nach Prüfung:

```bash
python3 apply_config.py qwen "$QWEN_SETTINGS" --apply
```

Die API-Key-Umgebungsvariablen müssen zusätzlich in Windows eingerichtet werden. WSL-Variablen stehen Windows-Anwendungen nicht automatisch zur Verfügung. Den tatsächlichen Konfigurationspfad der installierten Qwen-Version prüfen.

## 12. OpenClaw konfigurieren

Vorschau:

```bash
python3 apply_config.py openclaw ~/.openclaw/openclaw.json
```

Nach Prüfung übernehmen:

```bash
python3 apply_config.py openclaw ~/.openclaw/openclaw.json --apply
```

**Kostenschutz:** Nur geprüfte Modellrouten übernehmen. Die Kostenrichtlinie wird noch nicht technisch durchgesetzt. Nullpreis-Kandidaten und FreeLLMs-Einträge sind keine Garantie für kostenlose Inferenz. Keine kostenpflichtigen Inferenzaufrufe ohne ausdrückliche Zustimmung.

## 13. Modellkatalog exportieren

Im Hauptmenü `E` wählen. Anschließend:

```bash
ls -lh ~/ai-model-catalog/discovery/*.zip
```

Unter WSL den Windows Explorer öffnen:

```bash
explorer.exe "$(wslpath -w "$HOME/ai-model-catalog/discovery")"
```

Die neueste ZIP-Datei kann zur weiteren Auswertung hochgeladen werden. Vor dem Teilen auf vertrauliche Metadaten prüfen.

## 14. Zukünftige Updates

### Katalog-Tool manuell aktualisieren

Im Hauptmenü `T` wählen und mit `j` bestätigen. Nach erfolgreicher
Aktualisierung endet die laufende Sitzung. Starte das Tool erneut mit
`bash model_catalog.sh`, damit der neue Programmstand geladen wird.

Der gleiche Ablauf funktioniert im Hauptverzeichnis des Git-Checkouts direkt im Terminal:

```bash
cd ~/Universal_Model_Catalog_-_API_Discovery
bash model_catalog.sh --update && bash model_catalog.sh
```

Der Updater verwendet den eingerichteten Git-Upstream und erlaubt nur ein
Fast-Forward. Bei lokalen Inhaltsänderungen oder einer abweichenden Historie
bricht er ab. Nutze dann `git status -sb` und `git branch -vv`, um den Checkout
zu prüfen. Der Standard-Datenordner `~/ai-model-catalog/discovery/` liegt
außerhalb des Checkouts. Das Update liest keine Zugangsdaten aus dem Katalog
und startet keine API-Abfrage.

Für einen älteren Checkout, dessen Launcher `--update` noch nicht kennt,
nach Veröffentlichung der neuen Fassung einmal beim eingerichteten Upstream
aktualisieren. Bei bereits geänderten Dateien zuerst `git status -sb` prüfen.

```bash
git pull --ff-only
bash model_catalog.sh
```

### Ubuntu-Systemwerkzeuge aktualisieren

Die Werkzeuge aus Abschnitt 1 kannst du separat über die Ubuntu-Paketverwaltung
aktualisieren. `--only-upgrade` beschränkt den Befehl auf bereits installierte
Pakete aus dieser Liste.

```bash
sudo apt update
sudo apt install --only-upgrade git bash python3 python3-venv curl jq zip unzip ca-certificates
```

Separat installierte Anwendungen wie Ollama, Qwen Code oder OpenClaw
aktualisierst du über ihren jeweiligen Installationsweg. Wenn sie aus dem
übergeordneten KI-Setup stammen, folge der dortigen Anleitung für das jeweilige
Tool.

### Modellkatalog und Qwen-Export aktualisieren

Anbieterabfragen aktualisieren die gespeicherten Modelllisten. Wähle dafür
einen Anbieter unter `P` oder eine Gruppe über `A`, `B`, `L` oder `G`.

Den Qwen-Desktop-Export kannst du auf Ubuntu aus dem vorhandenen
Discovery-Ordner erzeugen, etwa für die spätere Verwendung unter Windows:

```bash
bash model_catalog.sh --export-qwen-desktop --output-dir "$HOME"
```

Für einen vorhandenen ZIP-Katalog ergänze `--catalog-zip /pfad/zum/katalog.zip`.
Der Export ruft die öffentliche OpenRouter-Modellliste ab und legt ein
JSON-Fragment im Ausgabeordner ab.

## Prüfstatus und Einschränkungen

- Diese Anleitung verändert das Repository nicht selbst.
- Die Installation und Konfigurationsübernahme auf dem Zielsystem wurden nicht live getestet.
- Jan.ai und FreeLLMs sind in V2.2 als Discovery-Erweiterungen vorgesehen; Jan selbst wird noch nicht automatisch konfiguriert.
- Die Aktualisierungsschritte wurden gegenüber der vorherigen Chat-Anleitung um Fehlerabbruch und ein temporäres Verzeichnis ergänzt.
