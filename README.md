# Farbpartitur 5.2 – Musikalischer Verkehrszeichen-Assistent

Ein LEGO MINDSTORMS EV3 liest vier farbige A4-Blätter. Grün gibt das normale Tempo frei, Gelb verlangsamt die Fahrt und Blau löst eine volle Rechtsdrehung aus. Bei Rot bleibt der EV3 stehen und spielt die Schlussmelodie aus den erkannten Farben.

**[Fahrprogramm für den EV3](1_Moodle/main.py)** · [Aufbau und Bedienung](START_HIER.md) · [Projekt als ZIP](https://github.com/flashteeo-ux/ev3dev_Teodors_Jeremias/archive/refs/heads/main.zip)

## Erste Fahrt

Mit Pybricks EV3 MicroPython starten. Motoren links an B und rechts an C anschliessen. Der Farbsensor an S3 zeigt nach unten und fährt bei der Rückwärtsfahrt voraus. Zwei Meter freien Boden und seitlich Platz zum Drehen lassen.

Die [Farbseiten](4_Druck/EV3_Farben_A4.pdf) quer und bündig in der Reihenfolge Grün, Gelb, Blau, Rot auslegen. S3 mittig 2 cm vor Grün ausrichten. Beim Einschalten zuerst alle Tasten loslassen. Die mittlere Taste startet den Countdown. Zum Abbrechen die untere Taste gedrückt halten.

## Sicherheit in Version 5.2

Vor der Fahrt mit Rechts jedes Blatt und den Boden messen. Der S3-Test zeigt die längste von zehn Messungen. Bei «Langsam» den Test wiederholen und den Sensor prüfen.

Bei einer widersprüchlichen Wegmeldung bricht das Programm die Fahrt ab. Mehr als 8 mm Rücklauf lösen auch über mehrere kurze Fahrversuche hinweg einen Stopp aus. Zwei aufeinanderfolgende Rotwerte im Stand haben auch nach einem anderen ersten Treffer Vorrang. Bei unbestätigtem Rot im Stand bleibt der EV3 mit «Rot unklar» stehen. Eine RGB-Abfrage ab 15 ms während der Fahrt löst einen vorsorglichen Stopp aus. Diesen Grenzwert am echten EV3 prüfen und Unten zum Abbruch halten.

[Prüfbericht mit Vorher-Nachher-Vergleich](3_Tests/Pruefbericht.md) · [Testanleitung](START_HIER.md)

## Projektunterlagen

- [Codeerklärung](4_Druck/Codeerklaerung.pdf) und [Prozessdokumentation](4_Druck/Prozessdokumentation.pdf)
- [PowerPoint](5_Praesentation/EV3_Farbpartitur.pptx) und [Folien als PDF](5_Praesentation/EV3_Farbpartitur.pdf)
- [Simulierte Fahrt mit Ton](5_Praesentation/EV3_Demo.mp4) und [Vergleich mit und ohne Rot](5_Praesentation/Testfahrten.mp4)
- [Interaktive Farbprobe](5_Praesentation/Farbprobe.html) zum Herunterladen und lokalen Öffnen

## Tests

Im Hauptordner mit Python 3 ausführen.

```sh
python3 -B 3_Tests/test_ev3.py
```

[PC-Testprotokoll](3_Tests/PC-Ergebnisse.txt) · [Separates Radmodell](3_Tests/MicroPython/README.md)

Die Testprotokolle und Videos zeigen Simulationen. Farberkennung, Bremsweg und Ausrichtung nach der Drehung am eigenen EV3 prüfen.
