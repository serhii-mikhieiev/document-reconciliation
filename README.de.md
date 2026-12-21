# Belegabgleich

[![CI](https://github.com/serhii-mikhieiev/document-reconciliation/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/serhii-mikhieiev/document-reconciliation/actions/workflows/ci.yml)

`document-reconciliation` · Python · [English](./README.md)

**Wann ist ein anderer Preis trotzdem zulässig?** Belegabgleich prüft die Höhe einer Abweichung und speichert zusätzlich, in welche Richtung sich der Preis geändert hat.

## Vollständiges Projekt und öffentlicher Auszug

Die vollständige Anwendung verbindet PDF-Upload und Stapel, REST-/Webhook-Eingang, lokal getestete IMAP-/SMTP-Verarbeitung, OCR für Scan-PDFs sowie fachliche Prüfung mit Quellenbezug und Korrekturversionen. Der öffentliche Python-Auszug enthält den abgegrenzten Vergleichskern; die vollständige Webanwendung und die Unternehmensanbindung sind darin nicht enthalten.

## Ein Preis innerhalb der Toleranz

Synthetischer Testfall für zwei bereits zugeordnete Positionen.

![Bei 100 € Bestellpreis liegt der bestätigte Preis von 98 € im Bereich von 97,50 bis 102,50 €.](./assets/de.png)

| Merkmal | Wert |
| --- | --- |
| Bestellung | 100,00 € |
| Auftragsbestätigung | 98,00 € |
| Zulässige Abweichung | 2,5 % |
| Tatsächliche Abweichung | 2,0 % |

**Erwarteter Prüfstatus · `OK`**  
**Preisrichtung · `LOWER`**

Der Preis liegt innerhalb der Toleranz. Die Differenz von 2,00 € bleibt für die Prüfung sichtbar.

## Schnellstart

Python 3.12.16. Die per Hash fixierten Wheels gelten für Windows x64 und Linux x86-64. Für die Erstinstallation ist Internetzugang erforderlich.

```sh
python -m venv .venv
.venv/bin/python -m pip install --require-hashes --only-binary=:all: -r requirements.lock
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m demo
```

Unter Windows `.venv\Scripts\python.exe` verwenden. Erwartete Ausgabe: `100 → 98 · LOWER · 2.00% · OK`, gefolgt von beiden Belegreferenzen. Siehe [Regressionstests](./tests/test_reconciliation.py).

## Vom Beleg zum Ergebnis

1. **Positionen zuordnen.** Der Preis allein identifiziert eine Position nicht. Mehrdeutige Zuordnungen erfordern eine Prüfung.
2. **Dezimalwerte vergleichen.** Der Bestellpreis dient als Bezugswert. Betrag und Richtung werden getrennt ermittelt.
3. **Ergebnis belegen.** Beide Quellpositionen bleiben für die Kontrolle nachvollziehbar.

## Grenzfälle

[Öffentliches Python-Modul · 11/11 Tests · Stand 190466a](https://github.com/serhii-mikhieiev/document-reconciliation/actions/runs/50499839263)

- Bei einem Bestellpreis von null und einem bestätigten Preis von eins muss das Ergebnis eine Abweichung anzeigen. Eine Division durch null ist unzulässig.
- Bei mehreren gleich guten Zuordnungen darf die Reihenfolge der Zeilen keine eindeutige Übereinstimmung vortäuschen.

## Umfang

Das Beispiel beschreibt Zuordnung und Preisvergleich. Es verwendet keine echten Belege. Ein positives Prüfergebnis löst keine Zahlung aus.

## Technische Details

[Architektur](./docs/architecture.md) · [Herkunft](./docs/provenance.md) · [Sicherheit](./SECURITY.md). Lizenz und Weitergaberecht müssen vom Eigentümer bestätigt werden.

## Portfolio

[Projektübersicht](https://serhii-mikhieiev.github.io/?lang=de&project=belegabgleich) · [GitHub-Profil](https://github.com/serhii-mikhieiev) · [Lebenslauf](https://serhii-mikhieiev.github.io/lebenslauf.html?lang=de) · [Portfolio als PDF (DE)](https://serhii-mikhieiev.github.io/docs/portfolio-de.pdf)
