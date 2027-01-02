# Farbpartitur 5.2 – Der musikalische Verkehrszeichen-Assistent

Teodors Babins und Jeremias Bienz · Mathematik 1.4 · B.4 · Projektidee 2

## Welche Datei gehört auf Moodle?

Laut «EV3 Projektablauf und Bewertung» ist in Doppellektion 4 die endgültige [main.py](1_Moodle/main.py) abzugeben. Nur sie zählt für die 50 Punkte. Bei der Verteidigung in Doppellektion 5 oder 6 dieselbe Datei verwenden. Auf dem Display steht BEREIT 5.2 A4. Die Dokumentation aus der älteren Kursbeschreibung liegt als Zusatzmaterial in 4_Druck.

## Was verlangt das Word-Dokument?

«Mathematik 1.4» nennt unter B.4 als Ziel «Das Fahrzeug bewegt sich regelkonform durch einen markierten Kurs.» Rot, Grün und Blau stehen unter «Beispiele». Die Umsetzung übernimmt alle drei Beispiele. Gelb, die Geschwindigkeit, der genaue Winkel, das Blattformat und die Musik sind eigene Entscheidungen. Die in der Bewertung erwähnten kurzen und langen Tastendrücke sind ein Beispiel für Testfälle.

| Schild | Regel in Version 5.2 | Letzter Ton |
|---|---|---|
| Grün | Nach dem Motiv mit 160 mm/s weiter | 1047 Hz |
| Gelb | Auf 100 mm/s reduzieren | 659 Hz |
| Blau | 360° nach rechts drehen, dann mit 160 mm/s weiter | 262 Hz |
| Rot | Stehen bleiben und das Finale spielen | 784 Hz |

Die volle Rechtsdrehung führt auf die gerade Strecke zurück. Abweichungen durch Schlupf am Boden prüfen. Ein langes Blatt zählt als ein Schild. Nach einem anderen bestätigten Schild oder 25 mm neutralem Boden kann die Farbe erneut reagieren. Die erste Begegnung mit jeder Farbe legt ihre Position im Finale fest.

## Neu in Version 5.2

- Rechts zeigt unter der Trefferzahl die längste von zehn S3-Abfragen. «Max 7 ms» wäre unauffällig. Bei «Langsam» ab 15 ms erneut messen, Anschluss und Pybricks prüfen. Die Messung im Stand ist ein Hinweis. Unter Last kann die Zeit abweichen.
- Bei «Rot unklar» endet der Lauf ohne Drehung oder Finale. Die Räder bleiben gebremst. Beleuchtung, Blattkante und Sensorhöhe prüfen. Ein einzelner Rotwert während der Fahrt ohne Rot im Stand genügt weiterhin nicht für einen Endstopp.
- Mehr als 8 mm Rücklauf gegenüber dem weitesten Punkt führen zum Abbruch. Für den Start Mitte allein drücken.

## Weitere Schutzfunktionen

- Beim Einschalten alle Tasten loslassen. Erst der nächste Druck auf Mitte startet die Fahrt. Unten bis zum Stillstand halten. Während der Fahrt beendet eine RGB-Abfrage ab 15 ms den Lauf mit «S3 zu langsam». Sehr kurze Tastendrücke können zwischen zwei Abfragen unbemerkt bleiben. Die Grenze mit eurem EV3 prüfen.
- Zwei Rotwerte hintereinander im Stand haben Vorrang, auch beim Bremsen auf ein anderes Schild. Nach Grün muss Gelb über 4 mm bestätigt werden. Ein längerer Mischbereich kann weiterhin wie eine echte Farbe wirken. Unter zwei Lichtbedingungen prüfen.
- Die Wegprüfung vergleicht den Wert der Fahrbasis mit dem mittleren Radweg. Bei mehr als 12 mm Widerspruch, ungültigem Weg oder wiederholten Anfahrversuchen ohne Fortschritt stoppt der EV3. Beide Berechnungen nutzen dieselben Räder. Kein Schutz vor gemeinsamem Schlupf oder einem blockierten Gerätetreiber.
- Für die Musikprobe sind je 10/10 stabile Messungen nötig. Mitte verwirft eine laufende Probe. Bei einer zusätzlichen Wiederholung erscheint «Andere Folge». Die Musik enthält jede Farbe nur einmal. Bei vier Farben folgt auf Rot das Bonusmotiv mit roter LED, dann das Finale.
- Der [Prüfbericht](3_Tests/Pruefbericht.md) erklärt die neuen Fehlerfälle und die offenen Hardwareprüfungen.

## Aufbau und Bedienung

1. [Vier Farbseiten](4_Druck/EV3_Farben_A4.pdf) möglichst randlos auf mattem Papier drucken. Quer und bündig ohne Überlappung in der Reihenfolge Grün, Gelb, Blau, Rot auf dem Boden befestigen. 2 m freie Strecke und seitlichen Platz zum Drehen einplanen.
2. Motor links an B und rechts an C, S3 nach unten am Heck. Räder mit 56 mm Durchmesser und 114 mm Spurbreite prüfen. S3 fährt beim Rückwärtsfahren voraus. Die Achse liegt bei der Drehung hinter dem Sensor. [Aufbauplan und Winkelschablone](4_Druck/Teststrecke.pdf)
3. Mit Pybricks EV3 MicroPython nur main.py starten. Rechts misst im Stand. Jedes Blatt sowie den Boden testen. 10/10 zeigt gleichbleibende Erkennung. Den angezeigten Namen mit der echten Farbe vergleichen. Der Boden soll NEUTRAL ergeben. Mitte führt zurück.
4. Optional die Blätter im Stand einzeln unter S3 legen und jeweils links drücken. Vier verschiedene Farben, Rot zuletzt. Nach der Musikprobe auf BEREIT warten. Der Vergleich gilt für die aktuelle Sitzung.
5. S3 mittig 2 cm vor Grün stellen. Mitte startet den Countdown. Zum Abbruch die untere Taste gedrückt halten. Nach bestätigtem Rot gibt es keinen weiteren Fahrbefehl.

## Kontrollen vor der Abgabe

- Standardlauf dreimal durchführen. An Gelb das langsamere Tempo, bei Blau die Drehrichtung, bei Rot den Stillstand und beim Finale die Folge GR GE BL RO überprüfen. Die Drehgeber schätzen den Winkel. Den tatsächlichen Winkel am Boden messen.
- Rot zuerst auslegen. Es darf keine Drehung folgen. Danach den Lauf ohne Rot prüfen. Blau löst trotzdem die Drehung aus. Ohne Rot stoppt das Programm bei 1050 mm geschätztem Weg oder nach 20 s Kurszeit ohne Finale. Jede Drehung hat innerhalb dieser Zeit höchstens 12 s.
- Abbruch während Fahrt, Musik und Drehung prüfen. Gerätezugriffe und mechanischer Nachlauf können die Reaktionszeit verlängern. S3 bei zwei Lichtverhältnissen testen. Echte Ergebnisse in der [Prozessdokumentation](4_Druck/Prozessdokumentation.pdf) auf den Seiten 4–6 eintragen.
- Bei «Raeder pruefen» die Mechanik und Kabel kontrollieren. Bei «Winkel pruefen», «Richtung pruefen» oder unterschiedlichen Radwegen Motorzuordnung, Reifensitz und Boden prüfen. Bei «S3 pruefen» Sensoranschluss und Werte prüfen.

## Vorbereitung und Nachweise

Die [Codeerklärung](4_Druck/Codeerklaerung.pdf) zeigt ab Seite 6 die Entscheidungsstelle und Prüfungsfragen. Die [Sprechvorlage](4_Druck/Projektplan_und_Pruefung.pdf) passt zur [PowerPoint](5_Praesentation/EV3_Farbpartitur.pptx). In der Bildschirmpräsentation die Bilder auf Folie 3, 6 und 7 anklicken. Alle Filme liegen zusätzlich als MP4 vor und zeigen PC-Simulationen. Die [Farbprobe](5_Praesentation/Farbprobe.html) nach dem Entpacken im Browser öffnen. Sie enthält 256 Kursvarianten, eine RGB-Prüfung und eine Rechenhilfe für echte Messwerte.

PC-Prüfung im Ordner EV3 mit Python 3 über `python -B 3_Tests/test_ev3.py`. Der Vergleich nutzt eine historische Fassung als Textdatei. Die [18 zusätzlichen Fälle](3_Tests/MicroPython/README.md) laufen separat. Die Ergebnisse ersetzen den Praxistest am EV3 nicht. KI-Unterstützung ist im Dateikopf und der Prozessdokumentation ausgewiesen.
