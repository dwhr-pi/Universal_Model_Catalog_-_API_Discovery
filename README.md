# Universal Model Catalog & API Discovery V2.2

Universelles, erweiterbares Modellkatalog- und API-Discovery-Tool für lokale KI-Server, Cloud-Anbieter und API-Gateways.

**Status:** V1.1 · Bash und Python 3 · Ohne Docker · Keine externen Python-Pakete · Keine Inferenzaufrufe

## 1. Zielsetzung

Das Tool erfasst aktuelle Modelllisten und API-Metadaten für das [OpenClaw AI Infrastructure Ultimate Setup](https://github.com/dwhr-pi/OpenClaw-AI_Infrastructure-_Ultimate_Setup/). Es soll eine gemeinsame Datengrundlage für OpenClaw, Qwen Code, Codex- und Claude-Code-Nachbauten sowie Niki-mein_Jarvis schaffen.

Modellangebote werden pro Anbieter und Region erfasst. Identische Modell-IDs bei verschiedenen Anbietern bleiben getrennt. Ein Modelllistenzugriff beweist weder Inferenzberechtigung noch kostenlose Nutzung.

## 2. Funktionsumfang

- 27 vorkonfigurierte API-Zugänge, darunter sechs Alibaba-Regionen.
- Interaktives Menü für Einzel- und Gruppenabfragen.
- Fünf API-Adapter und fünf Authentifizierungsarten.
- Erweiterbare Anbieterregistrierung ohne Quellcodeänderung.
- Speicherung vollständiger JSON-Antworten und Modellmetadaten.
- Pagination für Alibaba, Gemini und Anthropic.
- Erkennung fehlender und doppelter Modell-IDs innerhalb einer Abfrage.
- Zusammengeführter Discovery-Katalog und ZIP-Export.
- Getrenntes Arbeitsverzeichnis; bestehende ältere Modellkataloge bleiben unverändert.

## 3. Voraussetzungen

Linux (Ubuntu, Debian, Raspberry Pi OS) oder WSL unter Windows, Bash, Python 3, Netzwerkzugang und ein interaktives Terminal mit `/dev/tty`. Für geschützte APIs werden gültige API-Schlüssel benötigt. Lokale Modellserver müssen bereits laufen. Docker ist nicht erforderlich.

```bash
sudo apt update
sudo apt install -y bash python3
```

Optional für die manuelle Auswertung: `sudo apt install -y jq unzip`.

## 4. Installation

Die Datei `model_catalog.sh` herunterladen oder aus dem Repository übernehmen.

```bash
mkdir -p ~/ai-model-catalog/scripts
cp model_catalog.sh ~/ai-model-catalog/scripts/
cd ~/ai-model-catalog/scripts
chmod 700 model_catalog.sh
bash -n model_catalog.sh
./model_catalog.sh
```

### Windows / WSL

Wenn die Datei im Windows-Downloadordner liegt:

```bash
mkdir -p ~/ai-model-catalog/scripts
WINHOME=$(cmd.exe /c 'echo %USERPROFILE%' 2>/dev/null | tr -d '\r')
cp "$(wslpath "$WINHOME")/Downloads/model_catalog.sh" ~/ai-model-catalog/scripts/
cd ~/ai-model-catalog/scripts
chmod 700 model_catalog.sh
./model_catalog.sh
```

Bei einem abweichenden Downloadordner den Pfad entsprechend anpassen.

## 5. Bedienung

Baidu, Yandex, der JSON-Katalogexport und die Ausgabeprüfung sind in der
[Anleitung zu Discovery und Integrität](docs/BAIDU_YANDEX_INTEGRITY.md) beschrieben.

```text
=== UNIVERSAL MODEL CATALOG V2.2 ===
Anbieter
  P) Anbieterliste   A) Alle Anbieter   B) Alibaba   L) Lokale Server
  N) Neuer Anbieter  U) Anbieter-URLs

Katalog und Konfiguration
  E) Export   I) V4 importieren   C) Konfigurationsvorschau
  F) FreeLLMs-Quellen   G) Free-API-Kandidaten

  T) Tool aktualisieren   0) Ende
```

| Auswahl | Funktion |
|---|---|
| Nummer | Einzelnen Anbieter abfragen |
| P | Anbieterliste öffnen, mit W und V blättern und mit 0 zurückkehren |
| A | Alle registrierten Anbieter nacheinander anbieten |
| B | Anbieter mit ID-Präfix `alibaba-` abfragen |
| L | Anbieter mit Base URL beginnend mit `http://127.0.0.1` abfragen |
| N | Neuen Anbieter registrieren |
| U | Websites, API-Key-Portale und API Base URLs anzeigen |
| E | Katalog zusammenführen und ZIP exportieren |
| C | Konfigurationsvorschau öffnen. Das Ergebnis bleibt bis Enter sichtbar. |
| T | Katalog-Tool manuell per Git aktualisieren und anschließend neu starten. |
| 0 | Beenden |

Jede Abfrage muss mit `j` bestätigt werden. Die Schlüsseleingabe erfolgt verdeckt. Bei optionaler Authentifizierung darf der Schlüssel leer bleiben; bei erforderlicher Authentifizierung überspringt eine leere Eingabe den Anbieter. Das Menü erscheint anschließend erneut. Nummern können sich durch manuelle Änderungen der Registry ändern.

## 6. Vorkonfigurierte API-Zugänge

### Cloud-Anbieter

| ID | Base URL | Modelllistenpfad | Auth |
|---|---|---|---|
| `openai` | `https://api.openai.com/v1` | `/models` | `bearer` |
| `openrouter` | `https://openrouter.ai/api/v1` | `/models` | `optional` |
| `requesty` | `https://router.requesty.ai/v1` | `/models` | `bearer` |
| `requesty-eu` | `https://router.eu.requesty.ai/v1` | `/models` | `bearer` |
| `gemini` | `https://generativelanguage.googleapis.com/v1beta` | `/models` | `google` |
| `ollama-cloud` | `https://ollama.com` | `/api/tags` | `bearer` |
| `anthropic` | `https://api.anthropic.com/v1` | `/models` | `anthropic` |
| `mistral` | `https://api.mistral.ai/v1` | `/models` | `bearer` |
| `groq` | `https://api.groq.com/openai/v1` | `/models` | `bearer` |
| `deepseek` | `https://api.deepseek.com/v1` | `/models` | `bearer` |
| `xai` | `https://api.x.ai/v1` | `/models` | `bearer` |
| `cerebras` | `https://api.cerebras.ai/v1` | `/models` | `bearer` |
| `together` | `https://api.together.xyz/v1` | `/models` | `bearer` |
| `fireworks` | `https://api.fireworks.ai/inference/v1` | `/models` | `bearer` |
| `nvidia` | `https://integrate.api.nvidia.com/v1` | `/models` | `bearer` |

### Lokale Modellserver und Gateways

| ID | Base URL | Modelllistenpfad | Auth |
|---|---|---|---|
| `ollama-local` | `http://127.0.0.1:11434` | `/api/tags` | `none` |
| `lm-studio` | `http://127.0.0.1:1234/v1` | `/models` | `optional` |
| `vllm` | `http://127.0.0.1:8000/v1` | `/models` | `optional` |
| `litellm` | `http://127.0.0.1:4000/v1` | `/models` | `optional` |
| `jan` | `http://127.0.0.1:1337/v1` | `/models` | `optional` |
| `llama-cpp` | `http://127.0.0.1:8080/v1` | `/models` | `optional` |

Die Ports sind Vorgaben und können an die lokale Installation angepasst werden.

### Alibaba Cloud – sechs regionale Workspaces

| Region | Region-ID | Native Discovery Base URL |
|---|---|---|
| alibaba-beijing | `cn-beijing` | `https://ws-gvnk3ghsa18nkr18.cn-beijing.maas.aliyuncs.com/api/v1` |
| alibaba-frankfurt | `eu-central-1` | `https://ws-sebyo8d7xi4qbf5l.eu-central-1.maas.aliyuncs.com/api/v1` |
| alibaba-virginia | `us-east-1` | `https://ws-1koq7vg18btzcgyk.us-east-1.maas.aliyuncs.com/api/v1` |
| alibaba-singapore | `ap-southeast-1` | `https://ws-yjxmh4v5krqm6zxi.ap-southeast-1.maas.aliyuncs.com/api/v1` |
| alibaba-hongkong | `cn-hongkong` | `https://ws-wnq6iia2neqg0hie.cn-hongkong.maas.aliyuncs.com/api/v1` |
| alibaba-tokyo | `ap-northeast-1` | `https://ws-p40vvwki5qogthqc.ap-northeast-1.maas.aliyuncs.com/api/v1` |

Alle Alibaba-Einträge verwenden `/models` und Bearer-Authentifizierung. Die OpenAI-kompatible Inferenzadresse wird zusätzlich als `inference_base_url` gespeichert (Suffix `/compatible-mode/v1` statt `/api/v1`). Anthropic-kompatible Alibaba-Adressen mit `/apps/anthropic` werden in V1 nicht separat gespeichert oder getestet.

**Hinweis:** Die Workspace-Adressen sind installationsspezifisch. Bei einer öffentlichen Veröffentlichung sollten eigene Workspace-IDs durch Platzhalter ersetzt werden. API-Schlüssel gehören niemals in das Repository.

### 6.1 Websites und API-Key-Portale

Die Links werden vor jeder Abfrage und über Menüpunkt `U` angezeigt. Sie sind reine Informationsfelder (`website_url`, `api_key_url`, `api_key_note`) und werden niemals als Ziel für Modellabfragen oder Schlüsselübertragungen verwendet. Das Skript öffnet keine Browserfenster automatisch. Bei lokalen Servern gibt es kein allgemeines Schlüsselportal. Bei xAI, Cerebras und NVIDIA führt der Link zur Konsole bzw. Modellauswahl; dort den angegebenen Menüpunkt wählen.

| Anbieter-ID | Website | API-Key-Portal / Konfiguration |
|---|---|---|
| `openai` | [Website](https://openai.com) | [API-Key-Portal](https://platform.openai.com/api-keys) |
| `openrouter` | [Website](https://openrouter.ai) | [API-Key-Portal](https://openrouter.ai/keys) |
| `requesty` | [Website](https://www.requesty.ai) | [API-Key-Portal](https://app.requesty.ai/api-keys) |
| `requesty-eu` | [Website](https://www.requesty.ai) | [API-Key-Portal](https://app.requesty.ai/api-keys) |
| `gemini` | [Website](https://ai.google.dev) | [API-Key-Portal](https://aistudio.google.com/apikey) |
| `ollama-cloud` | [Website](https://ollama.com) | [API-Key-Portal](https://ollama.com/settings/keys) |
| `ollama-local` | [Website](https://ollama.com) | Lokal / kein zentrales Portal – Kein API-Key erforderlich |
| `anthropic` | [Website](https://www.anthropic.com) | [API-Key-Portal](https://console.anthropic.com/settings/keys) |
| `mistral` | [Website](https://mistral.ai) | [API-Key-Portal](https://console.mistral.ai/api-keys) |
| `groq` | [Website](https://groq.com) | [API-Key-Portal](https://console.groq.com/keys) |
| `deepseek` | [Website](https://www.deepseek.com) | [API-Key-Portal](https://platform.deepseek.com/api_keys) |
| `xai` | [Website](https://x.ai) | [API-Key-Portal](https://console.x.ai) – Konsole: Team → API Keys |
| `cerebras` | [Website](https://www.cerebras.ai) | [API-Key-Portal](https://cloud.cerebras.ai/platform) – Plattform: API Keys |
| `together` | [Website](https://www.together.ai) | [API-Key-Portal](https://api.together.ai/settings/api-keys) |
| `fireworks` | [Website](https://fireworks.ai) | [API-Key-Portal](https://fireworks.ai/account/api-keys) |
| `nvidia` | [Website](https://build.nvidia.com) | [API-Key-Portal](https://build.nvidia.com) – Modell wählen → Get API Key |
| `lm-studio` | [Website](https://lmstudio.ai) | Lokal / kein zentrales Portal – Schlüssel lokal bzw. durch Administrator konfigurieren; kein zentrales Key-Portal |
| `vllm` | [Website](https://github.com/vllm-project/vllm) | Lokal / kein zentrales Portal – Schlüssel lokal bzw. durch Administrator konfigurieren; kein zentrales Key-Portal |
| `litellm` | [Website](https://github.com/BerriAI/litellm) | Lokal / kein zentrales Portal – Schlüssel lokal bzw. durch Administrator konfigurieren; kein zentrales Key-Portal |
| `jan` | [Website](https://jan.ai/) · [GitHub](https://github.com/janhq/jan) | Local API Server in Jan; kein zentrales Key-Portal |
| `llama-cpp` | [Website](https://github.com/ggml-org/llama.cpp) | Lokal / kein zentrales Portal – Schlüssel lokal bzw. durch Administrator konfigurieren; kein zentrales Key-Portal |
| `alibaba-beijing` | [Website](https://www.alibabacloud.com/product/modelstudio) | [API-Key-Portal](https://modelstudio.console.alibabacloud.com/cn-beijing/model/settings/api-key) – Passenden Workspace und Region wählen |
| `alibaba-frankfurt` | [Website](https://www.alibabacloud.com/product/modelstudio) | [API-Key-Portal](https://modelstudio.console.alibabacloud.com/eu-central-1/model/settings/api-key) – Passenden Workspace und Region wählen |
| `alibaba-virginia` | [Website](https://www.alibabacloud.com/product/modelstudio) | [API-Key-Portal](https://modelstudio.console.alibabacloud.com/us-east-1/model/settings/api-key) – Passenden Workspace und Region wählen |
| `alibaba-singapore` | [Website](https://www.alibabacloud.com/product/modelstudio) | [API-Key-Portal](https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/settings/api-key) – Passenden Workspace und Region wählen |
| `alibaba-hongkong` | [Website](https://www.alibabacloud.com/product/modelstudio) | [API-Key-Portal](https://modelstudio.console.alibabacloud.com/cn-hongkong/model/settings/api-key) – Passenden Workspace und Region wählen |
| `alibaba-tokyo` | [Website](https://www.alibabacloud.com/product/modelstudio) | [API-Key-Portal](https://modelstudio.console.alibabacloud.com/ap-northeast-1/model/settings/api-key) – Passenden Workspace und Region wählen |

Quellen für die regionalen Alibaba-Portale: [Offizielle Regionsübersicht](https://www.alibabacloud.com/help/en/model-studio/regions/). [Requesty-Dokumentation](https://docs.requesty.ai/). Die übrigen Portalpfade sind bekannte Einstiegspunkte, nicht einzeln live verifiziert; Anmeldung, Weiterleitungen oder Änderungen durch Anbieter sind möglich. Stand: 02.12.2026.

## 7. API-Adapter und Authentifizierung

| Adapter | Antwortfeld | Pagination | Modell-ID |
|---|---|---|---|
| `openai` | `data` | Einzelseite | `id` |
| `gemini` | `models` | `nextPageToken` | `name` |
| `alibaba` | `output.models` | `page_no`, `page_size=20` | `model` |
| `ollama` | `models` | Einzelseite | `model` oder `name` |
| `anthropic` | `data` | `has_more`, `last_id`, `after_id` | `id` |

Die ID-Ermittlung verwendet allgemein `id`, danach `model`, danach `name`. Native IDs werden nicht umgeschrieben. Die maximale Seitenanzahl beträgt 1.000, das Netzwerk-Timeout pro Anfrage 60 Sekunden. Nicht unterstützte Pagination wird bei erkannten Fortsetzungsfeldern abgebrochen.

| Auth | HTTP-Header |
|---|---|
| `bearer` | `Authorization: Bearer …` |
| `google` | `x-goog-api-key` |
| `anthropic` | `x-api-key`, `anthropic-version: 2023-06-01` |
| `optional` | Bearer-Header nur bei Schlüsseleingabe |
| `none` | Kein API-Key |

## 8. Eigene Anbieter hinzufügen

Im Menü `N` wählen. Beispiel für einen lokalen OpenAI-kompatiblen Server:

```text
Eindeutiger Anbietername: mein-ki-server
API Base URL (ohne Schlüssel): http://127.0.0.1:9000/v1
Modelllistenpfad [/models]: /models
Adapter: openai
Auth: optional
Website (optional):
API-Key-Portal (optional, niemals den Key eingeben):
```

Die Registrierung wird in `providers.json` gespeichert. Erlaubte IDs enthalten Buchstaben, Ziffern, Bindestriche und Unterstriche. Die Base URL darf keine Zugangsdaten, Query-Parameter oder Fragmente enthalten. Externe HTTP-Adressen werden bei der Abfrage abgelehnt; HTTPS ist erforderlich, außer bei Loopback-Adressen.

### Anbieter manuell bearbeiten

```bash
cd ~/ai-model-catalog/discovery
cp providers.json providers.json.bak
nano providers.json
python3 -m json.tool providers.json >/dev/null
```

Das Skript anschließend neu starten. Beispiel eines Registry-Eintrags (innerhalb des JSON-Arrays):

```json
{
  "id": "mein-ki-server",
  "base_url": "http://127.0.0.1:9000/v1",
  "path": "/models",
  "adapter": "openai",
  "auth": "optional",
  "website_url": null,
  "api_key_url": null
}
```

Die Standardregistrierung wird nur erstellt, wenn `providers.json` noch nicht existiert. V1.1 ergänzt fehlende Link-Felder bestehender Standardanbieter automatisch, ohne vorhandene Werte oder eigene Anbieter zu überschreiben. Neue Standardanbieter werden weiterhin nicht automatisch registriert.

## 9. Verzeichnisstruktur

```text
~/ai-model-catalog/
├── scripts/
│   └── model_catalog.sh
├── alibaba/                      # bestehende Kataloge
├── openai/                       # bestehende Kataloge
├── openrouter/
├── requesty/
├── gemini/
├── ollama-cloud/
└── discovery/
    ├── providers.json
    ├── openai.catalog.json
    ├── openrouter.catalog.json
    ├── alibaba-beijing.catalog.json
    ├── ...
    ├── last_run.json
    ├── unified_discovery.json
    └── model-catalog-export-YYYYMMDD-HHMMSS.zip
```

Alternatives Arbeitsverzeichnis:

```bash
MODEL_CATALOG_DIR="$HOME/mein-modellkatalog" ./model_catalog.sh
```

## 10. Datenformat und Modellfähigkeiten

Jeder Anbieter-Katalog enthält `provider`, `fetched_at` (UTC), `model_count`, `inference_tested`, `free_access_verified`, `data` und `raw_pages`. `data` enthält je Modell `id` und unveränderte `metadata`. `raw_pages` enthält die vollständigen JSON-Antworten.

Je nach API können die Metadaten Preise, Kontextfenster, Eingabe- und Ausgabelimits, Thinking, Function Calling, Vision, Audio, Video, Embeddings, Modellversionen, Lizenzen und Open Weights enthalten. V1 vereinheitlicht diese Eigenschaften noch nicht. Fehlende Angaben dürfen nicht als fehlende Fähigkeiten interpretiert werden.

`inference_tested` und `free_access_verified` werden stets auf `false` gesetzt. Es erfolgen keine Inferenztests.

## 11. Export und Auswertung

Im Menü `E` wählen. Das Skript erzeugt `unified_discovery.json` und eine ZIP-Datei mit den Anbieter-Katalogen, der Registry und gegebenenfalls dem letzten Abfrageergebnis. Der Export enthält alle vorhandenen Discovery-Kataloge, auch ältere Ergebnisse von Anbietern, deren letzte Abfrage fehlgeschlagen ist. Die Zeitstempel müssen deshalb bei der Weiterverarbeitung berücksichtigt werden.

```bash
cd ~/ai-model-catalog/discovery
ls -lh model-catalog-export-*.zip
jq '.model_count' unified_discovery.json
jq -r '.data[] | [.provider.id, .id] | @tsv' unified_discovery.json
```

ZIP prüfen (Dateinamen entsprechend ersetzen):

```bash
unzip -t model-catalog-export-YYYYMMDD-HHMMSS.zip
```

Windows Explorer öffnen:

```bash
explorer.exe "$(wslpath -w "$HOME/ai-model-catalog/discovery")"
```

Vor Weitergabe den Export auf vertrauliche Metadaten prüfen. Der Discovery-Export ist noch kein vollständiger Ersatz für den Unified Model Catalog V4; ältere Kataloge werden nicht automatisch importiert.

## 12. Sicherheit und Kostenschutz

- Ausschließlich GET-Abfragen an konfigurierte Modelllisten-Endpunkte.
- Keine Chat-, Bild-, Audio- oder Videogenerierung.
- Verdeckte API-Key-Eingabe; keine beabsichtigte Speicherung der Schlüssel.
- HTTP-Redirects werden nicht automatisch verfolgt.
- HTTPS außer bei Loopback; Standard-TLS-Zertifikatsprüfung.
- `umask 077` für neu angelegte Dateien und Verzeichnisse.
- Atomarer Austausch der JSON-Katalogdateien nach erfolgreicher Abfrage.
- Keine automatische kostenpflichtige Inferenz und kein automatisches Paid-Fallback.

Nur vertrauenswürdige Endpunkte registrieren und den Schlüssel ausschließlich beim passenden Anbieter eingeben. GET allein garantiert nicht, dass ein beliebiger externer Dienst kostenlos ist. Rohantworten können vertrauliche Daten enthalten. Bereits vorhandene Dateiberechtigungen werden nicht automatisch korrigiert.

Für spätere Inferenzintegration gilt: kostenpflichtige und unbekannt bepreiste Angebote standardmäßig sperren, kostenlose Kontingente separat verifizieren, serverseitigen Kostenschutz einsetzen und keine kostenpflichtigen Fallbacks ohne ausdrückliche Freigabe zulassen. V1 implementiert noch keinen Inferenzrouter oder Budgetwächter.

## 13. Fehlerbehebung

| Fehler | Mögliche Ursache / Maßnahme |
|---|---|
| HTTP 401 | Schlüssel, Workspace und Region prüfen |
| HTTP 403 | Berechtigungen oder Anbieterbeschränkungen prüfen |
| HTTP 404 | Base URL, Modelllistenpfad und API-Version prüfen |
| HTTP 402 | Zahlungsanforderung; nicht automatisch Guthaben hinzufügen |
| HTTP 429 | Rate-Limit; später erneut abfragen |
| HTTP 5xx | Anbieterfehler; später erneut versuchen |
| URLError | Netzwerk, DNS, TLS oder lokaler Dienst nicht erreichbar |
| JSONDecodeError | Antwort ist kein gültiges JSON |
| KeyError / ValueError | Abweichendes Antwortformat, ungültige Konfiguration oder doppelte IDs |
| Permission denied | `chmod 700 model_catalog.sh` und Verzeichnisrechte prüfen |
| /dev/tty fehlt | In einem interaktiven Terminal starten |

Das Skript meldet HTTP-Status oder Exception-Typ, nicht den vollständigen Fehlertext. Fehlerhafte Abfragen überschreiben den letzten erfolgreichen Katalog nicht. Es gibt keine automatischen Wiederholungsversuche.

## 14. Weitere Programme und Anbieter – Roadmap

Noch nicht vorkonfiguriert; API und Authentifizierung vor Integration prüfen.

| Kategorie | Kandidaten |
|---|---|
| API-Gateways | [One API](https://github.com/songquanpeng/one-api), [New API](https://github.com/QuantumNous/new-api), [Portkey](https://github.com/Portkey-AI/gateway), [LocalAI](https://github.com/mudler/LocalAI), [Open WebUI](https://github.com/open-webui/open-webui) |
| Modellserver | [SGLang](https://github.com/sgl-project/sglang), [Xinference](https://github.com/xorbitsai/inference), [TabbyAPI](https://github.com/theroyallab/tabbyAPI), [KoboldCpp](https://github.com/LostRuins/koboldcpp), [Text Generation WebUI](https://github.com/oobabooga/text-generation-webui), [FastChat](https://github.com/lm-sys/FastChat) |
| Modellbibliotheken | [Hugging Face Hub](https://github.com/huggingface/huggingface_hub), [ModelScope](https://github.com/modelscope/modelscope), [Models.dev](https://github.com/sst/models.dev) |
| Cloud | Cloudflare Workers AI, Google Vertex AI, AWS Bedrock, Azure AI Foundry, Hugging Face Inference Providers, SiliconFlow, SambaNova, BytePlus ModelArk, MiniMax, Moonshot AI, Z.AI, Baidu AI Cloud |

AWS, Azure und Vertex AI können zusätzliche Authentifizierungs- und Discovery-Adapter benötigen. Modellbibliotheken und tatsächlich nutzbare Inferenzangebote müssen getrennt erfasst werden.

## 15. Integration in das KI-Setup

```mermaid
flowchart TD
    A[Cloud APIs] --> D[model_catalog.sh]
    B[Lokale Modellserver] --> D
    C[API-Gateways] --> D
    D --> E[Discovery JSON und ZIP]
    E --> F[Geplant: Normalisierung und Unified Model Catalog]
    F --> G[Geplant: LLM-Router und Kostenschutz]
    G --> H[OpenClaw]
    G --> I[Qwen Code]
    G --> J[Codex und Claude Code Nachbauten]
    G --> K[Niki-mein_Jarvis]
```

### Geplante Erweiterungen

- Import und Aktualisierung des Unified Model Catalog V4.
- Einheitliches Schema für Fähigkeiten, Preise, Thinking-Stufen, Lizenzen und Kontextlimits.
- Regionale Preise, Datenverarbeitung und Datenschutzanforderungen.
- Freikontingente, Restkontingente, Ablaufdaten und serverseitiger Kostenschutz.
- Erkennung neuer, geänderter und abgekündigter Modelle.
- Automatische Aktualisierung mit sicherer Schlüsselverwaltung und Versionshistorie.
- Generierung von Qwen-, OpenClaw- und weiteren Agentenkonfigurationen.
- Zentraler LLM-Router mit expliziter Kostenfreigabe.

## 16. Prüfstatus und bekannte Grenzen

Die README basiert auf dem vorhandenen Quellcode von `model_catalog.sh`. Die 27 Einträge sind vorkonfiguriert, aber nicht sämtlich live verifiziert. Modelllisten können eingeschränkt, unvollständig oder kontospezifisch sein. Alibaba-Pagination setzt voraus, dass eine Seite mit weniger als 20 Einträgen das Ende markiert. Leere Listen können als erfolgreicher Abruf gespeichert werden. Die lokale Gruppenauswahl erkennt in V1 nur das Präfix `http://127.0.0.1`. Es gibt keine automatische Dienstsuche, keinen unbeaufsichtigten Aktualisierungsmodus und keine automatische Zusammenführung mit älteren Exporten.

## 17. Lizenz

Für dieses Skript wurde hier keine eigenständige Lizenz festgelegt. Vor Veröffentlichung ist die gewünschte Lizenz ausdrücklich festzulegen und mit der Lizenz des übergeordneten Projekts abzugleichen. Die Lizenzen externer Programme, Modelle und API-Dienste gelten unabhängig davon.


## V2.2 – Installation aus Git und Auto-Konfiguration

Die V1.1-Kapitel oben beschreiben die weiterhin vorhandene Discovery-Funktion. V2 ergänzt I und C. Benötigt Python >= 3.9.

```bash
sudo apt update
sudo apt install -y git bash python3
cd ~
git clone https://github.com/dwhr-pi/Universal_Model_Catalog_-_API_Discovery.git
cd ~/Universal_Model_Catalog_-_API_Discovery
# Falls die Dateien in einem Unterordner liegen, zuerst dorthin wechseln.
chmod 700 model_catalog.sh
bash -n model_catalog.sh
./model_catalog.sh
```

Alternativ die drei Dateien dieses Pakets in ein Verzeichnis entpacken und dort starten. A fragt alle registrierten Anbieter nach Einzelbestätigung ab, B Alibaba, L lokale Server, N neue Anbieter, U URLs, E ZIP-Export. I importiert den vorhandenen unified-model-catalog-v4.zip. Aktuelle erfolgreiche Discovery-Daten ersetzen für den Index jeweils die ältere Anbietergruppe; Rohdaten bleiben erhalten. C erzeugt die sortierte CSV und Konfigurationsvorschauen. Die lokale Auswahl ist Standard; Cloud-Vorschau ausdrücklich mit `cloud`. Nullpreis bedeutet nicht kostenloser Zugang. Unbekannte Preise bleiben unbekannt. Kompatibilität ist eine konservative Heuristik; viele Modelle mit fehlenden Metadaten werden ausgeschlossen (excluded.json). Ollama-Cloud-Zugänge werden nicht generiert. Kein Inferenztest.

### Qwen Code und OpenClaw

Die Vorschau liegt unter `~/ai-model-catalog/discovery/configuration-preview/`. Die API-Schlüssel werden pro Anbieter während der Sitzung im Speicher gehalten. C bietet optional eine separate private Shell-Datei mit den für die Vorschau benötigten Schlüsseln an. Sie ist Klartext, Modus 0600, niemals in Git oder ZIP aufnehmen. Alternativ die Namen in required-env.txt direkt in der Zielumgebung setzen. Keine Schlüssel in settings.json schreiben. Für lokale Ollama-Routen kann ein Dummy-Key erforderlich sein. Andere lokale Server können eigene Authentifizierung benötigen.

```bash
python3 apply_config.py qwen ~/.qwen/settings.json
# Nach Prüfung der Vorschau und Kostenschutz, explizit:
python3 apply_config.py qwen ~/.qwen/settings.json --apply
# OpenClaw, Pfad ggf. anpassen:
python3 apply_config.py openclaw ~/.openclaw/openclaw.json
python3 apply_config.py openclaw ~/.openclaw/openclaw.json --apply
```

Das Hilfsskript erwartet striktes JSON (kein JSON5/JSONC), erstellt vor Änderungen eine Sicherung und ergänzt statt zu ersetzen. Bestehende OpenClaw-Provider werden übersprungen; bestehende Standardmodelle und Auth-Einstellungen bleiben unverändert. Kein automatischer Neustart. OpenClaw-Preview enthält nur Kandidaten mit bekannten Kontext- und Output-Limits. Installierte Versionen prüfen. Qwen nutzt dokumentierte modelProviders-Arrays, envKey und baseUrl. OpenClaw nutzt models.providers.

Windows Desktop: WSL und Windows sind getrennte Umgebungen. Für Windows-Qwen den tatsächlichen Windows-Pfad wählen, etwa:

```bash
WINHOME=$(cmd.exe /c 'echo %USERPROFILE%' | tr -d '\r')
python3 apply_config.py qwen "$(wslpath "$WINHOME")/.qwen/settings.json"
```

Schlüssel über Windows-Umgebungsvariablen mit den Namen aus required-env.txt setzen und Desktop neu starten; WSL-Shell-Exports allein reichen nicht. Windows-Dateirechte separat kontrollieren. Für Linux-CLI optional `source ~/ai-model-catalog/discovery/private-credentials.sh` in der eigenen Shell vor dem Programmstart. Keine untrusted Shell-Dateien sourcen.

### Weitere Programme

Kandidaten: LiteLLM (zentraler Proxy), Open WebUI (Verbindungen), Roo/Kilo Code, Claude Code, Codex, Niki-mein_Jarvis sowie eigene Coding-Nachbauten. Jeweilige installierte Version, Konfigurationsschema und Repository prüfen; keine automatische Änderung implementiert. LM Studio, vLLM und llama.cpp sind Modellserver, deren Modelllisten erfasst werden können, keine automatisch konfigurierten Clients. Der CSV-Index ist die gemeinsame Grundlage.

### Kostenschutz

Cloud-Vorschau kann kostenpflichtige Routen enthalten. Nicht übernehmen oder nutzen, bevor ein tatsächlicher serverseitiger Kostenschutz eingerichtet ist oder eine ausdrückliche Kostenfreigabe erfolgt. Die exportierte Policy ist deklarativ und nicht durchgesetzt. Auch lokal können Server Cloud-Fallbacks anbieten. Bestehende Konfigurationen werden nicht gesperrt. Keine Garantie für kostenlose Nutzung. Die Konfigurationsanwendung ist bewusst ein separater bestätigter Schritt.

Dokumentation: https://qwenlm.github.io/qwen-code-docs/en/users/configuration/model-providers/ und https://docs.openclaw.ai/gateway/config-tools/custom-providers .

V2 wurde lokal auf Syntax und Offline-Import/Vorschau geprüft; keine Live-Kompatibilitäts- oder Inferenztests. Für Veröffentlichung die privaten Alibaba-Workspace-Adressen ersetzen.

## V2.2 – Jan.ai

Jan installieren, ein lokales Modell herunterladen und den Local API Server in den Einstellungen starten. Port, API-Präfix und Schlüssel prüfen. Standardannahme: `http://127.0.0.1:1337/v1`. Menü `27` (bei unveränderter Standardliste), `L` oder `A` erfasst Jan; `U` zeigt die Links. Bestehende Registrierungen werden um Jan ergänzt, ohne eigene Einträge zu überschreiben. Bei Windows/WSL muss der Server aus WSL erreichbar sein; Loopback ist nicht immer gemeinsam. Keine öffentliche Freigabe ohne Authentifizierung.

Test ohne Inferenz (bei aktivierter Authentifizierung Schlüssel über das Skript eingeben): `curl -sS http://127.0.0.1:1337/v1/models`.

Jan kann auch Cloud-Modelle vermitteln. Daher werden Jan-Modelle nicht pauschal als kostenlos oder lokal klassifiziert. Die CSV enthält alle erfassten IDs; Qwen-Cloud-Vorschau enthält nur Kandidaten mit belegten Chat-Metadaten, OpenClaw zusätzlich nur mit bekannten Kontext- und Ausgabelimits. Ein einfacher /models-Eintrag genügt nicht. Keine automatische Änderung der Jan-eigenen Einstellungen. Kein Live-Test mit Jan durchgeführt.


## V2.2 – FreeLLMs Discovery

FreeLLMs (https://freellms.org/, https://github.com/freellms/awesome-freellm-apis) ist ein Verzeichnis, kein bestätigter Inferenzgateway. F lädt die öffentlichen README-Quellen ohne Schlüssel und speichert Rohdaten und Recherchelinks; G fragt die registrierten API-Kandidaten nach Einzelbestätigung direkt ab. Keine automatische Übernahme fremder URLs oder Modell-IDs. Keine Inferenz. Die Quellen werden nicht als kostenlose Zugangsbestätigung gewertet.

Die folgenden 11 neuen Adapter-Vorgaben sind Kandidaten (nicht live getestet). Konsole und Endpunkt vor Schlüsselverwendung prüfen. Bestehende Registrierung bleibt erhalten. Insgesamt 38 Standardzugänge.

| Anbieter | API Base URL | Website | Schlüsselportal / Einstieg |
|---|---|---|---|
| modelscope | https://api-inference.modelscope.cn/v1 | https://modelscope.cn | https://modelscope.cn/my/myaccesstoken |
| siliconflow | https://api.siliconflow.com/v1 | https://siliconflow.com | https://cloud.siliconflow.com/account/ak |
| zai | https://api.z.ai/api/paas/v4 | https://z.ai | https://z.ai/manage-apikey/apikey-list |
| sambanova | https://api.sambanova.ai/v1 | https://sambanova.ai | https://cloud.sambanova.ai/apis |
| llm7 | https://api.llm7.io/v1 | https://llm7.io | https://llm7.io |
| ovh-anonymous | https://oai.endpoints.kepler.ai.cloud.ovh.net/v1 | https://www.ovhcloud.com | https://www.ovhcloud.com/en/public-cloud/ai-endpoints/ |
| opencode-zen | https://opencode.ai/zen/v1 | https://opencode.ai/zen | https://opencode.ai/zen |
| kilo | https://api.kilo.ai/api/gateway | https://kilo.ai | https://app.kilo.ai |
| axforge | https://api.axforge.ai/v1 | https://axforge.ai | https://axforge.ai |
| runcrate | https://api.runcrate.ai/v1 | https://runcrate.ai | https://runcrate.ai |
| huggingface | https://router.huggingface.co/v1 | https://huggingface.co | https://huggingface.co/settings/tokens |

Cloudflare, GitHub Models, Cohere, Pollinations und AI Horde benötigen weitere Prüfung bzw. Adapter; nicht als implementiert behandeln. Qwen/OpenClaw können wie bisher Vorschauen erzeugen, falls Chat-Metadaten vorliegen. Jan selbst wird nicht automatisch konfiguriert. Anonyme OVH-Abfrage niemals mit einem kostenpflichtigen Schlüssel verbinden. Kein Kostenschutz zur Laufzeit.
## Qwen Code Desktop unter Windows – kostenlose Coding-Modellrouten exportieren

Im Projektordner mit Python 3.9 oder neuer unter PowerShell ausführen:

```powershell
python .\export_qwen_desktop.py --catalog-zip "$HOME\Downloads\unified-model-catalog-v3.zip" --output-dir "$HOME\Downloads"
```

Bei einem vorhandenen Discovery-Verzeichnis reicht `--root "C:\Pfad\zum\discovery"`.
Ohne `--root` gilt `MODEL_CATALOG_DIR` oder `$HOME\ai-model-catalog\discovery`.
Der Export liest dort den OpenRouter-Snapshot und gegebenenfalls den importierten
V4-Katalog. `--catalog-zip` akzeptiert zusätzlich Katalogarchive V2, V3 und V4.
Unter Bash ist der Export auch über `bash model_catalog.sh --export-qwen-desktop`
mit denselben Optionen erreichbar.

Der Export gleicht die konkreten OpenRouter-`:free`-IDs aus diesen Daten mit
der offiziellen Modellliste ab. Exportiert werden Modelle mit Texteingabe,
Textausgabe, Tool Calling, Chat Completions und durchgängig ausgewiesenem
Nullpreis. Der Abruf nutzt einen öffentlichen GET ohne Schlüssel. Tarif,
Verfügbarkeit und Limits können sich ändern. Free-Router-Aliase, andere
Anbieter und unbekannte Preise bleiben außerhalb dieses Exports.

Die neue Datei `qwen-desktop-free.*.settings.fragment.json` enthält nur den
Abschnitt `modelProviders`. Bestehende Windows-Einstellungen werden beim
Export weder gelesen noch geschrieben. Um die Routen zu übernehmen, sichere
`%USERPROFILE%\.qwen\settings.json` und ergänze die Einträge unter
`modelProviders.openai`. Bei gleichen Modell-IDs und Basis-URLs ersetze einen
älteren Eintrag bewusst, damit seine Routing-Parameter keinen Vorrang haben.
Hinterlege den OpenRouter-Schlüssel als `OPENROUTER_API_KEY` in der Umgebung,
die Qwen Code Desktop beim Start erhält. Wähle die gewünschte Route in der App.

Die exportierten Routen setzen bei OpenRouter einen Höchstpreis von null und
deaktivieren dort Provider-Fallbacks. Das betrifft diese Routen. Bereits
eingerichtete Modelle oder andere Aufrufe der App werden dadurch nicht
beschränkt. Es werden keine Modelle automatisch ausgewählt und keine
Inferenztests ausgeführt.

[Qwen-Konfigurationsschema](https://qwenlm.github.io/qwen-code-docs/en/users/configuration/model-providers/) ·
[OpenRouter-Routingparameter](https://openrouter.ai/docs/guides/routing/provider-selection)
