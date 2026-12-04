# Baidu, Yandex und Output Integrity Monitor

## Bestand und Implementierungsfolge

Der Hauptordner enthält den Bash-Einstieg mit Python-Discovery, ein zur Laufzeit
ergänztes Providerregister, Snapshots, V4-Import, ZIP- und CSV-Exporte und die
FreeLLMs-Recherche. Die App-Adapter erzeugen Qwen- und OpenClaw-Vorschauen.
Der separate kostenlose Qwen-Desktop-Export gleicht OpenRouter-IDs mit der
öffentlichen Modellliste ab. Vor dieser Erweiterung gab es vier Exporttests
und keine Bibliothek zur Prüfung laufender Antworten.

1. Offizielle Discovery-Verträge, Schlüsselbindung und dokumentierte Modellangebote ergänzen.
2. Die bestehende Datenschnittstelle erhalten und eine normalisierte, lesende JSON-Schnittstelle hinzufügen.
3. Integritätsprüfung und Weiterleitungsregeln über testbare Bibliotheksschnittstellen bereitstellen.
4. Protokoll- und Exportadapter erst nach Prüfung gegen den Client und das vorhandene Gateway freigeben.

## Discovery und Zugang

Im Hauptverzeichnis unter Ubuntu, Debian oder WSL2 `bash model_catalog.sh`
starten und über `P` einen der neuen Zugänge auswählen. Bestehende Provider-IDs
und Nummern bleiben erhalten. Die fünf neuen Discovery-Einträge werden angehängt.

| Zugang | Discovery-Vertrag | Zugangsdaten und Grenze |
|---|---|---|
| Baidu Qianfan China | `GET https://qianfan.baidubce.com/v2/models` | `QIANFAN_CN_API_KEY` als Bearer. Qianfan-Konsole öffnen und einen API-Key für das China-Konto erstellen. [Offizielle Anleitung](https://cloud.baidu.com/doc/qianfan-api/s/5mwbqlqos) |
| Baidu Qianfan International | `POST https://api.baiduqianfan.ai/v2/overseas/team/tokenplan?Action=DescribeSupportModels` mit leerem JSON-Objekt | `QIANFAN_INTL_API_KEY` als Bearer. Die Abfrage listet TokenPlan-Modelle. Der separate Dokumentationsbestand enthält internationale Pay-as-you-go-Angebote. [TokenPlan-Liste](https://intl.cloud.baidu.com/en/doc/qianfan/s/tmt6xp4tx) · [Qianfan Quick Start](https://intl.cloud.baidu.com/en/doc/qianfan/s/qm8qxemze-intl-en) · [Preise](https://intl.cloud.baidu.com/en/doc/qianfan/s/Jm8r1826a-intl-en) |
| Baidu ERNIE Local | `GET http://127.0.0.1:8180/v1/models` als OpenAI-kompatible Annahme für eine vorhandene FastDeploy-Instanz | FastDeploy dokumentiert die Loopback-`/v1`-Basis und Chat Completions. Die Modellliste hängt vom installierten Server ab und wurde hier nicht live belegt. [FastDeploy](https://github.com/PaddlePaddle/FastDeploy/blob/develop/docs/get_started/quick_start.md) |
| Baidu auf Hugging Face | `GET https://huggingface.co/api/models?author=baidu` | Öffentliche Hub-Metadaten ohne Token. Pagination bleibt beim Hub-Modelllisten-Endpunkt. [Offizieller Clientvertrag](https://github.com/huggingface/huggingface_hub/blob/main/src/huggingface_hub/hf_api.py) |
| Yandex Cloud AI Studio | `GET https://ai.api.cloud.yandex.net/v1/models` mit `OpenAI-Project` | `YANDEX_FOLDER_ID` und `YANDEX_API_KEY` mit Scope `yc.ai.models.viewer` und passender Service-Account-Rolle. Optional wird ein vorhandener `YANDEX_IAM_TOKEN` nach Rückfrage verwendet. API-Key und IAM-Token erhalten unterschiedliche Auth-Header. Cloud-ID und Deployment-ID sind für diese Modellabfrage keine Eingabefelder. [Modellliste](https://aistudio.yandex.ru/en/docs/ai-studio/operations/models/get) · [Authentifizierung](https://aistudio.yandex.ru/en/docs/ai-studio/api-ref/authentication) |

Baidu AI Studio, Hugging Face, GitHub und die Baidu-Seite auf OpenRouter sind
Quellen im Katalog. OpenRouter nutzt das bestehende Providerkonto. YaLM ist
als lokales Modellprojekt erfasst. SpeechKit, Translate, Vision OCR und Search
API stehen als Dienste im Export. Ein separates Yandex-Cloud-Providerkonto für
dieselbe AI-Studio-API ist unnötig. [ERNIE](https://github.com/PaddlePaddle/ERNIE) ·
[Hugging Face](https://huggingface.co/baidu) · [OpenRouter](https://openrouter.ai/baidu) ·
[YaLM](https://github.com/yandex/YaLM-100B) · [Yandex API-Scopes](https://yandex.cloud/en/docs/iam/concepts/authorization/api-key)

### Registrierung aus Deutschland

Der Export weist für jedes Cloud-Angebot mit Registrierungsdaten Länder,
Deutschland, EU, Mobilfunknummern und Vorwahlen, Identität, Unternehmen,
Zahlungsmittel, Abrechnungskonto, Guthaben, Übergang zu Bezahlung sowie Rechts-
und Datenschutzangaben aus. `unknown` bedeutet, dass für den konkreten Fall
kein Beleg vorliegt. Vor Kontoeröffnung in der offiziellen Konsole prüfen,
ob Deutschland als Wohnsitz oder Unternehmenssitz gewählt werden kann,
welche Nummern akzeptiert werden und welche Bedingungen auf das konkrete Konto
zutreffen. Keine Angaben fälschen oder Sperren umgehen.

Yandex beschreibt für Privatkonten abhängig vom Fall Kredit- und Debitkarte
oder manuelles Aufladen. Der dokumentierte Geschäftskunden-Testzeitraum setzt
Banküberweisung bei Einrichtung des Billing-Kontos voraus. Das belegt keine
Anmeldung aus Deutschland und kein kostenloses AI-Studio-Kontingent. Ein
dokumentiertes chinesisches Neukundenangebot für verifizierte Unternehmen
hatte ein befristetes Aktionsfenster im März 2026. Es ist historisch erfasst.
[Yandex Billing](https://yandex.cloud/en/docs/getting-started/individuals/registration) ·
[Yandex Testzeitraum](https://yandex.cloud/en/docs/billing/concepts/trial-period) ·
[Baidu Aktion](https://cloud.baidu.com/survey/flagship-model.html)

Schlüssel über die bestehende geheime Eingabe oder aus der Prozessumgebung
bereitstellen. Ein vorhandener Betriebssystem-Schlüsselbund kann diese
Variablen über den eigenen Launcher einspeisen. Für Rotation den Schlüssel im
richtigen Konto ersetzen, die alte Berechtigung entziehen und den Katalog
neu starten. Discovery ist der Verbindungstest für die Leseschnittstelle.
Die neuen Cloud-Adapter vergleichen den Zielvertrag vor dem Laden des Keys.
Yandex-Snapshots enthalten nur die bekannten öffentlichen Modellvorlagen
mit `{folder}`. Private Folder-IDs, Deployment-Namen und Rohantworten dieser
Route werden verworfen. Die bestehende Option, Sitzungsschlüssel in einer
privaten Shell-Datei zu speichern, schreibt Klartext und bleibt optional.

## Katalog, FreeLLMs und Plattformen

```bash
bash model_catalog.sh --catalog --filter manufacturer=Baidu --sort family > katalog.json
bash model_catalog.sh --catalog --filter prices.status=openrouter_free
python3 output_integrity.py antwort.sse --format sse --profile ernie
python3 -B -m unittest discover -s tests -v
```

Unter Windows funktioniert der dateibasierte Export auch mit
`python .\provider_catalog.py`. Die interaktive Shell bleibt für Linux und WSL2.
Die JSON-Schnittstelle enthält `schema_version`, `providers`,
`registration`, `offers` und `services`. Jedes Angebot trägt Provider-ID und
Original-Modell-ID bzw. öffentliche Yandex-URI-Vorlage. `canonical_model`
verbindet belegte identische Modelle über Angebote hinweg. Fehlende
Modellwerte sind `null`. Der bestehende Snapshot- und ZIP-Vertrag bleibt
verwendbar. Die Abfrage aktualisiert keine gespeicherten Dateien.

Die Community-Listen bleiben Recherchequellen. Im JSON sind dokumentierte
Tarife, Nullpreise und unbekannte Werte sichtbar. Die kostenlose ERNIE-
Route bei OpenRouter ist ein eigenes Angebot. Tokenpreise und Standardlimits
sind Momentaufnahmen. Kontoguthaben und Ablauf sind vor Nutzung separat zu
prüfen. Ein lokaler Modellserver allein belegt keine kostenlose Route.
[OpenRouter ERNIE](https://openrouter.ai/baidu/ernie-5.5-flash-preview%3Afree)

Die Gateway-Policy in `RouteGuard` prüft im Free-Only-Modus vor jedem Aufruf
frische Evidenz für die exakte Route und ein verbleibendes Kontingent. Sie
verlangt eine wirksame anbieterseitige Begrenzung, die der integrierende
Gateway-Adapter nachweisen muss. Gleiches gilt für Retry und Fallback.
Veraltete, unbekannte, erschöpfte oder kostenpflichtige Routen werden abgelehnt.
Bei HTTP 402 endet die Versuchsfolge. Für parallele Aufrufe muss der Gateway
Kontingente selbst atomar reservieren. Eine lokale Richtlinie allein kann den
Anbieter nicht an einer Abrechnung hindern.

## Ausgabeintegrität und Gateway-Vertrag

- `IntegrityMonitor` prüft Text und strukturierte Ausgabe. Das ERNIE-Profil
  erkennt interne Marker auch über Fragmentgrenzen hinweg. Harte Kontrollzeichen,
  extreme Wiederholungen und Ersatzzeichen sind eigene Befunde.
- `OpenAISSE` verarbeitet einzelne Chat-Completions-Streams, inkrementelles
  UTF-8 und Tool-Argumentfragmente. Unvollständige Streams, beschädigte
  Ereignisse sowie fehlerhafte oder unbekannte Tool-Schemata blockieren die
  Freigabe. Schema-Validatoren kommen aus dem Client oder optional aus
  `schema_validator` mit vorhandenem `jsonschema`. Schemaauflösung ist offline.
- `guarded_stream` nimmt den Transport des bestehenden Gateways entgegen.
  Es prüft die freigegebene Route vor dem Öffnen, schließt bei Fehlern den
  Stream und begrenzt Versuche. Der In-Memory-Circuit-Breaker sperrt wiederholt
  fehlerhafte Routen vorübergehend. Der Gateway muss automatische Transport-
  und Upstream-Fallbacks abschalten, Deadlines setzen und erst danach seine
  eigenen Tool-Berechtigungen und Sandbox-Regeln anwenden.
- Berichte enthalten Fehlercodes und Zähler ohne Gesprächs- und Schlüsseltext.
  `save_report` speichert Provider, Modell, Format und UTC-Prüfzeit lokal.
  Der Katalog liest je Modell und Format den neuesten Bericht aus
  `integrity-reports/` im Discovery-Ordner. Ein lokaler Bericht aktualisiert
  den Integritätsstatus, während der Kompatibilitätsstatus unabhängig bleibt.
  Die Bibliothek
  ist noch nicht im laufenden OpenClaw-/LiteLLM-Gateway installiert oder
  aktiviert. Für Responses, Anthropic SSE und native Gemini-Events sind
  Protokolladapter erforderlich.

Sprachwechsel und Programmcode lösen alleine keinen Befund aus. Beim ERNIE-
Fehler isoliert man zuerst Route, Modell-ID, Protokoll, UTF-8, getrennte
Reasoning-/Content-Kanäle, Tool-Argumente und SSE-Abschluss. Bei eigener
Runtime lassen sich anschließend Chat-Template, Tokenizer, Kontextgrenze,
Sampling, Gewichts-Hashes, Quantisierung und KV-Cache prüfen. Bei einem
externen Anbieter erfordern diese internen Ursachen dessen Diagnose.
Für die geschilderte Ausgabe ist die Ursache offen.

Für eine gespeicherte Chat-Completions-JSON-Antwort mit einem einzelnen
`choices`-Eintrag kannst du die Offline-Prüfung mit einem Katalogbericht
verbinden. Verwende bei Yandex die öffentliche Modell-URI-Vorlage mit
`{folder}` als Modellkennung.

```bash
root="${MODEL_CATALOG_DIR:-$HOME/ai-model-catalog/discovery}"
python3 output_integrity.py antwort.json --format completion --profile ernie \
  --provider openrouter --model 'baidu/ernie-5.5-flash-preview:free' \
  --report-dir "$root/integrity-reports"
python3 provider_catalog.py --root "$root" --filter provider=openrouter
```

Tool-Aufrufe erfordern bekannte Schema-Validatoren. Für Antworten mit Tools
nutze `check_completion` als Bibliothek mit `tool_validators`.

## Anwendungsexporte

| Anwendung | Belegter Exportstand |
|---|---|
| Qwen Code und Qwen Code Desktop | Bestehendes JSON-`modelProviders` und separater OpenRouter-Free-Export. Das Fragment referenziert den Key über `envKey`. |
| OpenClaw | Bestehendes JSON-Fragment mit Provider- und Modellreferenzen. |
| Jan.ai und Ollama | Discovery bestehender Server. Schreib- oder Importformat für einen neuen Adapter bleibt zu verifizieren. |
| Niki – mein JARVIS, Automaton, eigener Codex-Nachbau, KI-Multimedia-Studio | Schnittstellen und Produktversionen für einen konkreten Adapter offen. Der JSON-Katalog kann als lesende Schnittstelle dienen. |
| Claude-Code- und Gemini-Code-kompatible Apps, Roo Code, Kilo Code und TRAE | Client- und versionsabhängige Importpfade offen. Neue Provider-Routen werden nicht automatisch in Live-Einstellungen geschrieben. |

Die neuen Baidu- und Yandex-Discovery-Routen sind aus dem bisherigen
Client-Generator ausgeschlossen, bis Modell-, Protokoll-, Auth- und
Konfigurationsvertrag des jeweiligen Clients geprüft sind. Der Baidu-
Zugang über den bestehenden OpenRouter-Export bleibt verfügbar, wenn die
konkrete Modell-ID im lokalen Katalog und im aktuellen kostenlosen Angebot steht.
