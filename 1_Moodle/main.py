#!/usr/bin/env pybricks-micropython
# Team: Teodors Babins, Jeremias Bienz
# Projekt: Farbpartitur - musikalischer Verkehrszeichen-Assistent (B.4).
# S3 voraus: Gruen normal, Gelb langsam, Blau 360 Grad rechts, Rot Endstopp.
# Vier A4 quer ab 2 cm vor Gruen. Platz um die Drehachse und 2 m Boden frei halten.
# Test A: Gruen, Gelb, Blau, Rot -> 160, 100 mm/s, eine Rechtsrunde, vier Toene nach sicherem Stopp.
# Test B: Rot zuerst -> sofort bremsen, kein weiterer Fahrbefehl.
# Ohne Rot stoppen Weg- oder Zeitlimit. Schwellen und Spurbreite real pruefen.
# Ports: Motor links B, Motor rechts C, Farbsensor nach unten S3
# Mitte: Start. Rechts: S3-Test. Links: Musikprobe im Stand. Unten: Abbruch.
# Optional: vier Blaetter mit Links einlesen, Rot zuletzt. Nach der Fahrt
# vergleicht play_finale die erkannte mit der vorher gehoerten Reihenfolge.
# KI: Copilot fuer die Erstfassung, ChatGPT/Codex fuer Erweiterungen, Korrekturen und PC-Tests.
# Version: 5.2 A4. Das Display zeigt beim Start BEREIT 5.2 A4.
# Aufbau: main initialisiert die Hardware und startet run_course.
# follow_signs setzt Regeln um. turn_once dreht bei Blau. Phase prueft Zeit und Abbruch.
# Bibliothek: Pybricks EV3 MicroPython. Schwellenwerte am Roboter pruefen.

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, ColorSensor
from pybricks.parameters import Port, Button, Color
from pybricks.robotics import DriveBase
from pybricks.tools import StopWatch, wait


ev3 = EV3Brick()
WHEEL_DIAMETER = 56  # mm
AXLE_TRACK = 114     # mm
NORMAL_SPEED = -160  # mm/s, rueckwaerts
SLOW_SPEED = -100
MAX_DISTANCE = 1050  # mm ab Start, bis Rot 650 mm quer oder 911 mm hoch
COURSE_TIMEOUT = 20000  # ms inklusive Drehung, Melodien und Blinkzeiten
TURN_TIMEOUT = 12000    # zusaetzliche Obergrenze je Drehung
TARGET_TURN_ANGLE = 360
INFINITY = float("inf")
POLL_MS = 10
MAX_RGB_MS = 15  # bei laengerer Abfrageluecke waehrend der Fahrt anhalten
MAX_BACKTRACK_MM = 8  # Ruecklauf auch ueber mehrere Bremsungen begrenzen
MAX_ODOMETRY_GAP = 12  # mm zwischen Fahrbasis und mittlerem Radweg
REARM_MM = 25  # zwei Druckraender zu je 10 mm bleiben ein Schild
YELLOW_EDGE_MM = 4  # Mischfarbe zwischen Gruen und Rot ausfiltern
MIN_COLOR_VALUE = 30
PROGRESS_MS = 600  # beide Raeder muessen sich bei Fahrbefehl bewegen
MIN_PROGRESS_DEG = 3
DIRECTION_MS = 100
REVERSE_TOLERANCE_DEG = 12  # Spiel beim Anfahren zulassen
MAX_WHEEL_GAP = 32  # Grad am Rad, ca. 16 mm Unterschied pro Fahrabschnitt
TURN_TOLERANCE = 10  # Grad am Fahrzeug, am Aufbau pruefen
MAX_ANGLE_GAP = 12  # Grad Unterschied zwischen Fahrbasis und Radrechnung
REPORT_MS = 4000
BLINK_MS = 40
BRAKE_TIMEOUT = 500  # ms bis zum bestaetigten Stillstand

# Frequenzen in Hz. Der letzte Ton jeder Melodie dauert doppelt so lange.
RED_NOTES = (523, 659, 784)
YELLOW_NOTES = (523, 587, 659)
GREEN_NOTES = (523, 659, 784, 1047)
BLUE_NOTES = (392, 330, 262)


class StopRun(Exception):
    """Bricht auch verschachtelte Wartezeiten ab."""


class Phase:
    def __init__(self, limit=None, message="Zeitlimit"):
        self.clock = StopWatch()
        self.limit = limit
        self.message = message
        self.turn_start = None

    def check(self):
        if Button.DOWN in ev3.buttons.pressed():
            raise StopRun("Abgebrochen")
        now = self.clock.time()
        if self.limit is not None and now >= self.limit:
            raise StopRun(self.message)
        if self.turn_start is not None and now - self.turn_start >= TURN_TIMEOUT:
            raise StopRun("Drehung: Zeitlimit")
        return now

    def pause(self, duration):
        # Nie laenger als bis zum Phasenende oder zur naechsten Tastenabfrage.
        end = self.check() + duration
        if self.limit is not None:
            end = min(end, self.limit)
        while True:
            remaining = end - self.check()
            if remaining <= 0:
                return
            wait(min(POLL_MS, remaining))


def read_angle(device):
    # NaN und unendliche Werte duerfen keine Drehung steuern.
    value = device.angle()
    if type(value) not in (int, float) or not -INFINITY < value < INFINITY:
        raise StopRun("Winkel ungueltig")
    return value


class WheelMonitor:
    """Kontrolliert die beiden Drehgeber nur bei aktiver Fahrt."""

    def __init__(self, left, right, phase, turning=False):
        # Rueckwaerts laufen beide Motoren negativ. Rechtsdrehung: B positiv, C negativ.
        self.left_sign = 1 if turning else -1
        self.left = left
        self.right = right
        self.left_start = read_angle(left)
        self.right_start = read_angle(right)
        self.peak_left = self.peak_right = 0
        self.last_left = self.last_right = 0
        now = phase.check()
        self.next_check = now + PROGRESS_MS
        self.direction_check = now + DIRECTION_MS

    def check(self, now, stopped=False, turn_angle=None):
        if not stopped and now < min(self.direction_check, self.next_check):
            return
        self.direction_check = now + DIRECTION_MS
        # Die Vorzeichen machen beide erwarteten Radwege positiv.
        left = self.left_sign * (read_angle(self.left) - self.left_start)
        right = self.right_start - read_angle(self.right)
        self.check_direction(left, right)
        self.check_progress(left, right, now, stopped)
        if turn_angle is not None:
            self.check_turn(left, right, turn_angle, stopped)

    def check_direction(self, left, right):
        # Vom weitesten Punkt aus messen. Sonst kann vorheriger Fortschritt
        # einen Richtungswechsel bis zur naechsten Blockadepruefung verdecken.
        self.peak_left = max(self.peak_left, left)
        self.peak_right = max(self.peak_right, right)
        if max(self.peak_left - left, self.peak_right - right) > REVERSE_TOLERANCE_DEG:
            raise StopRun("Richtung pruefen")

    def check_progress(self, left, right, now, stopped):
        gap = abs(left - right)
        if not stopped and (now >= self.next_check or gap > MAX_WHEEL_GAP):
            if left - self.last_left < (MIN_PROGRESS_DEG if now >= self.next_check else 1):
                raise StopRun("Motor B blockiert")
            if right - self.last_right < (MIN_PROGRESS_DEG if now >= self.next_check else 1):
                raise StopRun("Motor C blockiert")
            self.last_left, self.last_right = left, right
            self.next_check = now + PROGRESS_MS
        if gap > MAX_WHEEL_GAP:
            raise StopRun("Radwege ungleich")

    def check_turn(self, left, right, angle, stopped):
        # Die Fahrbasis und unsere Rechnung nutzen dieselben Drehgeber.
        # Ein Widerspruch ist erkennbar, gemeinsamer Schlupf dagegen nicht.
        if stopped and abs(angle - TARGET_TURN_ANGLE) > TURN_TOLERANCE:
            raise StopRun("Winkel " + str(round(angle)) + " Grad")
        estimate = (left + right) * WHEEL_DIAMETER / (2 * AXLE_TRACK)
        if abs(estimate - angle) > MAX_ANGLE_GAP:
            raise StopRun("Winkel pruefen")


def print_line(text, phase):
    # Auch zwischen langsamen Displayzugriffen Abbruch und Zeit pruefen.
    phase.check()
    ev3.screen.print(text)
    phase.check()


def display(title, text, led, phase=None):
    ev3.light.on(led)
    ev3.screen.clear()
    if phase is None:
        ev3.screen.print(title)
        ev3.screen.print(text)
    else:
        print_line(title, phase)
        print_line(text, phase)


def read_rgb(sensor):
    """S3 liefert drei Reflexionswerte in Prozent (Pybricks EV3 2.0)."""
    try:
        red, green, blue = sensor.rgb()
    except (TypeError, ValueError, OSError):
        raise StopRun("S3 pruefen")
    for channel in (red, green, blue):
        if type(channel) not in (int, float) or not 0 <= channel <= 100:
            raise StopRun("S3 pruefen")
    return red, green, blue


def detect_color_by_rgb(rgb_values):
    red, green, blue = rgb_values
    if max(red, green, blue) < MIN_COLOR_VALUE:
        return None

    # Verhaeltnisse ohne Division vergleichen, auch wenn ein Kanal null ist.
    # Rot > 125 %, Gruen > 115 % des jeweils staerksten anderen Kanals.
    if 100 * red > 125 * max(green, blue):
        return Color.RED
    if 100 * green > 115 * max(red, blue):
        return Color.GREEN
    if 100 * blue > 120 * red and 100 * blue > 110 * green:
        return Color.BLUE

    # Gelb braucht aehnlich viel Rot und Gruen und wenig Blau.
    if (red >= MIN_COLOR_VALUE and green >= 25
            and 100 * red <= 125 * green
            and 100 * green <= 115 * red
            and 100 * blue < 55 * min(red, green)):
        return Color.YELLOW
    return None


def confirm_color(sensor, candidate, phase):
    # Der erste Treffer hat bereits die Bremse ausgeloest. Im Stand
    # muessen zwei aufeinanderfolgende Messungen dazu passen.
    previous = None
    red_at_rest = False
    for _ in range(3):
        phase.pause(POLL_MS)
        rgb = read_rgb(sensor)
        phase.check()
        current = detect_color_by_rgb(rgb)
        # Beim Bremsen kann S3 bereits Rot erreichen. Rot hat dann Vorrang.
        if current == Color.RED:
            red_at_rest = True
            if previous == Color.RED:
                return Color.RED, rgb
        elif not red_at_rest and current == previous and current == candidate:
            return current, rgb
        previous = current
    # Ein isolierter Fehlwert in Fahrt ist tolerierbar. Bei Rot im Stand
    # darf ein widerspruechliches Ergebnis keine Fahrt oder Drehung freigeben.
    if red_at_rest:
        raise StopRun("Rot unklar")
    return None, None


def play_tone(frequency, duration, phase):
    phase.check()
    try:
        # EV3 Pybricks 2.0 startet den Ton mit negativer Dauer sofort.
        ev3.speaker.beep(frequency, -1)
        phase.pause(duration)
    finally:
        # Auch bei Abbruch oder Zeitlimit den Dauerton beenden.
        ev3.speaker.beep(frequency, 0)


def play_melody(notes, phase, beat=55):
    for index, frequency in enumerate(notes):
        duration = beat * 2 if index == len(notes) - 1 else beat
        play_tone(frequency, duration, phase)


def color_signal(color):
    # Name, verfuegbare Status-LED und Motiv pro Farbe.
    if color == Color.RED:
        return "ROT", Color.RED, RED_NOTES
    if color == Color.GREEN:
        return "GRUEN", Color.GREEN, GREEN_NOTES
    if color == Color.YELLOW:
        return "GELB", Color.ORANGE, YELLOW_NOTES
    if color == Color.BLUE:
        return "BLAU", Color.ORANGE, BLUE_NOTES
    raise ValueError("Unbekannte Farbe")


def rounded_rgb(rgb):
    """Kurze Anzeige. Fuer die Erkennung bleiben die Rohwerte erhalten."""
    return tuple(int(value + 0.5) for value in rgb)


def celebrate_color(color, count, rgb, phase):
    name, led, notes = color_signal(color)
    display("FARBE " + str(count) + "/4", name, led, phase)
    print_line("RGB " + str(rounded_rgb(rgb)), phase)
    play_melody(notes, phase)
    for _ in range(2):
        ev3.light.off()
        phase.pause(BLINK_MS)
        ev3.light.on(led)
        phase.pause(BLINK_MS)
    if count == 4 and color == Color.RED:
        display("ALLE 4!", "Farben-Meister", Color.RED, phase)
        play_melody(GREEN_NOTES, phase, 50)


def brake(robot, left_motor, right_motor):
    # Erst die Fahrbasis freigeben, dann beide Motoren einzeln bremsen.
    try:
        robot.stop()
    finally:
        try:
            left_motor.brake()
        finally:
            right_motor.brake()


def wait_for_standstill(left_motor, right_motor, phase):
    # Beide Motoren muessen zweimal 0 Grad/s melden. Zusaetzlich duerfen
    # sich die Winkel zwischen diesen beiden Messungen nicht veraendern.
    deadline = phase.check() + BRAKE_TIMEOUT
    previous = None
    while True:
        phase.check()
        still = left_motor.speed() == 0 and right_motor.speed() == 0
        angles = (read_angle(left_motor), read_angle(right_motor)) if still else None
        if phase.check() >= deadline:
            raise StopRun("Raeder pruefen")
        if still and angles == previous:
            return
        previous = angles
        phase.pause(POLL_MS)


def sample_sheet(sensor, phase, title="S3 TEST"):
    """Zehn Messungen mit derselben Farbregel wie bei der Fahrt."""
    display(title, "Blatt stillhalten", Color.ORANGE, phase)
    samples = []
    slowest = 0
    for _ in range(10):
        phase.pause(50)
        before = phase.check()
        rgb = read_rgb(sensor)
        slowest = max(slowest, phase.check() - before)
        samples.append(rgb)
    average = tuple(sum(values) / len(samples) for values in zip(*samples))
    color = detect_color_by_rgb(average)
    hits = sum(1 for rgb in samples if detect_color_by_rgb(rgb) == color)
    return color, rounded_rgb(average), hits, slowest


def test_sheet(sensor):
    phase = Phase()
    color, average, hits, slowest = sample_sheet(sensor, phase)
    name = "NEUTRAL" if color is None else color_signal(color)[0]
    # Gruen bedeutet nur eine einheitliche Einstufung. Den Farbnamen selbst vergleichen.
    too_slow = slowest >= MAX_RGB_MS
    led = Color.GREEN if hits == 10 and not too_slow else Color.ORANGE
    display("S3 " + name, str(average), led, phase)
    print_line(str(hits) + "/10 gleich", phase)
    label = "Langsam " if too_slow else "Max "
    print_line(label + str(slowest) + " ms", phase)
    print_line("Rechts: neu", phase)
    print_line("Mitte: zurueck", phase)


def menu_button():
    while True:
        buttons = ev3.buttons.pressed()
        if Button.DOWN in buttons:
            raise StopRun("Abgebrochen")
        if Button.RIGHT in buttons:
            return Button.RIGHT
        if Button.LEFT in buttons:
            return Button.LEFT
        if Button.CENTER in buttons and len(buttons) == 1:
            return Button.CENTER
        wait(POLL_MS)


def wait_for_release():
    # Eine gehaltene Taste darf nach dem Test keine Fahrt ausloesen.
    while True:
        buttons = ev3.buttons.pressed()
        if Button.DOWN in buttons:
            raise StopRun("Abgebrochen")
        if not buttons:
            return
        wait(POLL_MS)


def score(colors):
    """Probe und Fahrt verwenden dieselben Kuerzel und Schlussnoten."""
    initials, notes = [], []
    for color in colors:
        name, _, motif = color_signal(color)
        initials.append(name[:2])
        notes.append(motif[-1])
    return initials, notes


def rehearse(sensor):
    """Links liest ein Blatt. Mitte verwirft die Probe. Keine Motorbefehle."""
    phase = Phase()
    planned = []
    while True:
        color, _, hits, _ = sample_sheet(sensor, phase, "MUSIKPROBE S3")
        if color is None or hits != 10:
            message = "Blatt pruefen"
        elif color in planned:
            message = "Schon dabei"
        elif color == Color.RED and len(planned) < 3:
            message = "Rot zuletzt"
        else:
            planned.append(color)
            message = "OK " + color_signal(color)[0]

        initials, notes = score(planned)
        if len(planned) == 4:
            display("MUSIKPROBE", " ".join(initials), Color.GREEN, phase)
            play_melody(notes, phase, 150)
            wait_for_release()
            return planned

        display("PROBE " + str(len(planned)) + "/4", message, Color.ORANGE, phase)
        print_line(" ".join(initials), phase)
        print_line("Links: Blatt", phase)
        print_line("Mitte: loeschen", phase)
        wait_for_release()
        while True:
            choice = menu_button()
            if choice == Button.LEFT:
                break
            wait_for_release()
            if choice == Button.CENTER:
                return []


def wait_for_start(sensor):
    """Eine Probe ist optional. Erst Mitte im Startmenue startet den Countdown."""
    planned = []
    wait_for_release()  # Starttaste des EV3-Launchers nicht als Fahrbefehl lesen
    while True:
        display("BEREIT 5.2 A4", "Mitte: Start", Color.ORANGE)
        ev3.screen.print("Rechts: S3-Test")
        ev3.screen.print("Links: Probe")
        ev3.screen.print("Unten: Abbruch")
        if planned:
            ev3.screen.print(" ".join(score(planned)[0]))
        choice = menu_button()
        if choice == Button.CENTER:
            break
        if choice == Button.LEFT:
            planned = rehearse(sensor)
            continue

        while True:
            test_sheet(sensor)
            wait_for_release()
            choice = menu_button()
            while choice == Button.LEFT:
                wait_for_release()
                choice = menu_button()
            if choice == Button.CENTER:
                wait_for_release()
                break

    countdown = Phase()
    for count in range(3, 0, -1):
        display("START", str(count), Color.ORANGE, countdown)
        countdown.pause(800)
    play_tone(550, 100, countdown)
    return planned


class CourseGuard:
    """Vergleicht zwei Wegrechnungen aus denselben Drehgebern, auch nach Stopps."""

    def __init__(self, robot, left, right):
        self.robot, self.left, self.right = robot, left, right
        self.origin = self.distance()
        self.initial_sum = read_angle(left) + read_angle(right)
        self.peak_distance = 0
        self.mark = 0
        self.active_ms = 0
        self.last_time = None

    def distance(self):
        value = self.robot.distance()
        if type(value) not in (int, float) or not -INFINITY < value < INFINITY:
            raise StopRun("Weg ungueltig")
        return value

    def check(self):
        distance = self.origin - self.distance()
        # Bei einer Drehung heben sich die beiden Radwege im Mittel auf.
        degrees = self.initial_sum - read_angle(self.left) - read_angle(self.right)
        wheels = degrees * WHEEL_DIAMETER * 3.141593 / 720
        if abs(distance - wheels) > MAX_ODOMETRY_GAP:
            raise StopRun("Weg pruefen")
        if max(abs(distance), abs(wheels)) >= MAX_DISTANCE:
            raise StopRun("Weglimit ohne Rot")
        # Auch kurze Fahrten zwischen verworfenen Treffern zusammen betrachten.
        self.peak_distance = max(self.peak_distance, distance)
        if self.peak_distance - distance > MAX_BACKTRACK_MM:
            raise StopRun("Richtung pruefen")
        return distance

    def progress(self, now, distance):
        # Kurze Fahrversuche zusammenzaehlen, Standzeiten nicht mitrechnen.
        if self.last_time is not None:
            self.active_ms += now - self.last_time
        self.last_time = now
        if distance >= self.mark + 2:
            self.mark = distance
            self.active_ms = 0
        elif self.active_ms >= PROGRESS_MS:
            raise StopRun("Kein Fortschritt")


class SignFilter:
    def __init__(self):
        self.last = None
        self.neutral_start = None
        self.yellow_start = None

    def candidate(self, color, distance):
        if color != Color.YELLOW:
            self.yellow_start = None
        if color is None:
            if self.neutral_start is None:
                self.neutral_start = distance
            elif distance - self.neutral_start >= REARM_MM:
                self.last = None
            return None
        if color == self.last:
            self.neutral_start = None
            return None
        # Gruen und Rot koennen am Blattrand kurz wie Gelb aussehen.
        # Rot selbst bleibt immer sofort bremswirksam.
        if color == Color.YELLOW and self.last == Color.GREEN:
            if self.yellow_start is None:
                self.yellow_start = distance
            if distance - self.yellow_start < YELLOW_EDGE_MM:
                return None
        return color


def turn_once(robot, left, right, phase, guard):
    """Bei Blau nach rechts drehen und die gerade Spur wieder aufnehmen."""
    phase.turn_start = phase.check()
    display("BLAU DREHUNG", "360 Grad rechts", Color.ORANGE, phase)
    start = read_angle(robot)
    monitor = WheelMonitor(left, right, phase, turning=True)
    while True:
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

    brake(robot, left, right)
    wait_for_standstill(left, right, phase)
    angle = read_angle(robot) - start
    monitor.check(phase.check(), stopped=True, turn_angle=angle)
    phase.turn_start = None
    return round(angle)


def follow_signs(robot, left, right, sensor, phase):
    """Jedes Schild steuert die Fahrt. Jede Farbe liefert nur eine Schlussnote."""
    guard = CourseGuard(robot, left, right)
    signs = SignFilter()
    speed = NORMAL_SPEED
    colors = []
    repeated = False
    last_angle = None
    monitor = None
    display("RUECKWAERTS", "Suche Zeichen", Color.GREEN, phase)
    while True:
        distance = guard.check()
        before = phase.check()
        rgb = read_rgb(sensor)
        now = phase.check()
        if monitor is not None and now - before >= MAX_RGB_MS:
            raise StopRun("S3 zu langsam")
        color = signs.candidate(detect_color_by_rgb(rgb), distance)
        if color is not None:
            brake(robot, left, right)
            wait_for_standstill(left, right, phase)
            if monitor is not None:
                monitor.check(phase.check(), stopped=True)
                guard.progress(now, distance)
                guard.last_time = None
                monitor = None
            guard.check()
            color, confirmed = confirm_color(sensor, color, phase)
            if color is None:
                continue
            signs.last = color
            signs.neutral_start = None
            if color in colors:
                repeated = True
            else:
                colors.append(color)
            celebrate_color(color, len(colors), confirmed, phase)

            # Verkehr hat Vorrang. Nach bestaetigtem Rot ist die Fahrt beendet.
            if color == Color.RED:
                return colors, phase.check(), last_angle, repeated
            if color == Color.GREEN:
                speed = NORMAL_SPEED
            elif color == Color.YELLOW:
                speed = SLOW_SPEED
            elif color == Color.BLUE:
                last_angle = turn_once(robot, left, right, phase, guard)
                speed = NORMAL_SPEED
            display("RUECKWAERTS", str(-speed) + " mm/s", Color.GREEN, phase)
            continue

        if monitor is None:
            monitor = WheelMonitor(left, right, phase)
            phase.check()
            guard.progress(phase.check(), guard.check())
            robot.drive(speed, 0)
        else:
            monitor.check(phase.check())
            guard.progress(now, guard.check())
        phase.pause(POLL_MS)


def run_course(robot, left, right, sensor):
    phase = Phase(COURSE_TIMEOUT, "Kurs: Zeitlimit")
    try:
        try:
            return follow_signs(robot, left, right, sensor, phase)
        finally:
            brake(robot, left, right)
    except Exception:
        # Motoren sind bereits gebremst. Auch bei gehaltener Taste nachpruefen.
        # Eine fehlende Bestaetigung hat Vorrang vor der urspruenglichen Meldung.
        wait_for_standstill(left, right, StopCheck())
        raise


class StopCheck:
    """Nur nach dem Bremsbefehl. Die 500-ms-Grenze bleibt wirksam."""
    def __init__(self):
        self.clock = StopWatch()

    def check(self):
        return self.clock.time()

    def pause(self, duration):
        wait(duration)


def play_finale(colors, course_ms, angle, repeated, planned, phase):
    """Nur die tatsaechliche Fahrt bestimmt die Schlussmelodie."""
    initials, notes = score(colors)
    same_order = colors == planned and not repeated
    status = Color.RED
    display("STOPP ROT", "Farben: " + str(len(colors)) + "/4", status, phase)
    print_line("Kurs: " + str(course_ms) + " ms", phase)
    print_line(" ".join(initials), phase)
    print_line("Ohne Drehung" if angle is None else "Blau ca. " + str(angle), phase)
    if len(colors) < 4:
        missing = [name for name in ("GR", "GE", "BL") if name not in initials]
        print_line("Fehlt: " + " ".join(missing), phase)
    elif planned:
        print_line("Probe stimmt" if same_order else "Andere Folge", phase)
    play_melody(notes, phase, 150)
    phase.pause(6000)


def report_stop(title, reason):
    # Erst nach Ende der Motorbefehle. Unten schliesst die Meldung.
    print(title, reason)
    display(title, reason, Color.RED)
    try:
        Phase().pause(REPORT_MS)
    except StopRun:
        return


def main():
    step = "Motor B"
    try:
        left_motor = Motor(Port.B)
        step = "Motor C"
        right_motor = Motor(Port.C)
        step = "Farbsensor S3"
        sensor = ColorSensor(Port.S3)
        step = "Fahrbasis"
        robot = DriveBase(left_motor, right_motor, WHEEL_DIAMETER, AXLE_TRACK)

        step = "Start"
        planned = wait_for_start(sensor)
        step = "Fahrt"
        colors, course_ms, angle, repeated = run_course(robot, left_motor, right_motor, sensor)
        step = "Abschluss"
        play_finale(colors, course_ms, angle, repeated, planned, Phase())
    except StopRun as reason:
        report_stop("STOPP", str(reason))
    except Exception as error:
        report_stop("FEHLER", step)
        print(step, ":", repr(error))


if __name__ == "__main__":
    main()
