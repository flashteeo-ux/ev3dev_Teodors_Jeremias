# Musikalischer Verkehrszeichen-Assistent

Teodors Babins und Jeremias Bienz  ·  Mathematik 1.4, B.4, Projektidee 2

Unser Ziel ist eine regelkonforme Fahrt über mehrere farbige Zeichen. Jeder erfolgreiche Standardlauf zeigt Grün, Gelb, Blau und Rot in dieser Reihenfolge. Der EV3 dreht nur bei Blau. Nach bestätigtem Rot gibt es keinen weiteren Fahrbefehl.

## 1   Die Zuordnung der Farben ändern

**Was**   Die 360°-Drehung wandert von Rot auf Blau. Rot beendet die Fahrt.

**Warum**   Das Word-Dokument nennt Rot als Stopp und Blau als Auslöser für eine Links- oder Rechtsdrehung. Eine 90°-Kurve würde von der geraden Papierbahn wegführen.

**Ergebnis**   Im Modell fährt der EV3 nach einer vollen Rechtsdrehung weiter. Liegt Rot zuerst, hält er ohne Drehung und meldet die fehlenden Farben.

## 2   Grün und Gelb mit dem Tempo verbinden

**Was**   Grün setzt 160 mm/s, Gelb setzt 100 mm/s. Das Minuszeichen im Code steht für die Rückwärtsfahrt.

**Warum**   Gelb soll die Fahrt erkennbar verlangsamen. Grün muss das normale Tempo wiederherstellen können.

**Ergebnis**   Im Test Gelb, Grün, Gelb, Rot wechselt das Tempo nach den ersten drei Schildern auf 100, 160 und 100 mm/s. Rot beendet den Lauf.

## 3   Vor dem ersten Ton bremsen

**Was**   Der EV3 prüft beide Drehzahlen und Radwinkel. Im Stand müssen zwei aufeinanderfolgende Messungen die Farbe bestätigen.

**Warum**   Die Erstfassung fuhr im Vergleichsmodell nach der Rotmessung noch 93,05 mm bis zum Stoppbefehl. Sie überfuhr zwei kurze Felder.

**Ergebnis**   Auf derselben kurzen Testfolge erkennt die neue Fassung alle vier Farben. Im idealen Modell kommt der Bremsbefehl direkt beim ersten Treffer. Den tatsächlichen Bremsweg messen wir am Fahrzeug.

## 4   Wiederholungen musikalisch lösen

**Was**   Die Schilder steuern die Fahrt bei jedem neuen Auftreten. Eine separate Liste speichert nur die ersten Treffer.

**Warum**   Ein zweites Grün nach Gelb muss beschleunigen, soll die Schlussmelodie aber nicht verlängern.

**Ergebnis**   Die Fahrt Grün, Gelb, Grün, Rot ergibt drei Schlussnoten. Ein langes grünes Blatt löst nur ein Signal aus.

# Was die Simulation zeigt

Die Modellwerte erlauben einen Vergleich der Versionen. Auf den Seiten 4–6 ist Platz für die echten Messungen.

## 5   Die Fahrzeit absichern

**Was**   Eine gemeinsame Uhr begrenzt den Kurs auf 20 s. Die Drehung erhält höchstens 12 s innerhalb dieses Zeitraums.

**Warum**   Die Drehung erfolgt jetzt unterwegs. Das frühere Suchlimit von 10 s wäre für den vollständigen Kurs zu kurz.

**Ergebnis**   Im idealen Modell dauert die Querfahrt inklusive Farbsignalen 12,305 s bis zum Finale. Auf Rot kommt der Bremsbefehl bereits nach 11,645 s. Ohne Rot greift im Standardversuch das Weglimit.

## 6   Fehlende und frühe Schilder prüfen

**Was**   Neben der Standardfolge wurden Rot am Start, fehlendes Rot, vertauschte Farben und Tastendrücke während der Fahrt geprüft.

**Warum**   Eine gespeicherte Musikprobe darf kein Schild ersetzen. Ein Abbruch muss auch beim Drehen oder Musizieren möglich sein.

**Ergebnis**   Alle 92 PC-Testgruppen und 18 weiteren Fälle im Radmodell bestanden. Der Abbruch beendet den Ton und veranlasst das Bremsen beider Motoren.

## Sicherheit nach der Codeprüfung

Vor dem Start müssen alle Tasten frei sein. Zwei Rotwerte im Stand haben auch nach einem blauen Treffer Vorrang. Bei eingefrorener Wegmeldung bremst der EV3 im PC-Test nach 12,8 mm. Beide Wegrechnungen nutzen die Drehgeber und erkennen gemeinsamen Schlupf nicht.

## Drei konkrete Testfälle

| Blätter | Verhalten im PC-Modell | Ergebnis |
|---|---|---|
| Grün, Gelb, Blau, Rot | Langsamer ab Gelb, Rechtsdrehung bei Blau | Stopp auf Rot, vier Schlussnoten |
| Rot vor Blau | Rot beendet die Fahrt sofort nach Bestätigung | Keine Drehung, nur Rot im Finale |
| Grün, Gelb, Blau | Drehung bei Blau, Weiterfahrt bis 1,05 m | Stopp nach 14,145 s, kein Finale |

## Warum wir am EV3 nachmessen

324 Modellfahrten variierten Blattlage, Reihenfolge, Druckrand, Messfleck und Bremsdauer. Die Sensormitte stand zwischen 1,53 mm vor und 16,04 mm hinter der Rotkante. Ein breiter Messfleck kann Rot schon vor der Kante erfassen. Die längste Kurszeit dieser Gruppe war 15,892 s.

Quellen sind Mathematik 1.4, Abschnitt B.4, EV3 Projektablauf und Bewertung sowie die Testprotokolle in 3_Tests. Copilot unterstützte den Erstentwurf. ChatGPT und Codex halfen bei Code, Tests, Text, Grafiken, Folien und Videos. Das Team ergänzt eigene Beobachtungen.

# Die Teststrecke

Grün, Gelb, Blau und Rot im Querformat bündig aneinanderlegen. Jede Farbe belegt eine vollständige A4-Seite.

![Motoren und Farbsensor](Aufbau.png)

Draufsicht mit S3 am Heck. Die Sensormitte startet 2 cm vor Grün. Die Strecke bis Rot misst 2 + 3 × 21 = 65 cm. Beim Drehen bleibt die Achse auf dem vorherigen Blatt, weil S3 vor der Achse fährt.

| Zeichen | Fahrregel nach dem Farbsignal | Motiv in Hz |
|---|---|---|
| Grün | Weiter mit 160 mm/s | 523, 659, 784, 1047 |
| Gelb | Tempo auf 100 mm/s setzen | 523, 587, 659 |
| Blau | 360° rechts, dann 160 mm/s | 392, 330, 262 |
| Rot | Stehen bleiben und Finale spielen | 523, 659, 784 |

## Vorgabe und eigene Entscheidungen

Abschnitt B.4 nennt als Ziel eine regelkonforme Fahrt durch einen markierten Kurs. Rot, Grün und Blau sind Beispiele. Wir übernehmen diese Regeln. Drehrichtung, Winkel, Tempo und das gelbe Schild sind unsere Ausgestaltung. Eine durchgehende Linie oder ein bestimmter Drehwinkel sind dort nicht vorgeschrieben.

## Sicherheit an Kanten

Nach Grün muss Gelb über 4 mm sichtbar bleiben. Rot bremst sofort. Erst 25 mm neutraler Boden geben dasselbe Schild erneut frei. Dauert eine RGB-Abfrage während der Fahrt mindestens 15 ms, hält der EV3 vorsorglich an. Unten bis zum Stillstand halten.

## Die Musikprobe

Mit Links vier verschiedene Blätter mit je 10/10 Treffern einlesen, Rot zuletzt. Der EV3 speichert die Reihenfolge nur bis zum Neustart. Bei vier erkannten Farben vergleicht er die Fahrt mit der Probe. «Andere Folge» bedeutet, dass sich die Reihenfolge geändert hat. Das Bonusmotiv bei vier Farben spielt vor dem Finale mit roter LED.

# Fahrbasis und Farbsensor

Am aufgebauten Roboter zuerst Kabel, Räder und Sensor prüfen. Tatsächliche Masse in Millimetern eintragen.

Draufsicht nach der Modellvorlage. S3 ist als Montagevorschlag an der Rückseite eingezeichnet. Entscheidend sind freie Sicht auf den Boden und ein konstanter Abstand.

Motor B links, C rechts, S3 zum Boden.

| Bauteil | Vorgabe aus main.py | Am EV3 geprüft |
|---|---|---|
| Motoren | Links B und rechts C, beide Räder frei | B ______   C ______ |
| Farbsensor | S3, fest montiert, Kabel frei | Höhe ______ mm |
| Raddurchmesser | 56 mm, mit Reifen durch die Radmitte | ___________ mm |
| Spurbreite | 114 mm, von Reifenmitte zu Reifenmitte | ___________ mm |

## Wie aus Radbewegung eine Drehung wird

Bei einer Drehung auf der Stelle laufen die Räder entgegengesetzt. Bei 114 mm Spurbreite beschreibt jedes Rad einen Kreis mit 57 mm Radius. Pro Rad ergibt das π × 114 mm ≈ 358 mm Weg. Ein Radumfang beträgt π × 56 mm ≈ 176 mm. Jedes Rad braucht also rund 2,04 Umdrehungen.

DriveBase schätzt den Winkel aus den Radbewegungen. Nach dem Bremsen zieht der EV3 den Startwinkel ab. Bei mehr als 10° Abweichung vom Ziel entfällt das Finale. Im PC-Test meldete er bei 374° einen Stopp. Schlupf kann die wirkliche Endrichtung verändern. Deshalb zusätzlich am Boden messen.

## Vor dem ersten Lauf

Datum ___________    Boden ___________________    Akku ___________    Prüfer ___________

Räder und Kabel kontrolliert ___________________    Freie Drehfläche ___________________

# Farben unter zwei Lichtbedingungen

Die angezeigten Werte am realen Sensor ablesen. Die Beispiele aus der Simulation sind keine Messdaten für diese Tabelle.

## RGB-Werte aufnehmen

Bei «BEREIT 5.1 A4» jede Karte unter S3 legen und rechts drücken. Mittelwert und Namen ablesen. «10/10 gleich» bedeutet, dass alle Proben zur Einstufung des Mittels passen. Namen mit der Karte vergleichen. Rechts misst erneut. Mitte führt zum Startmenü.

Licht A _____________________________     Licht B _____________________________

Sensorhöhe und Karten beibehalten. Auch den Boden prüfen. Er sollte als NEUTRAL erscheinen. Abweichende Namen oder wechselnde Messwerte unten festhalten.

| Karte | RGB bei A | RGB bei B | Name A | Name B |
|---|---|---|---|---|
| Boden | ___ / ___ / ___ | ___ / ___ / ___ | ________ | ________ |
| Grün | ___ / ___ / ___ | ___ / ___ / ___ | ________ | ________ |
| Gelb | ___ / ___ / ___ | ___ / ___ / ___ | ________ | ________ |
| Blau | ___ / ___ / ___ | ___ / ___ / ___ | ________ | ________ |
| Rot | ___ / ___ / ___ | ___ / ___ / ___ | ________ | ________ |

## Welche Schwellen gelten?

R, G und B sind Reflexionswerte von 0 bis 100 %. Der EV3 rundet nur für die Anzeige. Liegen alle drei Werte unter 30, bleibt die Meldung aus. Sonst gelten diese Regeln in der angegebenen Reihenfolge.

| Farbe | Regel in detect_color_by_rgb |
|---|---|
| Rot | R ist grösser als das 1,25-Fache des stärkeren Kanals aus G und B. |
| Grün | G ist grösser als das 1,15-Fache des stärkeren Kanals aus R und B. |
| Blau | B > 1,20 × R und B > 1,10 × G. |
| Gelb | R ≥ 30, G ≥ 25, R ≤ 1,25 × G und G ≤ 1,15 × R. Dazu muss B unter 55 % des kleineren Werts von R und G liegen. |

## Beobachtung und Entscheidung

Welche Karte lag nahe an einer Grenze? __________________________________________

Einfluss der Beleuchtung _______________________________________________________

Beibehalten oder anpassen? Warum? _____________________________________________

Nach jeder Änderung vor der Abgabe PC-Tests und Probefahrten wiederholen.

# Drei Fahrten und der sichere Stopp

Vier A4-Blätter quer Kante an Kante legen. S3 mittig 2 cm vor Grün ausrichten. Jeden Lauf von oben filmen, sodass Räder, Sensorposition und Tasten sichtbar sind.

## Drei vollständige Fahrten mit derselben Fassung

Soll in jedem Lauf: Jede Farbe erscheint genau einmal. Während der Töne stehen beide Räder. Bei Blau folgt eine volle Drehung. Die Endrichtung mit der Richtung direkt vor der Drehung vergleichen.

| Lauf | Farbreihenfolge | Still bei Ton? | Ab Rot in mm | Drehung / Fehler |
|---|---|---|---|---|
| 1 |  |  |  | _____° / _____° |
| 2 |  |  |  | _____° / _____° |
| 3 |  |  |  | _____° / _____° |

Bei Stillstand den Weg ab Rotkante bis zur Sensormitte messen. Für den Winkel die Markierung am Boden und das Video nutzen. Winkelfehler = gemessener Winkel − 360°.

## Zusätzliche Tests in getrennten Läufen

| Versuch | Erwartetes Verhalten | Beobachtung |
|---|---|---|
| Unten bei Countdown | Die Fahrt startet nicht. |  |
| Unten während Fahrt | Beide Räder bremsen. |  |
| Unten bei Ton / Blinken | Ton bzw. Blinkfolge endet, kein Neustart. |  |
| Unten beim Drehen | Drehung endet, Motoren bremsen. |  |
| Keine rote Karte | Weg- oder Zeitlimit, kein Finale. |  |
| Rot vor Blau | Stopp ohne Drehung, nur Rot. |  |

Für den Lauf ohne Rot mindestens 2 m freien Boden vorsehen. Die Zeit ab Kursbeginn messen. Für den Tastenstopp die Videobilder vom Drücken bis zum Stillstand zählen.

**Reaktionszeit**   ________ Bilder ÷ ________ Bilder/s × 1000 = __________ ms

## Auswertung am Roboter

Ziel erreicht in ____ von 3 Läufen. Auffälligkeit ___________________________________

Vermutete Ursache _____________________________________________________________

Änderung oder begründete Beibehaltung __________________________________________

Ergebnis der Kontrollfahrt _______________________________________________________

## Kurszeit laut EV3 in Millisekunden

Lauf 1 __________    Lauf 2 __________    Lauf 3 __________    Format _________________
