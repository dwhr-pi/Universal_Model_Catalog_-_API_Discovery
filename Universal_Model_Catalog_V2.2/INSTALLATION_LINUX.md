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

[GitHub-Repository](https://github.com/dwhr-pi/Universal_Model_Catalog_-_API_Discovery_V1)

```bash
cd ~
git clone https://github.com/dwhr-pi/Universal_Model_Catalog_-_API_Discovery_V1.git
cd ~/Universal_Model_Catalog_-_API_Discovery_V1
ls -lah
```

Der Standardbranch war bei der letzten Prüfung `master`. Bei einer vorhandenen Installation:

```bash
cd ~/Universal_Model_Catalog_-_API_Discovery_V1
git pull --ff-only origin master
```

## 3. Versionsstand prüfen

Bei der letzten Prüfung enthielt das Repository `.gitattributes`, `README.md` und `model_catalog.sh` in Version V1.1. `apply_config.py` fehlte. Jan.ai, FreeLLMs und die Auto-Konfiguration erfordern das V2.2-Paket. Dieser Befund wurde für diese Markdown-Fassung nicht erneut live überprüft.

```bash
ls -lah
grep 'UNIVERSAL MODEL CATALOG' model_catalog.sh
```

## 4. Skript starten

```bash
cd ~/Universal_Model_Catalog_-_API_Discovery_V1
chmod 700 model_catalog.sh
bash -n model_catalog.sh && ./model_catalog.sh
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
cd ~/Universal_Model_Catalog_-_API_Discovery_V1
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
cd ~/Universal_Model_Catalog_-_API_Discovery_V1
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
| I | Vorhandenen V4-Modellkatalog importieren |
| C | Automatische Konfigurationsvorschau |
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
cd ~/Universal_Model_Catalog_-_API_Discovery_V1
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

```bash
cd ~/Universal_Model_Catalog_-_API_Discovery_V1
git pull --ff-only origin master
chmod 700 model_catalog.sh
bash -n model_catalog.sh && ./model_catalog.sh
```

Die Modellkataloge bleiben außerhalb des Repositorys unter `~/ai-model-catalog/discovery/` erhalten.

## Prüfstatus und Einschränkungen

- Der letzte GitHub-Prüfstand war V1.1; V2.2 muss gegebenenfalls noch veröffentlicht werden.
- Diese Anleitung verändert das Repository nicht selbst.
- Die Installation und Konfigurationsübernahme auf dem Zielsystem wurden nicht live getestet.
- Jan.ai und FreeLLMs sind in V2.2 als Discovery-Erweiterungen vorgesehen; Jan selbst wird noch nicht automatisch konfiguriert.
- Die Aktualisierungsschritte wurden gegenüber der vorherigen Chat-Anleitung um Fehlerabbruch und ein temporäres Verzeichnis ergänzt.
