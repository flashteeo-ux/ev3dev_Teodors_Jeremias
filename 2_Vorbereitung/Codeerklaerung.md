# Wie der EV3 aus Farben Musik macht

Der Roboter fährt rückwärts, bremst bei jeder neuen Farbe und spielt ihr Motiv. Bei Blau dreht er einmal rechts. Bei Rot bleibt er stehen und spielt die Schlussmelodie.

## Wo beginnt das Programm?

Die letzte Zeile ruft main() auf. Die Funktion verbindet den linken Motor mit Port B, den rechten mit C und den Farbsensor mit S3. DriveBase steuert beide Räder gemeinsam. Drei Aufrufe bestimmen danach den Ablauf.

main.py    /    Zeilen 684–689

```python
step = "Start"
planned = wait_for_start(sensor)
step = "Fahrt"
colors, course_ms, angle, repeated = run_course(robot, left_motor, right_motor, sensor)
step = "Abschluss"
play_finale(colors, course_ms, angle, repeated, planned, Phase())
```

**1   Start**   wait_for_start verlangt zuerst das Loslassen, dann einen neuen Tastendruck. planned ist die Liste aus der freiwilligen Musikprobe. Ohne Probe bleibt sie leer.

**2   Fahrt**   run_course liefert vier Werte. colors enthält die ersten Treffer, course_ms die Zeit in ms und angle den letzten Winkel oder None. repeated meldet zusätzliche Wiederholungen.

**3   Finale**   play_finale vergleicht die Listen, zeigt die Messwerte an und spielt die tatsächlich erkannte Folge. Bei einem Abbruch gelangt das Programm direkt zur Fehlermeldung.

## So bedient ihr den EV3

| Taste | Reaktion bei «BEREIT 5.2 A4» |
|---|---|
| Rechts | S3 misst das Blatt zehnmal. Namen, Trefferzahl und Dauer prüfen. |
| Links | Pro Tastendruck ein Blatt für die Musikprobe einlesen. Rot kommt zuletzt. |
| Mitte | Der Countdown beginnt. Im Sensortest führt Mitte erst zum Menü zurück. |
| Unten | Die untere Taste bricht die Fahrt auch während eines Tons ab. |

## Warum fährt der EV3 rückwärts?

S3 soll die nächste Farbe vor den Rädern erreichen. drive(−160, 0) bedeutet 160 mm/s rückwärts ohne Lenkung. Der Sensor startet 2 cm vor Grün. Bei vier quer gelegten A4-Blättern fährt er 2 + 3 × 21 = 65 cm bis zur roten Kante.

# Wo liegt die Grenze zwischen Gelb und Grün?

Der Farbsensor liefert drei Zahlen für Rot, Grün und Blau. Der Code vergleicht die Anteile. So kann auch ein hoher Grünwert zu einem gelben Blatt gehören.

## Messwerte zuerst prüfen

read_rgb prüft in den Zeilen 178–187 alle drei Werte. Ausserhalb des Bereichs 0 bis 100 bricht die Fahrt mit «S3 pruefen» ab. Liegen alle gültigen Kanäle unter 30, liefert detect_color_by_rgb den Wert None. Das bedeutet, dass keine Zielfarbe erkannt wurde.

main.py    /    Zeilen 197–202

```python
if 100 * red > 125 * max(green, blue):
    return Color.RED
if 100 * green > 115 * max(red, blue):
    return Color.GREEN
if 100 * blue > 120 * red and 100 * blue > 110 * green:
    return Color.BLUE
```

## Zwei Zahlenbeispiele zum Nachrechnen

| RGB-Werte | Prüfung für Grün | Ergebnis |
|---|---|---|
| (40, 46, 8) | 100 × 46 = 4600
115 × 40 = 4600 | Gleichstand. Die Gelbregel greift. |
| (40, 47, 8) | 100 × 47 = 4700
115 × 40 = 4600 | 4700 ist grösser als 4600. Das ergibt Grün. |

Die Grünregel verlangt ausdrücklich mehr als 115 % des stärkeren anderen Kanals. Bei Gelb darf Grün höchstens 115 % von Rot erreichen. Darum kann derselbe Messwert nie beide Bedingungen erfüllen.

main.py    /    Zeilen 205–209

```python
if (red >= MIN_COLOR_VALUE and green >= 25
        and 100 * red <= 125 * green
        and 100 * green <= 115 * red
        and 100 * blue < 55 * min(red, green)):
    return Color.YELLOW
```

## Was bedeutet «10/10 gleich»?

Beim Test mit der rechten Taste ordnet das Programm den Mittelwert einer Farbe zu. Danach zählt es, wie viele Einzelmessungen dieselbe Einstufung erhielten. Auch zehn gleiche Messungen können falsch sein. Vergleicht den Namen mit dem Blatt. «Max» zeigt den längsten Zugriff. Ab 15 ms erscheint «Langsam». Vor der Fahrt erneut testen.

# Wann darf der erste Ton erklingen?

Rot löst sofort die Bremse aus. Gelb nach Grün braucht 4 mm Bestätigung. Erst nach der Prüfung von Rädern und Farbe darf der EV3 den Treffer speichern.

main.py    /    Zeilen 575–583

```python
if color is not None:
    brake(robot, left, right)
    wait_for_standstill(left, right, phase)
    if monitor is not None:
        monitor.check(phase.check(), stopped=True)
        guard.progress(now, distance)
        guard.last_time = None
        monitor = None
    guard.check()
```

**Neue Farbe**   signs.last speichert das letzte Schild. Ein bereits bestätigtes Grün löst auf demselben Blatt keine weiteren Stopps aus. Zwischen den vier Blättern braucht es deshalb keine weisse Lücke.

**Bremsen**   brake beendet den Fahrbefehl und bremst beide Motoren einzeln. wait_for_standstill liest danach die Drehzahl und, bei gemeldetem Stillstand, beide Winkel.

main.py    /    Zeilen 306–313

```python
still = left_motor.speed() == 0 and right_motor.speed() == 0
angles = (read_angle(left_motor), read_angle(right_motor)) if still else None
if phase.check() >= deadline:
    raise StopRun("Raeder pruefen")
if still and angles == previous:
    return
previous = angles
phase.pause(POLL_MS)
```

**Neue Prüfung**   previous speichert das letzte Winkelpaar. Zwei Meldungen von 0°/s reichen nur dann, wenn die Winkel dabei gleich bleiben. Bei erneuter Bewegung beginnt der Vergleich von vorn. Nach 500 ms ohne Bestätigung bricht der EV3 ab.

## Was passiert an einer Papierkante?

confirm_color prüft die erste Vermutung im Stand mit bis zu drei weiteren Messungen. Zwei passende Werte müssen direkt aufeinanderfolgen. Rot hat Vorrang. Bei unbestätigtem Rot im Stand endet der Lauf mit «Rot unklar».

| Nach dem ersten Rotverdacht | Reaktion bei der Bestätigung |
|---|---|
| Rot, neutral, Rot | Keine Bestätigung. Der EV3 misst erneut. |
| Neutral, Rot, Rot | Rot bestätigt. Der EV3 bleibt stehen und spielt das Finale. |

Der Stoppbefehl kommt vor der Musik. Wie weit der Roboter mechanisch ausrollt, lässt sich erst auf dem Boden messen.

# Wie stoppt der EV3 mitten im Ton?

Die Klasse Phase verwaltet eine Uhr und prüft die untere Taste. Erkennt sie einen Abbruch, beendet die Ausnahme StopRun auch eine verschachtelte Folge von Funktionsaufrufen.

main.py    /    Zeilen 72–77

```python
def check(self):
    if Button.DOWN in ev3.buttons.pressed():
        raise StopRun("Abgebrochen")
    now = self.clock.time()
    if self.limit is not None and now >= self.limit:
        raise StopRun(self.message)
```

## Zeit in kleinen Schritten prüfen

phase.pause teilt Wartezeiten in Schritte von höchstens 10 ms. Bleiben beim Kurslimit noch 6 ms übrig, wartet der Code höchstens diese 6 ms. Display, Sensor und Betriebssystem können die tatsächliche Reaktion verzögern.

| Phase | Zeitgrenze | Bei Überschreitung |
|---|---|---|
| Kurs | 20 s mit Drehung | Bremsen, kein Finale |
| Drehung | 12 s pro Drehung | Bremsen, kein Finale |
| Stillstand prüfen | 500 ms pro Prüfung | «Raeder pruefen» |

## Wozu dient finally?

main.py    /    Zeilen 238–246

```python
def play_tone(frequency, duration, phase):
    phase.check()
    try:
        # EV3 Pybricks 2.0 startet den Ton mit negativer Dauer sofort.
        ev3.speaker.beep(frequency, -1)
        phase.pause(duration)
    finally:
        # Auch bei Abbruch oder Zeitlimit den Dauerton beenden.
        ev3.speaker.beep(frequency, 0)
```

Mit der Dauer −1 startet der Ton und das Programm kann sofort weiterarbeiten. Die Pause übernimmt die Zeitmessung. Der finally-Block schaltet den Ton bei normalem Ende und bei einem Abbruch aus.

main.py    /    Zeilen 620–625

```python
phase = Phase(COURSE_TIMEOUT, "Kurs: Zeitlimit")
try:
    try:
        return follow_signs(robot, left, right, sensor, phase)
    finally:
        brake(robot, left, right)
```

Bei einem Fehler oder Abbruch bremst finally beide Räder, bevor main den Grund anzeigt.

# Wie dreht der EV3 genau eine Runde?

Bei Blau beginnt die Drehung relativ zur aktuellen Richtung. Das Programm berechnet laufend, wie viele Grad bis zum Ziel fehlen.

main.py    /    Zeilen 537–547

```python
phase.check()
turned = read_angle(robot) - start
remaining = TARGET_TURN_ANGLE - turned
if remaining <= 0:
    break
monitor.check(phase.check(), turn_angle=turned)
turn_speed = max(18, min(75, remaining * 2))
phase.check()
guard.check()
robot.drive(0, turn_speed)
phase.pause(POLL_MS)
```

**Tempo**   Bei 80° Rest wären 160°/s zu schnell. min begrenzt auf 75°/s. Bei 20° Rest fährt der EV3 mit 40°/s, bei 5° Rest gilt die Untergrenze von 18°/s. Der erste Wert in drive ist 0, damit sich der EV3 auf der Stelle dreht.

**Radkontrolle**   WheelMonitor vergleicht die Wege beider Räder. Bei 56 mm Raddurchmesser und 114 mm Spurbreite braucht jedes Rad für eine volle Drehung etwa 360 × 114 ÷ 56 = 733° in entgegengesetzten Richtungen.

**Grenzen**   Nach dem Bremsen darf die Schätzung höchstens 10° vom Ziel abweichen. Der Vergleich mit den Radwinkeln erkennt widersprüchliche Daten. Rutschen die Reifen, hilft nur der Vergleich mit einer Markierung am Boden.

## Wie entsteht das Finale?

main.py    /    Zeilen 375–380

```python
initials, notes = [], []
for color in colors:
    name, _, motif = color_signal(color)
    initials.append(name[:2])
    notes.append(motif[-1])
return initials, notes
```

name[:2] nimmt die ersten beiden Buchstaben. Der Unterstrich steht für die hier unbenutzte LED. motif[-1] wählt den letzten Ton des Motivs. append hängt ihn an die bisherige Liste an.

| Farbe | Kürzel | Status-LED | Letzter Ton |
|---|---|---|---|
| Grün | GR | Grün | 1047 Hz |
| Gelb | GE | Orange | 659 Hz |
| Blau | BL | Orange | 262 Hz |
| Rot | RO | Rot | 784 Hz |

Nur Rot, Grün und Orange stehen als Statuslicht zur Verfügung. Gelb und Blau unterscheiden sich am Display und durch ihre Tonfolgen.

# Wo entscheidet der EV3, wie er reagiert?

In follow_signs steht die wichtigste Entscheidung der Fahrt. Zu diesem Zeitpunkt hat der EV3 schon gebremst, die Farbe bestätigt und ihr Motiv gespielt.

main.py    /    Zeilen 596–604

```python
if color == Color.RED:
    return colors, phase.check(), last_angle, repeated
if color == Color.GREEN:
    speed = NORMAL_SPEED
elif color == Color.YELLOW:
    speed = SLOW_SPEED
elif color == Color.BLUE:
    last_angle = turn_once(robot, left, right, phase, guard)
    speed = NORMAL_SPEED
```

## Welche Wirkung hat jede Zeile?

**Rot**   return beendet follow_signs sofort. run_course bremst in finally erneut. Danach zeigt play_finale «STOPP ROT» an. Es folgt kein Motorbefehl, selbst wenn noch ein blaues Blatt auf der Strecke liegt.

**Grün**   NORMAL_SPEED ist −160 mm/s. Der nächste Fahrbefehl übernimmt dieses Tempo. Nach einem gelben Blatt beschleunigt der EV3 damit wieder auf die normale Geschwindigkeit.

**Gelb**   SLOW_SPEED ist −100 mm/s. Ändert man den Wert auf −80, dauert die reine Fahrt über 210 mm rechnerisch 2,625 statt 2,1 Sekunden. Der negative Wert hält die Fahrtrichtung bei.

**Blau**   Die Räder drehen gegensinnig. Nach einer vollen Rechtsdrehung prüft der EV3 die Winkel und fährt mit normalem Tempo weiter. Bei 90° würde er die gerade Papierbahn verlassen.

## Warum kann dieselbe Farbe zweimal vorkommen?

signs.last verhindert, dass ein langes Blatt ständig neue Stopps auslöst. Ein anderes bestätigtes Schild oder mindestens 25 mm neutraler Boden geben dieselbe Farbe wieder frei. Die Liste colors speichert Ersttreffer. Bei Wiederholung weicht die Fahrt von der Probe ab.

| Beispiel | Grün, Gelb, Grün, Rot |
|---|---|
| Tempi nach den Schildern | 160, 100, 160 und 0 mm/s |
| Finale | GR GE RO mit 1047, 659 und 784 Hz |

# Wie beweisen wir die Fahrregeln?

Diese Ergebnisse stammen aus dem idealen PC-Modell. Die Kurszeit beginnt nach dem Countdown und endet nach dem roten Signal oder beim Sicherheitsstopp.

| Frage | A   Alle vier Farben | B   Rot vor Blau |
|---|---|---|
| Blätter | Grün, Gelb, Blau, Rot | Rot, Blau, Grün, Gelb |
| Erstes Bremsen auf Rot | 11,645 s ab Kursstart | 0,130 s ab Kursstart |
| Kurszeit | 12,305 s | 0,540 s |
| Rechtsdrehung | 360,07° bei Blau | Keine |
| Finale | GR GE BL RO | Nur RO |

## Was passiert ohne Rot?

Grün, Gelb und Blau lösen weiterhin ihre Regeln aus. Bei einer Wegschätzung von 1050 mm endet der Kurs nach 14,145 s im Modell. Ohne bestätigtes Rot bleibt das Finale aus. CourseGuard vergleicht Weg und Radwinkel. Bei mehr als 12 mm Widerspruch oder über 8 mm Rücklauf bricht der EV3 ab.

## Was können wir im Code zeigen?

**Kreativität · 15 Punkte**   Zeigt score und rehearse ab Zeile 373. Tauscht Grün und Blau. Der erste Ton wechselt von 1047 auf 262 Hz. Die gespeicherte Probe beeinflusst die Verkehrsregeln nicht.

**Kernfunktion und Stopp · 15 Punkte**   Zeigt ab Zeile 576 den Bremsbefehl und ab Zeile 596 die Regeln. Die untere Taste löst in Phase.check einen Abbruch aus. Zeile 624 sichert das Bremsen ab.

**Zwei Testfälle · 10 Punkte**   Vergleicht die beiden Fahrten oben. Begründet, warum das blaue Blatt hinter Rot im zweiten Test keinen Einfluss hat.

**Verständlichkeit · 10 Punkte**   Beginnt in main ab Zeile 673. Erklärt den Unterschied zwischen der letzten erkannten Farbe signs.last und der Liste colors.

## Was habt ihr selbst verbessert?

Nennt je eine echte Beobachtung, eine Änderung und das Resultat der Kontrollfahrt. Prüft besonders die Ausrichtung nach Blau und den Bremsweg auf Rot. Die Seiten 4–6 der Prozessdokumentation enthalten die Messfelder.

Grundlage sind main.py 5.2 A4 und die Protokolle in 3_Tests. Diese Erklärung entstand mit KI-Unterstützung.
