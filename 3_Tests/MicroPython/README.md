# Zwei einzeln modellierte Räder

Diese zusätzliche Prüfung führt die unveränderte Datei `1_Moodle/main.py` mit einem zweiten Gerätemodell aus. Sie ist fürs Üben und für die technische Kontrolle am Computer gedacht. Nur die Datei in `1_Moodle` ist für die Abgabe vorgesehen.

## So wiederholt ihr die Prüfung

Die gesamte ZIP entpacken und im Terminal zum Ordner `EV3/3_Tests/MicroPython` wechseln. Dort in einem eigenen Prozess mit aktivierten Prüfbedingungen starten.

    python -B pruefen.py

Optional kann man mit einem installierten Unix-Port von MicroPython denselben Test ausführen.

    micropython pruefen.py

Die Testprogramme gehören nicht auf den EV3. Sie stellen die verwendeten Pybricks-Aufrufe für die Dauer des Testprozesses auf das PC-Modell um. Für die 18 Fälle sind keine zusätzlichen Python-Pakete erforderlich. Die acht STOPP-Zeilen in Ergebnisse.txt sind erwartete Reaktionen auf fehlendes Rot, zwei Tastendrücke, ungleiche Radwege, das Überschreiten des Zielwinkels und zwei widersprüchliche Winkelmeldungen sowie seitliches Abdriften.

## Was die 18 Fälle prüfen

| Fall | Versuchsaufbau | Erwartung |
|---|---|---|
| 1 bis 6 | Zwei A4-Ausrichtungen und je drei Bremsverzögerungen | Vier Farben, Ton nur bei ruhenden Rädern, eine volle Drehung mit weniger als 2° Modellabweichung und die passende Schlussmelodie |
| 7 | Rot fehlt | Drehung bei Blau, dann Weglimit ohne Finale |
| 8 | Rot zuerst | Nur Rot, Anzeige 1/4 und Hinweis auf fehlende Farben |
| 9 | Blau und Grün vertauscht | Die Melodie beginnt bei 262 Hz und enthält den hohen Ton an dritter Stelle |
| 10 | Abbruch nach 3,1 s ab Programmstart | Bremsbefehl innerhalb von 20 ms nach dem simulierten Tastendruck, Ton aus |
| 11 | Farbtest mit Dezimalwerten, danach Abbruch | Zehn übereinstimmende grüne Messungen, kein Fahrbefehl |
| 12 | Solltempo links im Modell auf 65 % begrenzt | Stopp wegen ungleicher Radwege |
| 13 | Zusätzliche 14° beim Abbremsen der Drehung | Winkelwarnung und kein Finale |
| 14 | Musikprobe und Fahrt gleich | Gleiche Tonfolge und «Probe stimmt» |
| 15 | Grün und Blau nach der Probe vertauscht | «Andere Folge» und Töne der gefahrenen Strecke |
| 16 und 17 | Winkel bleibt bei null oder springt auf 360° | «Winkel pruefen» und Stopp vor 30° Modellwinkel |
| 18 | Linkes Rad bei 96 % auf schmaler Strecke | Der Sensor verfehlt Rot seitlich. Weglimit statt Finale. |

## Warum sich manche Ergebnisse unterscheiden

Das einfache PC-Modell aus test_ev3.py enthält einen Idealfall ohne mechanischen Bremsweg und gesonderte Varianten mit Nachlauf. Hier berechnet radmodell.py die Bewegung jedes Rades in Schritten von höchstens 2 ms. Die Fahrbasis meldet gerundete Winkel und Millimeter. Das Modell integriert Position und Richtung und legt S3 um 84 mm vor die Achse. Die tatsächliche Montage nachmessen. Das Programm sieht die Drehgeschwindigkeit in Grad pro Sekunde. 160 mm/s entsprechen bei 56 mm Raddurchmesser rund 327°/s pro Rad.

Für die Beschleunigung nehmen wir 900°/s² an. Beim Bremsen rechnen wir mit 2000, 3000 oder 4000°/s². Die Sensormessung dauert im Modell 7 ms. Die Auswertung geht von einer Spurweite von 114 mm, identischen Rädern und einer ebenen Fläche ohne Schlupf aus. Beim Drehen laufen die beiden Räder gegensinnig, sodass sich die mittlere Fahrstrecke nicht mehr ändert.

Die sechs Modellfahrten ergaben 9,06 bis 15,14 mm ab Rotkante und 359,59 bis 359,83 Grad bei Blau. Diese Werte sind Modellannahmen und Simulationsergebnisse.

## Testumgebung und Grenzen

Die Ausgaben in Ergebnisse.txt wurden mit dem Unix-Port von MicroPython 1.12 unter Linux erzeugt und mit dem Ergebnis von CPython verglichen. Der erste lokale Linux-Build scheiterte bei verschachtelten Ausnahmen auch in einem separaten Minimalprogramm. Für den erfolgreichen Lauf wurde der Unix-Port mit der alternativen Ausnahmebehandlung MICROPY_NLR_SETJMP=1 gebaut. Die beiden erfolgreichen Testläufe lieferten identische Ausgaben.

Die eigentliche EV3-Firmware und die Bibliothek auf dem Brick sind damit noch nicht getestet. Am Fahrzeug vor allem Anschlussbelegung, Richtung, Druckfarben, Stoppen unter Last und tatsächliche Ausrichtung nach der Drehung kontrollieren.

[Pybricks EV3 2.0 zur Motordrehzahl](https://docs.pybricks.com/en/v2.0/ev3devices.html#pybricks.ev3devices.Motor.speed) · [Pybricks EV3 2.0 zur Fahrbasis](https://docs.pybricks.com/en/v2.0/robotics.html#pybricks.robotics.DriveBase.drive)
