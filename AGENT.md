# AGENTS.md

## 1. Projektidentität

- Projekt: Universal Model Catalog & API Discovery
- Repository: https://github.com/dwhr-pi/Universal_Model_Catalog_-_API_Discovery_V1
- Übergeordnetes KI-Setup: https://github.com/dwhr-pi/OpenClaw-AI_Infrastructure-_Ultimate_Setup
- Dokumentationssprache: Deutsch
- Programmiersprachen: Python und Bash
- Zielplattformen: Linux, Ubuntu, Debian, WSL2, Windows und Raspberry Pi

## 2. Projektziel

Entwicklung einer universellen Anbieter-, API-, Modell-, Credential- und Konfigurationsverwaltung für lokale und cloudbasierte KI-Systeme.

Bestehende Funktionen sind zu erhalten. Vorhandener Quellcode ist vor jeder Erweiterung zu analysieren.

## 3. Modell-Discovery

- Anbieter und deren offizielle API-Endpunkte erfassen.
- Direkte Anbieter-Websites und API-Key-Portale hinterlegen.
- Modellkataloge über offizielle APIs abrufen.
- Pagination vollständig berücksichtigen.
- Originale Modell-IDs erhalten.
- Anbieter, Regionen, Modellvarianten und Tarife unterscheiden.
- Rohdaten und normalisierte Metadaten getrennt speichern.
- Unbekannte Eigenschaften als null kennzeichnen.
- Keine Modellfähigkeiten oder Preise erfinden.

## 4. Modellfähigkeiten

Zu erfassen sind insbesondere:

- Textgenerierung und Coding
- Thinking und Reasoning Levels
- Function Calling und Tool Calling
- Structured Output
- Vision und multimodale Eingaben
- Bild-, Video- und Audiogenerierung
- Speech-to-Text und Text-to-Speech
- Realtime
- Embeddings und Reranking
- Context Window und maximale Ausgabelänge
- Lizenzen, Open Source und Open Weights
- Lokale Verfügbarkeit
- Preise, kostenlose Kontingente und Zugangsvoraussetzungen

## 5. Discovery-Quellen

Berücksichtige insbesondere:

- Offizielle Provider-APIs
- FreeLLMs.org
- freellms/awesome-freellm-apis
- mnfst/awesome-free-llm-apis
- Models.dev
- FreeLLMAPI
- Hugging Face
- ModelScope

Community-Informationen sind keine verbindlichen Preis- oder Zugangsnachweise.

## 6. Auto-Konfiguration

Erstelle modulare Konfigurationsadapter für:

- Qwen Code Desktop und CLI
- Jan.ai
- OpenClaw
- Codex
- Claude Code
- Gemini CLI
- LiteLLM
- Open WebUI
- Roo Code
- Kilo Code
- Cline
- Continue
- Aider
- Niki-mein_Jarvis

Weitere Programme sind anhand des übergeordneten KI-Setups zu identifizieren.

Prüfe vor der Implementierung die offiziellen Konfigurationsschemas und versioniere die Adapter.

Bestehende Konfigurationen müssen gesichert und zusammengeführt werden können. Eine Vorschau ist verpflichtend.

## 7. Absolute Sicherheitsanforderungen

- Keine kostenpflichtigen Inferenzaufrufe ohne ausdrückliche Genehmigung.
- Keine automatische Aktivierung kostenpflichtiger Modelle.
- Keine kostenpflichtigen Fallbacks.
- Unbekannte Preise standardmäßig sperren.
- Kostenlose Modellpreise nicht mit garantiert kostenlosem Zugang gleichsetzen.
- Lokale API-Endpunkte nicht automatisch als kostenlos einstufen.
- Keine automatischen Inferenztests.
- Keine API-Schlüssel in Git, Logs, Prompts oder öffentlichen Exporten speichern.
- Keine Zugangsdaten an ungeprüfte Endpunkte weiterleiten.
- Private Workspace-IDs und Kontoinformationen schützen.
- Keine OAuth-, Cookie- oder Kontingentumgehungen.
- Kein Docker-Zwang.
- Keine unnötigen Root-Rechte.

## 8. Entwicklung und Tests

- Bestehende Funktionen und Formate abwärtskompatibel erhalten.
- Kleine, nachvollziehbare Entwicklungsschritte verwenden.
- API-Tests standardmäßig mit Mock-Daten durchführen.
- Bash-Syntax, Python-Syntax und Unit-Tests prüfen.
- Fehlerbehandlung und Wiederherstellungsmöglichkeiten implementieren.
- Konfigurationsänderungen zunächst als Dry Run ausführen.
- README, CHANGELOG und ROADMAP aktuell halten.
- Git-Diff vor Commit und Push anzeigen.
- Keine Änderungen am Remote-Repository ohne ausdrückliche Genehmigung.

## 9. Quellen

Bei OpenAI-APIs und Codex-Funktionen die offiziellen OpenAI Developer Docs verwenden.

Bei anderen Programmen die offiziellen Repositories, Dokumentationen und aktuellen Konfigurationsschemas verwenden.

## 10. Berichterstattung

Nach jeder Entwicklungsphase dokumentieren:

- Geänderte Dateien
- Neue Funktionen
- Behobene Fehler
- Durchgeführte Tests
- Bekannte Einschränkungen
- Noch offene Aufgaben
- Sicherheits- und Kostenrisiken