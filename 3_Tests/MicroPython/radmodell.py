"""Eigenstaendiges PC-Modell. Die simulierten Motoren liefern Grad und Grad/s.

Der Zeitverlauf wird aus zwei Radgeschwindigkeiten berechnet. Das Programm
erhaelt nur gerundete Drehgeberwerte. Die Modellparameter sind Annahmen.
"""
from math import pi, cos, sin


class Color:
    GREEN, YELLOW, BLUE, RED, ORANGE = range(1, 6)


class Port:
    B, C, S3 = 1, 2, 3


class Button:
    DOWN, CENTER, RIGHT, LEFT = 0, 1, 2, 3


# Neutraler Boden, Gruen, Gelb, Blau und Rot.
SAMPLES = ((55, 55, 55), (20, 60, 8), (54, 48, 9), (9, 18, 63), (70, 12, 9))
MM_PER_DEG = 56 * pi / 360
TRACK = 114


class Wheel:
    def __init__(self, port):
        self.port = port
        self.position = self.velocity = self.target = 0.0
        self.extra = 0.0
        self.braked = False

    def advance(self, ms):
        # 900 Grad/s² beim Anfahren, einstellbare passive Verzoegerung.
        limit = (brick.deceleration if self.braked else 900) * ms / 1000
        change = max(-limit, min(limit, self.target - self.velocity))
        self.position += (self.velocity + change / 2) * ms / 1000
        if self.braked and self.extra:
            # Zusatzweg ueber mehrere Zeitschritte statt Positionssprung.
            delta = min(abs(self.extra), 0.25 * ms)
            delta = delta if self.extra > 0 else -delta
            self.position += delta
            self.extra -= delta
        self.velocity += change

    def distance(self):
        return round(-brick.distance())

    def angle(self):
        return round(self.position)

    def speed(self):
        if self.extra:
            return 250 if self.extra > 0 else -250
        return round(self.velocity)

    def brake(self):
        assert not brick.active
        self.target = 0
        self.braked = True


class EV3Brick:
    def __init__(self):
        global brick
        brick = self
        self.buttons = self.light = self.screen = self.speaker = self

    def setup(self, sequence, width=210, slowdown=3000, cancel=None, menu=False, drag=1, overrun=0,
              plan=(), angle_fault=None):
        self.released = False
        self.x = self.y = 0.0
        self.plan, self.angle_fault = plan, angle_fault
        self.drag, self.overrun = drag, overrun
        self.sequence, self.width = sequence, width
        self.deceleration, self.cancel, self.menu = slowdown, cancel, menu
        self.wheels, self.lines, self.notes = {}, [], []
        self.active = self.sound = self.overlap = False
        self.now = self.starts = 0
        self.stop_at = None

    def distance(self):
        return -sum(w.position for w in self.wheels.values()) * MM_PER_DEG / 2

    def heading(self, quantized=False):
        left, right = self.wheels[Port.B], self.wheels[Port.C]
        delta = left.angle()-right.angle() if quantized else left.position-right.position
        return delta * 28 / TRACK

    def moving(self):
        return any(abs(w.velocity) > 0.5 or w.extra for w in self.wheels.values())

    def pressed(self):
        if not self.released:
            self.released = True
            return []
        if self.cancel is not None and self.now >= self.cancel:
            return [Button.DOWN]
        if self.plan and self.now < 4400:
            if self.now < 3200 and self.now % 800 < 130:
                return [Button.LEFT]
            return []
        if self.menu:
            return [Button.RIGHT] if self.now < 100 else []
        return [Button.CENTER]

    def beep(self, frequency, duration):
        self.sound = duration != 0
        if self.sound:
            if self.active or self.moving():
                self.overlap = True
            self.notes.append(frequency)

    def on(self, color):
        assert color in (Color.GREEN, Color.ORANGE, Color.RED)

    def off(self):
        pass

    def clear(self):
        wait(4)

    def print(self, text):
        self.lines.append(text)
        wait(6)


def Motor(port):
    assert port in (Port.B, Port.C) and port not in brick.wheels
    brick.wheels[port] = Wheel(port)
    return brick.wheels[port]


class ColorSensor:
    def __init__(self, port):
        assert port == Port.S3

    def rgb(self):
        if brick.plan and brick.now < 3200:
            sample = SAMPLES[brick.plan[brick.now // 800]]
            wait(7)
            return sample
        if brick.menu:
            return (40.0, 46.2, 8.0)
        # S3 sitzt im Modell 84 mm vor der Achse in Fahrtrichtung.
        heading = brick.heading() * pi / 180
        x = brick.x + 84 * (cos(heading) - 1) - 20
        lateral = brick.y + 84 * sin(heading)
        half_width = (297 if brick.width == 210 else 210) / 2
        i = int(x // brick.width)
        wait(7)
        if abs(lateral) <= half_width and 0 <= i < len(brick.sequence):
            return SAMPLES[brick.sequence[i]]
        return SAMPLES[0]


class DriveBase:
    def __init__(self, left, right, diameter, track):
        assert (left.port, right.port, diameter, track) == (Port.B, Port.C, 56, TRACK)
        self.left, self.right = left, right

    def drive(self, speed, rate):
        if brick.sound:
            brick.overlap = True
        if not brick.active:
            brick.starts += 1
        brick.active = True
        self.left.braked = self.right.braked = False
        self.left.target = (speed / MM_PER_DEG + rate * TRACK / 56) * brick.drag
        self.right.target = speed / MM_PER_DEG - rate * TRACK / 56

    def distance(self):
        return round(-brick.distance())

    def angle(self):
        heading = round(brick.heading(True))
        if brick.angle_fault == 'stuck':
            return 0
        if brick.angle_fault == 'jump' and heading > 15:
            return 360
        return heading

    def stop(self):
        if self.left.target > 0 and self.right.target < 0:
            # Getrennter Fehlerfall: zusaetzliche Raddrehung beim Bremsen.
            extra = brick.overrun * TRACK / 56
            self.left.extra = extra
            self.right.extra = -extra
        brick.active = False
        self.left.target = self.right.target = 0
        brick.stop_at = brick.now


class StopWatch:
    def __init__(self):
        self.start = brick.now

    def time(self):
        return brick.now - self.start


def wait(ms):
    while ms > 0:
        step = min(2, ms)
        old = brick.distance()
        initial = brick.heading()
        for wheel in brick.wheels.values():
            wheel.advance(step)
        arc = brick.distance() - old
        middle = (initial + brick.heading()) * pi / 360
        brick.x += arc * cos(middle)
        brick.y += arc * sin(middle)
        brick.now += step
        ms -= step
        if brick.now > 35000:
            raise SystemExit("Modellzeit ueberschritten")
