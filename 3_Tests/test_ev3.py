"""PC-Test mit virtueller Zeit und modellierten Motoren. Keine EV3-Verbindung."""
from pathlib import Path
from math import pi
from itertools import permutations, product
from types import ModuleType, SimpleNamespace
from unittest.mock import patch
import contextlib
import io
import runpy
import sys
import unittest


HERE = Path(__file__).resolve().parent
MAIN = HERE.parent / "1_Moodle" / "main.py"
OLD = HERE / "Vergleich" / "Altversion_nur_zum_Vergleich.txt"
RGB = {"GRUEN": (20, 60, 8), "GELB": (54, 48, 9),
       "BLAU": (9, 18, 63), "ROT": (70, 12, 9), "-": (55, 55, 55)}
ORDER = ["GRUEN", "GELB", "BLAU", "ROT"]
CLOSE = [(20 + 30*i, 30, c) for i, c in enumerate(ORDER)]
WIDE = [(20 + 75*i, 30, c) for i, c in enumerate(ORDER)]
Color = SimpleNamespace(RED="ROT", GREEN="GRUEN", BLUE="BLAU",
                        YELLOW="GELB", ORANGE="ORANGE")


class Simulation:
    def __init__(self, course=CLOSE, down=None, stalled=False, fault=None):
        self.now = 0
        self.position = self.rotation = 0.0
        self.speed = self.rate = 0
        self.course = course
        self.down = down
        self.stalled = stalled
        self.fault = fault
        self.log = []
        self.seen = []
        self.first_red = None
        self.red_stop = None
        self.sound = None
        self.max_wait = 0
        self.braked = set()
        self.buttons = self.screen = self.light = self.speaker = self

    def record(self, event, value=None):
        self.log.append((self.now, event, value, self.speed, self.rate))

    def events(self, kind):
        return [row for row in self.log if row[1] == kind]

    def wait(self, ms):
        assert 0 < ms <= 5000
        self.max_wait = max(self.max_wait, ms)
        self.position -= self.speed * ms / 1000
        if not self.stalled:
            self.rotation += self.rate * ms / 1000
        self.now += ms
        if self.now > 40000:
            raise SystemExit("Programm laeuft zu lange")

    def pressed(self):
        if self.down is not None and self.down <= self.now < self.down + 15:
            return ["DOWN"]
        return ["CENTER"]

    def rgb(self):
        if self.fault == "sensor" and self.position > 5:
            raise OSError("Sensor")
        for start, width, color in self.course:
            if start <= self.position < start + width:
                if color == "ROT" and self.first_red is None:
                    self.first_red = self.position
                    self.record("red")
                return RGB[color]
        return RGB["-"]

    def drive(self, speed, rate):
        self.speed, self.rate = speed, rate
        self.braked.clear()
        self.record("drive")

    def stop(self):
        if self.first_red is not None and self.red_stop is None:
            self.red_stop = self.position
        self.speed = self.rate = 0
        self.record("stop")

    def stop_time(self):
        # Der Zeitpunkt des letzten Bremsbefehls ist von der anschliessenden
        # Anzeige unabhaengig. Beide Motoren muessen gebremst worden sein.
        assert self.braked == {"B", "C"}
        return self.events("brake")[-1][0]

    def motor(self, port):
        def brake():
            self.braked.add(port)
            self.record("brake", port)
        return SimpleNamespace(port=port, brake=brake, angle=lambda: self.encoder(port), speed=lambda: self.wheel_speed(port))

    def encoder(self, port):
        # Modell aus 56 mm Reifendurchmesser und 114 mm Spurbreite.
        side = 1 if port == "B" else -1
        return round(-self.position * 360 / (56 * 3.141593)
                     + side * self.rotation * 114 / 56)

    def wheel_speed(self, port):
        # DriveBase.drive bekommt mm/s und Grad/s. Motor.speed liefert
        # die Drehzahl jeder Achse in Grad/s, auch beim Drehen am Ort.
        forward = self.speed * 360 / (56 * pi)
        turning = (0 if self.stalled else self.rate) * 114 / 56
        return round(forward + (turning if port == "B" else -turning))

    def distance(self):
        return -self.position

    def angle(self):
        return self.rotation

    def print(self, text):
        self.record("text", text)
        if text in ORDER:
            self.seen.append(text)
            self.record("field", (text, set(self.braked)))

    def clear(self):
        pass

    def on(self, led):
        self.record("led", led)

    def off(self):
        self.record("off")

    def beep(self, freq, duration):
        self.sound = freq if duration != 0 else None
        self.record("tone", self.sound)
        if self.fault == "tone" and self.seen and self.sound:
            raise OSError("Lautsprecher")
        if duration > 0:
            self.wait(duration)
            self.sound = None

    def play_notes(self, notes, tempo):
        # Die alte Fassung blockiert fuer die Summe der Notenlaengen.
        for note in notes:
            self.wait(240000 / (tempo * int(note.split("/")[1])))

    released = False

    def keys(self):
        if not self.released:
            self.released = True
            return []
        return self.pressed()

    def run(self, path=MAIN):
        def stopwatch():
            start = self.now
            def reset():
                nonlocal start
                start = self.now
            return SimpleNamespace(time=lambda: self.now-start, reset=reset)

        def drive_base(left, right, diameter, track):
            if path == MAIN and (left.port, right.port, diameter, track) != ("B","C",56,114):
                raise ValueError("Fahrbasis falsch")
            return self

        def sensor(port):
            if port != "S3":
                raise ValueError("Sensorport falsch")
            return self

        if path == MAIN:
            # Der Launcher gibt die Tasten frei, dann folgt die simulierte Eingabe.
            self.buttons = SimpleNamespace(pressed=self.keys)

        modules = {"pybricks": ModuleType("pybricks")}
        def module(name, **members):
            key = "pybricks." + name
            modules[key] = ModuleType(key)
            vars(modules[key]).update(members)
        module("hubs", EV3Brick=lambda: self)
        module("ev3devices", Motor=self.motor, ColorSensor=sensor)
        module("parameters", Color=Color, Port=SimpleNamespace(B="B", C="C", S3="S3"),
               Button=SimpleNamespace(LEFT="LEFT", RIGHT="RIGHT", DOWN="DOWN", CENTER="CENTER"))
        module("robotics", DriveBase=drive_base)
        module("tools", StopWatch=stopwatch, wait=self.wait)
        with patch.dict(sys.modules, modules), contextlib.redirect_stdout(io.StringIO()) as out:
            self.program = runpy.run_path(str(path), run_name="__main__")
        self.console = out.getvalue()
        return self

    def messages(self):
        return [row[2] for row in self.events("text")]


def a4_course(width, margin=0, colors=ORDER):
    # Blattrand bleibt neutral. Die Blaetter selbst stossen direkt aneinander.
    return [(20 + i * width + margin, width - 2 * margin, color)
            for i, color in enumerate(colors)]


class DeadlineSimulation(Simulation):
    # Virtueller Zeitversatz vor dem ersten Fahrbefehl, nur fuer Grenztests.
    def print(self, text):
        super().print(text)
        if text == "Suche Zeichen":
            self.now += 15000


class DelayedA4(Simulation):
    """Zusaetzliche Zeit fuer Anfahren, Radstillstand und Geraetezugriffe."""

    def drive(self, speed, rate):
        if speed and not self.speed:
            self.ramp_start = self.now
        super().drive(speed, rate)

    def wait(self, ms):
        if self.speed:
            # Lineare Beschleunigung ueber 400 ms statt sofortigem Solltempo.
            age = self.now - self.ramp_start
            duration = max(0, min(ms, 400-age))
            self.position += self.speed * duration * (1-(age+duration/2)/400) / 1000
        super().wait(ms)

    def rgb(self):
        value = super().rgb()
        self.wait(7)
        return value

    def print(self, text):
        self.wait(6)
        super().print(text)

    def wheel_speed(self, port):
        if self.speed:
            ramp = min(1, (self.now - self.ramp_start) / 400)
            return round(super().wheel_speed(port) * ramp)
        if self.rate or not self.events("stop"):
            return super().wheel_speed(port)
        # Nach dem Stopp bleibt kurz eine fiktive Restdrehzahl sichtbar.
        age = self.now - self.events("stop")[-1][0]
        return 20 if age < (70 if port == "B" else 120) else 0


class PaperTrack(DelayedA4):
    """Annahmen fuer eine Sensorflaeche und lineares Abbremsen, keine Messdaten."""

    def __init__(self, course, braking_ms, spot_mm):
        super().__init__(course)
        self.braking_ms = braking_ms
        self.spot_mm = spot_mm
        self.coast_start = None
        self.standstill = []

    def stop(self):
        if self.speed:
            self.coast_start = self.now
            self.coast_speed = -self.speed * min(1, (self.now-self.ramp_start)/400)
        super().stop()

    def wait(self, ms):
        if self.coast_start is not None:
            age = self.now - self.coast_start
            dt = min(ms, self.braking_ms-age)
            self.position += self.coast_speed * dt * (1-(age+dt/2)/self.braking_ms)/1000
            if age+dt >= self.braking_ms:
                self.standstill.append(self.position)
                self.coast_start = None
        super().wait(ms)

    def wheel_speed(self, port):
        if self.coast_start is not None:
            fraction = 1 - (self.now - self.coast_start) / self.braking_ms
            return -max(1, round(self.coast_speed * fraction * 360 / (56 * pi)))
        return super().wheel_speed(port)

    def rgb(self):
        # Vereinfacht: gleichmaessige Helligkeit im gesamten Messfleck.
        radius = self.spot_mm / 2
        sample = list(RGB["-"])
        for start, width, name in self.course:
            overlap = min(self.position+radius, start+width)-max(self.position-radius, start)
            if overlap > 0:
                for i in range(3):
                    sample[i] += (RGB[name][i]-RGB["-"][i])*overlap/self.spot_mm
        self.wait(7)
        return tuple(round(v) for v in sample)

    def beep(self, freq, duration):
        if self.coast_start is not None:
            raise AssertionError("Ton vor Ende des Ausrollens")
        super().beep(freq, duration)


class Rehearsal(Simulation):
    """Einmal Links pro Blatt. Die Fahrt startet erst nach einer neuen Eingabe."""
    def __init__(self, plan, route, down=None):
        super().__init__(a4_course(210, colors=route), down=down)
        self.plan = plan
        self.start = len(plan)*600 + 800

    def pressed(self):
        if self.down is not None and self.now >= self.down:
            return ["DOWN"]
        if self.now < len(self.plan)*600 and self.now % 600 < 80:
            return ["LEFT"]
        return ["CENTER"] if self.now >= self.start else []

    def rgb(self):
        index = self.now // 600
        if index >= len(self.plan):
            return super().rgb()
        name = self.plan[index]
        if name == "noise":
            name = "GELB" if self.now % 600 < 500 else "GRUEN"
        return RGB[name]


class EV3Tests(unittest.TestCase):
    def test_mixed_edges_and_braking(self):
        distances = []
        search_times = []
        cases = product(permutations(ORDER[:3]), (210, 297), (0, 5, 10),
                        (50, 100, 150), (4, 8, 12))
        for perm, width, margin, braking_ms, spot in cases:
            with self.subTest(order=perm, width=width, margin=margin,
                              brake=braking_ms, spot=spot):
                expected = list(perm) + ["ROT"]
                course = a4_course(width, margin, expected)
                sim = PaperTrack(course, braking_ms, spot).run()
                self.assertEqual(sim.seen, expected)
                self.assertIn("STOPP ROT", sim.messages())
                self.assertTrue(360 <= sim.rotation < 361)
                self.assertIsNone(sim.coast_start)
                self.assertEqual(len(sim.standstill), 4)
                self.stopped(sim)
                distances.append(sim.standstill[-1] - course[-1][0])
                search_times.append(next(int(x.split()[1]) for x in sim.messages()
                                         if x.startswith("Kurs: ")))
        # Projektinterne Modellgrenzen, keine vorgegebenen Schulwerte.
        self.assertGreaterEqual(min(distances), -6)
        self.assertLessEqual(max(distances), 20)
        self.assertLess(max(search_times), 20000)
        print(len(distances), "Modellfahrten mit Mischfarben und Ausrollen",
              "| ab Rotkante (mm)", round(min(distances), 2), "bis", round(max(distances), 2),
              "| hoechste Kurszeit (ms)", max(search_times))


    def check_a4(self, sim, red_edge, order):
        self.assertEqual(sim.seen, order, sim.console)
        self.assertIn("STOPP ROT", sim.messages())
        self.assertTrue(360 <= sim.rotation < 361)
        self.assertEqual(sim.messages().count("ALLE 4!"), 1)
        self.assertTrue(red_edge <= sim.red_stop <= red_edge + 3.85)
        self.assertTrue(all(e[2][1] == {"B", "C"} for e in sim.events("field")))
        self.assertTrue(all(e[3:]==(0,0) for e in sim.events("tone")))
        self.assertFalse(any(e[3] for e in sim.events("drive") if e[0] >= sim.events("red")[0][0]))
        start = next(e[0] for e in sim.events("text") if e[2] == "RUECKWAERTS")
        end = next(e[0] for e in sim.events("text") if e[2] == "STOPP ROT")
        self.assertIn("Farben: 4/4", sim.messages())
        self.assertIn("Kurs: " + str(end-start) + " ms", sim.messages())
        self.assertLess(end-start, 20000)
        self.stopped(sim)
        return end-start

    def test_full_a4_sheets(self):
        # Pruefe die Einheiten am Modell vor dem Einsatz als Testgeraet.
        model = Simulation()
        for speed, rate, expected in ((-160, 0, (-327, -327)),
                                      (0, 75, (153, -153)),
                                      (0, 0, (0, 0))):
            model.drive(speed, rate)
            self.assertEqual(tuple(model.wheel_speed(p) for p in ("B", "C")), expected)

        for width in (210, 297):
            edge = 20+3*width
            sim = Simulation(a4_course(width)).run()
            elapsed = self.check_a4(sim, edge, ORDER)
            print("A4", width, "mm | Rotkante", edge, "mm | Kurszeit", elapsed,
                  "ms | Stoppbefehl bei", round(sim.red_stop, 2), "mm")

    def test_a4_delays_and_printer_margins(self):
        for width in (210, 297):
            for margin in (0, 5, 10):
                with self.subTest(width=width, margin=margin):
                    sim = DelayedA4(a4_course(width, margin)).run()
                    elapsed = self.check_a4(sim, 20+3*width+margin, ORDER)
                    for stop, field in zip(sim.events("stop"), sim.events("field")):
                        self.assertGreaterEqual(field[0] - stop[0], 130)
                    print("A4 mit Verzoegerungen", width, "mm | Rand", margin,
                          "mm | Kurszeit ca.", elapsed, "ms")

    def test_a4_permutations(self):
        for width in (210, 297):
            for perm in permutations(ORDER[:3]):
                colors = list(perm)+['ROT']
                self.check_a4(Simulation(a4_course(width, colors=colors)).run(),
                              20+3*width, colors)

    def test_a4_missing_red(self):
        for width in (210, 297):
            sim = Simulation(a4_course(width)[:3]).run()
            self.assertEqual(sim.seen, ORDER[:3])
            self.assertIn("Weglimit ohne Rot", sim.messages())
            self.assertTrue(1050 <= sim.position < 1052)
            self.assertEqual(round(sim.rotation), 360)
            self.stopped(sim)

    def test_wheel_does_not_stop(self):
        class Spinning(Simulation):
            def wheel_speed(self, port):
                return -30 if port == "C" else 0
        sim = Spinning(a4_course(297)).run()
        self.assertEqual(sim.seen, [])
        self.assertIn("Raeder pruefen", sim.messages())
        self.assertEqual(sim.stop_time()-sim.events("stop")[0][0], 500)
        self.stopped(sim)

    def test_abort_while_braking(self):
        first = DelayedA4(a4_course(210)).run().events("stop")[0][0]
        sim = DelayedA4(a4_course(210), down=first+44).run()
        self.assertIn("Abgebrochen", sim.messages())
        self.assertEqual(sim.seen, [])
        self.stopped(sim)

    def stopped(self, sim):
        self.assertEqual((sim.speed, sim.rate, sim.sound), (0, 0, None))
        if sim.events("drive"):
            self.assertEqual(sim.braked, {"B", "C"})
        self.assertLessEqual(sim.max_wait, 10)

    def test_four_adjacent_fields(self):
        sim = Simulation().run()
        self.assertEqual(sim.seen, ORDER, sim.console)
        self.assertIn("ALLE 4!", sim.messages())
        self.assertIn("STOPP ROT", sim.messages())
        self.assertTrue(360 <= sim.rotation < 361)
        self.assertEqual(sim.red_stop, sim.first_red)
        self.assertEqual(sim.events("red")[0][0], sim.events("stop")[-2][0])
        self.assertTrue(all(row[2][1] == {"B", "C"} for row in sim.events("field")))
        for _, event, value, speed, rate in sim.log:
            if event in ("tone", "off", "text", "led"):
                self.assertEqual((speed, rate), (0, 0))
            if event == "led":
                self.assertIn(value, ("ROT", "GRUEN", "ORANGE"))
        self.stopped(sim)

    def test_red_first_and_repeated_green(self):
        for course, expected in [
            ([(0, 10, "ROT")], ["ROT"]),
            ([(2, 10, "GRUEN"), (15, 20, "GRUEN"), (35, 5, "ROT")],
             ["GRUEN", "ROT"])]:
            sim = Simulation(course).run()
            self.assertEqual(sim.seen, expected)
            self.assertIn("STOPP ROT", sim.messages())
            self.assertNotIn("ALLE 4!", sim.messages())
            self.assertEqual(sim.first_red, sim.red_stop)
            self.stopped(sim)

    def test_order_and_io_delays(self):
        class SlowIO(Simulation):
            def rgb(self):
                sample = super().rgb()
                self.wait(7)
                return sample

            def print(self, text):
                self.wait(6)
                super().print(text)

        for order in permutations(ORDER[:3]):
            expected = list(order) + ["ROT"]
            with self.subTest(order=expected):
                # Direkt aneinanderliegende 10-mm-Felder.
                course = [(20+10*i, 10, name) for i, name in enumerate(expected)]
                sim = SlowIO(course).run()
                self.assertEqual(sim.seen, expected)
                self.assertIn("STOPP ROT", sim.messages())
                self.assertAlmostEqual(sim.red_stop - sim.first_red, 0.70 if order[-1] == "GELB" else 1.12)
                self.assertLessEqual(sim.red_stop-50, 3.85)
                self.stopped(sim)

    def test_color_boundaries(self):
        detect = Simulation().run().program["detect_color_by_rgb"]
        for name, rgb in RGB.items():
            self.assertEqual(detect(rgb), None if name == "-" else name)
        for rgb, expected in [((35, 60, 8), "GRUEN"), ((40, 47, 8), "GRUEN"),
                              ((40, 46, 8), "GELB"), ((50, 40, 4), "GELB"),
                              ((51, 40, 4), "ROT"), ((0, 0, 0), None),
                              ((28, 1, 1), None), ((100, 100, 100), None)]:
            self.assertEqual(detect(rgb), expected, rgb)
        for r in range(101):
            for g in range(30, 101):
                for b in range(101):
                    if 100*g > 115*max(r, b):
                        self.assertEqual(detect((r, g, b)), "GRUEN")

    def test_short_button_presses(self):
        normal = Simulation().run()
        times = {text: t for t, _, text, _, _ in normal.events("text")}
        # Start, Countdown, Startton, Fahrt, Farbmelodien, Blinken, Bonus,
        # Drehung, Abschlussmelodie und die letzte Wartezeit.
        checks = [0, 313, 2443, 2603, times["ALLE 4!"]+13,
                  times["BLAU DREHUNG"]+203, times["STOPP ROT"]+73,
                  times["STOPP ROT"]+1703]
        checks.extend(times[name]+23 for name in ORDER)
        checks.extend(t+13 for t, *_ in normal.events("off"))
        for t in checks:
            with self.subTest(t=t):
                sim = Simulation(down=t).run()
                self.assertIn("Abgebrochen", sim.messages())
                self.assertTrue(any(t <= e[0] <= t+10 for e in sim.events("stop")) or t <= sim.now <= t+10)
                self.stopped(sim)

    def test_timeout_in_search(self):
        for start, expected in [(None, None), (784, "ROT"), (752, "off")]:
            sim = DeadlineSimulation([] if start is None else [(start, 10, "ROT")]).run()
            self.assertIn("Kurs: Zeitlimit", sim.messages())
            if expected == "off":
                self.assertTrue(sim.events("off"))
            elif expected:
                self.assertIn(expected, sim.messages())
            self.assertEqual(sim.stop_time(), 22500)
            self.assertFalse(any(row[4] for row in sim.events("drive")))
            self.stopped(sim)

    def test_green_restores_normal_speed(self):
        sim = Simulation(a4_course(210, colors=["GELB","GRUEN","GELB","ROT"])).run()
        self.assertEqual([e[3] for e in sim.events("drive")], [-160,-100,-160,-100])
        self.assertIn("GE GR RO", sim.messages())
        self.stopped(sim)

    def test_red_has_priority(self):
        for seq in (["ROT","BLAU"], ["GRUEN","ROT","BLAU"], ORDER):
            sim = Simulation(a4_course(210,colors=seq)).run()
            red = sim.events("red")[0][0]
            self.assertFalse(any(e[0] >= red for e in sim.events("drive")))
            self.assertEqual(round(sim.rotation), 360 if seq == ORDER else 0)
            self.assertEqual(sim.events("led")[-1][2], "ROT")
            self.stopped(sim)

    def test_blue_turn_between_signs(self):
        sim = Simulation(a4_course(210)).run()
        blue, red = [e[0] for e in sim.events("field")][2:]
        turns = [e for e in sim.events("drive") if e[4]]
        self.assertTrue(turns)
        self.assertTrue(all(blue < e[0] < red and e[4] > 0 and e[3] == 0 for e in turns))
        self.assertTrue(any(turns[-1][0] < e[0] < red and e[3] == -160 for e in sim.events("drive")))
        self.stopped(sim)

    def test_restart_same_sign_after_gap(self):
        sim = Simulation([(20,40,"GELB"),(120,40,"GELB"),(180,50,"ROT")]).run()
        self.assertEqual(sim.seen, ["GELB","GELB","ROT"])
        self.assertIn("GE RO",sim.messages())
        self.stopped(sim)

    def test_turn_stalled(self):
        sim = Simulation(stalled=True).run()
        turn_start = next(t for t, _, _, _, rate in sim.events("drive") if rate)
        self.assertIn("Motor B blockiert", sim.messages())
        self.assertEqual(sim.stop_time()-turn_start, 600)
        self.stopped(sim)

    def test_speaker_exception(self):
        sim = Simulation(fault="tone").run()
        self.assertIn("FEHLER", sim.messages())
        self.assertIn("OSError", sim.console)
        self.stopped(sim)

    def test_stop_while_screen_is_updating(self):
        class DelayedScreen(Simulation):
            def print(self, text):
                if text == "FARBE 1/4":
                    self.down = self.now + 1
                self.wait(6)
                super().print(text)
        sim = DelayedScreen().run()
        self.assertIn("Abgebrochen", sim.messages())
        self.assertNotIn("GRUEN", sim.messages())
        self.stopped(sim)

    def test_timeout_while_screen_is_updating(self):
        class DelayedScreen(DeadlineSimulation):
            def print(self, text):
                if text == "FARBE 1/4":
                    self.wait(10)
                super().print(text)
        # Nach 19960 ms Fahrt bleiben 40 ms. Der erste Displayzugriff
        # nach Stillstand und Bestaetigung trifft das Suchlimit.
        sim = DelayedScreen([(793, 5, "ROT")]).run()
        self.assertIn("FARBE 1/4", sim.messages())
        self.assertIn("Kurs: Zeitlimit", sim.messages())
        self.assertNotIn("ROT", sim.messages())
        self.assertFalse(any(row[4] for row in sim.events("drive")))
        self.stopped(sim)

    def test_version_on_start_screen(self):
        sim = Simulation().run()
        self.assertEqual(sim.messages()[0], "BEREIT 5.2 A4")
        self.assertEqual(sim.seen, ORDER)
        self.assertIn("STOPP ROT", sim.messages())

    @unittest.skipUnless(OLD.exists(), "Original fehlt")
    def test_compare_with_original(self):
        before = Simulation().run(OLD)
        self.assertEqual(before.seen, ["GRUEN", "BLAU"])
        self.assertEqual(before.rotation, 0)
        for file in [OLD, MAIN]:
            close = Simulation().run(file)
            wide = Simulation(WIDE).run(file)
            print(file.name, close.seen, "Grad", round(close.rotation, 2),
                  "Weg ab Rot auf weiter Strecke (mm)", round(wide.red_stop-wide.first_red, 2))
            self.assertEqual(wide.seen, ORDER)
            if file == MAIN:
                self.assertEqual(wide.red_stop, wide.first_red)
            else:
                self.assertAlmostEqual(wide.red_stop-wide.first_red, 93.05, places=1)



    def test_no_false_signal_on_neutral_ground(self):
        class Neutral(Simulation):
            def rgb(self):
                return [(0, 0, 0), (75, 75, 75), (29, 0, 0)][self.now % 3]
        sim = Neutral().run()
        self.assertEqual(sim.seen, [])
        self.assertIn("Weglimit ohne Rot", sim.messages())
        self.stopped(sim)

    def test_missing_field(self):
        for omit in ORDER[:3]:
            sim = Simulation([x for x in CLOSE if x[2] != omit]).run()
            self.assertEqual(sim.seen, [x for x in ORDER if x != omit])
            self.assertIn("Farben: 3/4", sim.messages())
            self.assertNotIn("ALLE 4!", sim.messages())
            self.assertIn("STOPP ROT", sim.messages())
            self.stopped(sim)

    def test_all_duplicates(self):
        course = [(20+i*20, 10, c) for i,c in enumerate(ORDER[:3]*2+['ROT'])]
        sim = Simulation(course).run()
        self.assertEqual(sim.seen, ORDER[:3]*2 + ["ROT"])
        self.assertEqual(sim.messages().count('ALLE 4!'), 1)
        self.stopped(sim)

    def test_turn_relative_to_initial_angle(self):
        for angle in (-62, 134, 408):
            sim = Simulation()
            sim.rotation = angle
            sim.run()
            self.assertTrue(360 <= sim.rotation-angle < 361)
            self.stopped(sim)

    def test_no_drive_on_cancel_at_start(self):
        sim = Simulation(down=0).run()
        self.assertFalse(sim.events("drive"))
        self.assertIn("Abgebrochen", sim.messages())
        self.stopped(sim)

    def test_slow_turn_still_times_out(self):
        class SlowTurn(Simulation):
            def drive(self, speed, rate):
                super().drive(speed, min(rate, 8))
        sim = SlowTurn().run()
        start = next(t for t, _, _, _, rate in sim.events("drive") if rate)
        self.assertIn("Drehung: Zeitlimit", sim.messages())
        self.assertEqual(sim.stop_time()-start, 12000)
        self.stopped(sim)

    def test_one_false_red_reading(self):
        class Glitch(Simulation):
            injected = False

            def rgb(self):
                if not self.injected and self.position >= 150:
                    self.injected = True
                    return RGB["ROT"]
                return super().rgb()
        sim = Glitch(a4_course(210)).run()
        self.assertTrue(sim.injected)
        self.assertEqual(len(sim.events("stop")), 7)
        self.check_a4(sim, 650, ORDER)

    def test_no_false_turn_without_red(self):
        class Glitch(Simulation):
            def rgb(self):
                if self.now == 2600:
                    return RGB["ROT"]
                return RGB["-"]
        sim = Glitch([]).run()
        self.assertEqual(sim.seen, [])
        self.assertEqual(sim.rotation, 0)
        self.assertIn("Weglimit ohne Rot", sim.messages())
        self.stopped(sim)

    def test_blocked_wheel(self):
        for blocked in ("B", "C"):
            class Jam(Simulation):
                def encoder(self, port):
                    return 0 if port == blocked else super().encoder(port)
            sim = Jam([]).run()
            self.assertIn("Motor " + blocked + " blockiert", sim.messages())
            self.assertLessEqual(sim.stop_time() - 2500, 200)
            self.stopped(sim)

    def test_finale_follows_route(self):
        pitch = {"GRUEN": 1047, "GELB": 659, "BLAU": 262, "ROT": 784}
        for perm in permutations(ORDER[:3]):
            colors = list(perm) + ["ROT"]
            sim = Simulation(a4_course(210, colors=colors)).run()
            self.assertIn(" ".join(c[:2] for c in colors), sim.messages())
            end = next(e[0] for e in sim.events("text") if e[2] == "STOPP ROT")
            notes = [e[2] for e in sim.events("tone") if e[0] >= end and e[2]]
            self.assertEqual(notes, [pitch[c] for c in colors])
            self.stopped(sim)

    def test_incomplete_finale(self):
        sim = Simulation(a4_course(210, colors=["BLAU","BLAU","ROT"])).run()
        self.assertIn("BL RO", sim.messages())
        self.assertIn("Fehlt: GR GE", sim.messages())
        self.assertEqual(sim.events("led")[-1][2], "ROT")
        self.stopped(sim)

    def test_wrong_drive_direction(self):
        class Reversed(Simulation):
            def encoder(self, port):
                return -super().encoder(port)
        sim = Reversed([]).run()
        self.assertIn("Weg pruefen", sim.messages())
        self.assertLessEqual(sim.stop_time(), 2600)
        self.stopped(sim)

    def test_wrong_turn_direction(self):
        class ReversedTurn(Simulation):
            def drive(self, speed, rate):
                super().drive(speed, -rate)
        sim = ReversedTurn(a4_course(210)).run()
        self.assertIn("Richtung pruefen", sim.messages())
        self.assertTrue(-10 < sim.rotation < 0)
        self.stopped(sim)

    def test_bad_rgb_in_motion(self):
        for sample in (None, (2,3), (1,-1,2), (1,None,4)):
            class BadReading(Simulation):
                def rgb(self):
                    return sample if self.position > 5 else RGB["-"]
            sim = BadReading().run()
            self.assertIn("S3 pruefen", sim.messages())
            self.assertFalse(sim.seen)
            self.stopped(sim)

    def test_bad_confirmation(self):
        class BadSecondReading(Simulation):
            def rgb(self):
                return None if self.braked else super().rgb()
        sim = BadSecondReading(a4_course(210)).run()
        self.assertIn("S3 pruefen", sim.messages())
        self.assertFalse(sim.seen)
        self.stopped(sim)

    def test_two_spurious_red_samples(self):
        # 4.1 drehte schon bei zwei zeitnahen Ausreissern auf neutralem Boden.
        for gap in (20, 30, 40):
            class Glitch(Simulation):
                def rgb(self):
                    return RGB["ROT" if self.now in (2600, 2600 + gap) else "-"]
            sim = Glitch([]).run()
            self.assertFalse(sim.seen)
            self.assertEqual(sim.rotation, 0)
            # Bei erneutem Rot im Stand jetzt sicher abbrechen, ohne Finale.
            self.assertIn("Rot unklar", sim.messages())
            self.assertEqual(len(sim.events("drive")),1)
            self.stopped(sim)

    def test_one_bad_sample_during_confirmation(self):
        class BriefNoise(Simulation):
            def rgb(self):
                if self.now == 2520:
                    return RGB["-"]
                return RGB["ROT"]
        sim = BriefNoise().run()
        self.assertEqual(sim.events("field")[0][0], 2540)
        self.assertEqual(sim.seen, ["ROT"])
        self.assertFalse(any(row[3] for row in sim.events("drive")))
        self.stopped(sim)

    def test_sensor_disconnected_in_motion(self):
        sim = Simulation(fault="sensor").run()
        self.assertIn("S3 pruefen", sim.messages())
        self.assertTrue(sim.events("drive"))
        self.assertFalse(sim.seen)
        self.stopped(sim)

    def test_sensor_delay_hits_deadline(self):
        class LateRed(DeadlineSimulation):
            def rgb(self):
                if self.now >= 22490:
                    self.wait(10)
                    return RGB["ROT"]
                return RGB["-"]
        sim = LateRed([]).run()
        self.assertIn("Kurs: Zeitlimit", sim.messages())
        self.assertEqual(sim.stop_time(), 22500)
        self.assertFalse(sim.seen)
        self.stopped(sim)

    def test_preflight_on_all_sheets_and_floor(self):
        for name in ORDER + ["-"]:
            class ReadOnly(Simulation):
                def pressed(self):
                    return ["RIGHT"] if self.now < 750 else ["DOWN"]
                def rgb(self):
                    return RGB[name]
            sim = ReadOnly().run()
            self.assertIn("S3 " + ("NEUTRAL" if name == "-" else name), sim.messages())
            self.assertEqual(sim.messages().count("10/10 gleich"), 1)
            self.assertIn(str(RGB[name]), sim.messages())
            self.assertFalse(sim.events("drive"))
            self.assertFalse(sim.events("tone"))
            self.stopped(sim)

    def test_preflight_mixed_samples(self):
        class Mixed(Simulation):
            def pressed(self):
                return ["RIGHT"] if self.now < 550 else ["DOWN"]
            def rgb(self):
                return RGB["GRUEN" if self.now < 500 else "GELB"]
        sim = Mixed().run()
        self.assertIn("9/10 gleich", sim.messages())
        self.assertIn("(23, 59, 8)", sim.messages())
        self.assertEqual(sim.events("led")[-2][2], "ORANGE")
        self.assertFalse(sim.events("drive"))

    def test_center_held_when_leaving_preflight(self):
        class Held(Simulation):
            def pressed(self):
                if self.now < 110:
                    return ["RIGHT"]
                if 600 <= self.now < 1800:
                    return ["CENTER"]
                return ["DOWN"] if self.now >= 2000 else []
        sim = Held().run()
        self.assertEqual(sim.messages().count("BEREIT 5.2 A4"), 2)
        self.assertNotIn("START", sim.messages())
        self.assertFalse(sim.events("drive"))

    def test_repeat_preflight_then_start(self):
        class Repeated(Simulation):
            def pressed(self):
                if self.now < 50 or 600 <= self.now < 640:
                    return ["RIGHT"]
                if 1200 <= self.now < 1250 or self.now >= 1400:
                    return ["CENTER"]
                return []
        sim = Repeated(a4_course(210)).run()
        self.assertEqual(sim.messages().count("S3 TEST"), 2)
        self.assertEqual(sim.events("drive")[0][0], 3900)
        self.check_a4(sim, 650, ORDER)

    def test_abort_preflight(self):
        class Cancel(Simulation):
            def pressed(self):
                return ["RIGHT"] if self.now < 132 else ["DOWN"]
        sim = Cancel().run()
        self.assertEqual(sim.now, 140)
        self.assertIn("Abgebrochen", sim.messages())
        self.assertFalse(sim.events("drive"))

    def test_one_brake_fails(self):
        class FaultyBrake(Simulation):
            def motor(self, port):
                device = super().motor(port)
                def fail():
                    raise OSError("B")
                if port == "B":
                    device.brake = fail
                return device
        sim = FaultyBrake().run()
        self.assertIn("FEHLER", sim.messages())
        self.assertIn("C", sim.braked)
        self.assertEqual((sim.speed, sim.rate), (0, 0))
        self.assertFalse(sim.seen)

    def test_all_four_sheet_sequences(self):
        for sequence in product(ORDER, repeat=4):
            expected = []
            for color in sequence:
                if not expected or color != expected[-1]:
                    expected.append(color)
                if color == "ROT":
                    break
            with self.subTest(sequence=sequence):
                sim = Simulation(a4_course(210, colors=sequence)).run()
                self.assertEqual(sim.seen, expected)
                self.assertEqual("STOPP ROT" in sim.messages(), "ROT" in sequence)
                self.assertEqual(any(x in sim.messages() for x in ("Weglimit ohne Rot", "Kurs: Zeitlimit")), "ROT" not in sequence)
                self.assertEqual("ALLE 4!" in sim.messages(), len(set(expected)) == 4)
                self.assertEqual(round(sim.rotation), 360 * expected.count("BLAU"))
                self.stopped(sim)

    def test_decimal_rgb_values(self):
        class DecimalSensor(Simulation):
            def rgb(self):
                return tuple(c + 0.25 for c in super().rgb())
        sim = DecimalSensor(a4_course(210)).run()
        self.check_a4(sim, 650, ORDER)
        self.assertIn("RGB (54, 48, 9)", sim.messages())

    def test_invalid_percentages(self):
        for bad in (False, 101, float("inf"), float("nan")):
            class Invalid(Simulation):
                def rgb(self):
                    return (bad, 10, 10) if self.speed else RGB["-"]
            sim = Invalid([]).run()
            self.assertIn("S3 pruefen", sim.messages())
            self.assertEqual(sim.rotation, 0)
            self.stopped(sim)

    def test_preflight_rounding_near_boundary(self):
        class Boundary(Simulation):
            def pressed(self):
                return ["RIGHT"] if self.now < 550 else ["DOWN"]
            def rgb(self):
                return (40, 46.2, 8)
        sim = Boundary().run()
        self.assertIn("S3 GRUEN", sim.messages())
        self.assertIn("(40, 46, 8)", sim.messages())
        self.assertIn("10/10 gleich", sim.messages())
        self.assertFalse(sim.events("drive"))

    def test_unequal_wheel_travel_during_search(self):
        # Beide Raeder melden Bewegung. Der alte Blockadetest allein griff nicht.
        for slow in ("B", "C"):
            class Dragging(Simulation):
                def encoder(self, port):
                    factor = 0.65 if port == slow else 1
                    return round(super().encoder(port) * factor)
            sim = Dragging(a4_course(210)).run()
            self.assertIn("Radwege ungleich", sim.messages())
            self.assertEqual(sim.seen, ["GRUEN"])
            self.assertEqual(sim.rotation, 0)
            self.stopped(sim)

    def test_unequal_wheel_travel_during_turn(self):
        class Pivot(Simulation):
            def encoder(self, port):
                correction = round(self.rotation * 0.5) if port == "B" else 0
                return super().encoder(port) - correction
        sim = Pivot(a4_course(210)).run()
        self.assertIn("Radwege ungleich", sim.messages())
        self.assertTrue(60 < sim.rotation < 90)
        self.assertNotIn("STOPP ROT", sim.messages())
        self.stopped(sim)

    def test_gap_boundary_after_braking(self):
        # Pruefung bei einem kurzen Feld vor Ablauf der ersten 100 ms.
        for difference in (32, 33):
            class Offset(Simulation):
                def encoder(self, port):
                    change = difference if self.braked and port == "B" and not self.seen else 0
                    return super().encoder(port) - change
            sim = Offset([(10, 50, "ROT")]).run()
            self.assertEqual("Radwege ungleich" in sim.messages(), difference > 32)
            self.assertEqual("ROT" in sim.messages(), difference == 32)
            self.stopped(sim)

    def test_angle_after_coasting(self):
        for target in (349, 350, 355, 360, 370, 371, 374):
            class AfterBrake(Simulation):
                # Nur die DriveBase-Schaetzung veraendern. Ein Rueckschlag
                # beider Radachsen wird im naechsten Test separat geprueft.
                def angle(self):
                    if self.braked and self.rotation >= 360:
                        return target
                    return super().angle()
            sim = AfterBrake(a4_course(210)).run()
            if 350 <= target <= 370:
                self.assertIn("Blau ca. " + str(target), sim.messages())
                self.assertIn("STOPP ROT", sim.messages())
            else:
                self.assertIn("Winkel " + str(target) + " Grad", sim.messages())
                self.assertNotIn("STOPP ROT", sim.messages())
                self.assertFalse(any(e[0] >= sim.stop_time() for e in sim.events("tone")))
            self.stopped(sim)

    def test_real_encoder_change_during_braking(self):
        for target, error in [(349, "Richtung pruefen"), (374, "Winkel 374 Grad")]:
            class Coasting(Simulation):
                def stop(self):
                    if self.rate and self.rotation >= 360:
                        self.rotation = target
                    super().stop()
            sim = Coasting(a4_course(210)).run()
            self.assertIn(error, sim.messages())
            self.assertNotIn("STOPP ROT", sim.messages())
            self.stopped(sim)

    def test_display_missing_colors(self):
        for seq, missing in [(["ROT"], "GR GE BL"), (["GELB", "ROT"], "GR BL"),
                             (["BLAU", "GELB", "ROT"], "GR")]:
            sim = Simulation(a4_course(210, colors=seq)).run()
            self.assertIn("Fehlt: " + missing, sim.messages())
            self.assertEqual(sim.seen, seq)
            self.stopped(sim)

    def test_diagnostics_after_limit(self):
        sim = Simulation([]).run()
        self.assertEqual(sim.stop_time(), 9070)
        self.assertEqual(sim.now - sim.stop_time(), 4010)
        self.assertFalse(any(row[0] >= 9070 for row in sim.events("drive")))
        self.assertFalse(any(row[0] >= 9070 for row in sim.events("tone")))
        self.stopped(sim)

    def test_dismiss_diagnostics(self):
        sim = Simulation([], down=9820).run()
        self.assertIn("Weglimit ohne Rot", sim.messages())
        self.assertEqual(sim.stop_time(), 9070)
        self.assertEqual(sim.now, 9820)
        self.stopped(sim)

    def test_motor_angle_display_is_relative(self):
        sim = Simulation(a4_course(210))
        sim.rotation = -42
        sim.run()
        self.assertIn("Blau ca. 360", sim.messages())
        self.assertNotIn("Blau ca. 318", sim.messages())
        self.stopped(sim)

    def test_frozen_drivebase_angle(self):
        class Frozen(Simulation):
            def angle(self):
                return 0
        sim = Frozen(a4_course(210)).run()
        self.assertIn("Winkel pruefen", sim.messages())
        self.assertTrue(12 < sim.rotation < 21)
        self.assertNotIn("STOPP ROT", sim.messages())
        self.stopped(sim)

    def test_drivebase_jumps_to_target(self):
        class Jump(Simulation):
            def angle(self):
                return self.rotation if self.rotation < 15 else 360
        sim = Jump(a4_course(210)).run()
        self.assertIn("Winkel pruefen", sim.messages())
        self.assertTrue(15 <= sim.rotation <= 16)
        self.assertNotIn("STOPP ROT", sim.messages())
        self.stopped(sim)

    def test_rehearsal_then_drive(self):
        for perm in permutations(ORDER[:3]):
            plan = list(perm) + ["ROT"]
            sim = Rehearsal(plan, plan).run()
            self.assertIn("Probe stimmt", sim.messages())
            self.assertEqual(sim.events("led")[-1][2], "ROT")
            self.assertEqual(sim.seen, plan)
            pitches = [row[2] for row in sim.events("tone") if row[2]]
            self.assertEqual(pitches[:4], pitches[-4:])
            self.assertTrue(sim.events("drive")[0][0] >= sim.start + 2500)
            self.check_a4(sim, 650, plan)

    def test_plan_does_not_override_measurements(self):
        sim = Rehearsal(ORDER, ["BLAU", "GELB", "GRUEN", "ROT"]).run()
        pitches = [row[2] for row in sim.events("tone") if row[2]]
        self.assertEqual(pitches[:4], [1047, 659, 262, 784])
        self.assertEqual(pitches[-4:], [262, 659, 1047, 784])
        self.assertIn("Andere Folge", sim.messages())
        self.assertNotIn("Probe stimmt", sim.messages())
        self.assertEqual(sim.events("led")[-1][2], "ROT")
        self.stopped(sim)

    def test_preview_cannot_replace_missing_red(self):
        sim = Rehearsal(ORDER, ORDER[:3]).run()
        self.assertIn("Weglimit ohne Rot", sim.messages())
        self.assertEqual(round(sim.rotation), 360)
        self.assertEqual(sim.stop_time() - sim.start, 16645)
        self.assertNotIn("Probe stimmt", sim.messages())
        self.stopped(sim)

    def test_rehearsal_rejects_unstable_duplicate_early_red_and_floor(self):
        plan = ["-", "ROT", "noise", "GRUEN"] + ORDER
        sim = Rehearsal(plan, ORDER).run()
        self.assertEqual(sim.messages().count("Blatt pruefen"), 2)
        self.assertIn("Rot zuletzt", sim.messages())
        self.assertIn("Schon dabei", sim.messages())
        self.assertIn("Probe stimmt", sim.messages())
        self.assertEqual(sim.messages().count("MUSIKPROBE"), 1)
        self.stopped(sim)

    def test_rehearsal_cancel_does_not_start_robot(self):
        class CancelPlan(Rehearsal):
            def pressed(self):
                if self.now < 600:
                    return super().pressed()
                if self.now < 900:
                    return ["CENTER"]
                return ["DOWN"] if self.now >= 1100 else []
        sim = CancelPlan(ORDER, ORDER).run()
        self.assertEqual(sim.messages().count("BEREIT 5.2 A4"), 2)
        self.assertNotIn("START", sim.messages())
        self.assertFalse(sim.events("drive"))
        self.assertFalse(sim.events("tone"))
        self.stopped(sim)

    def test_abort_inside_preview_music(self):
        sim = Rehearsal(ORDER, ORDER, down=2403).run()
        self.assertIn("MUSIKPROBE", sim.messages())
        self.assertIn("Abgebrochen", sim.messages())
        self.assertFalse(sim.events("drive"))
        self.assertLessEqual(sim.now, 2413)
        self.stopped(sim)

    def test_rehearsal_missing_color(self):
        sim = Rehearsal(ORDER, ["GRUEN", "BLAU", "ROT"]).run()
        self.assertIn("Fehlt: GE", sim.messages())
        self.assertNotIn("Probe stimmt", sim.messages())
        self.assertEqual(sim.events("led")[-1][2], "ROT")
        self.stopped(sim)

    def test_zero_speed_with_changing_angle(self):
        for moving_port in ("B", "C"):
            class StaleSpeed(Simulation):
                def encoder(self, port):
                    angle = super().encoder(port)
                    if port == moving_port and self.braked:
                        elapsed = self.now - self.events("stop")[0][0]
                        return angle - round(0.3 * elapsed)
                    return angle
            sim = StaleSpeed(a4_course(210)).run()
            self.assertEqual(sim.seen, [])
            self.assertIn("Raeder pruefen", sim.messages())
            self.assertEqual(sim.stop_time() - sim.events("stop")[0][0], 500)
            self.stopped(sim)

    def test_encoders_settle_before_first_note(self):
        class SlowBrake(Simulation):
            def encoder(self, port):
                angle = super().encoder(port)
                if self.events("stop"):
                    elapsed = self.now - self.events("stop")[0][0]
                    angle -= min(6, elapsed // 10)
                return angle
        sim = SlowBrake(a4_course(210)).run()
        # 60 ms Nachlauf, 10 ms Stabilitaet und zwei Farbproben zu je 10 ms.
        first_note = next(e[0] for e in sim.events("tone") if e[2] and e[0] >= 2500)
        self.assertEqual(first_note - sim.events("stop")[0][0], 90)
        self.assertEqual(sim.seen, ORDER)
        self.assertIn("STOPP ROT", sim.messages())
        self.stopped(sim)

    def test_reversal_after_good_start(self):
        class Reversal(Simulation):
            def wait(self, ms):
                if self.now >= 2800 and self.speed:
                    self.speed = abs(self.speed)
                super().wait(ms)
        sim = Reversal([]).run()
        self.assertIn("Richtung pruefen", sim.messages())
        self.assertLessEqual(sim.stop_time() - 2800, 100)
        self.stopped(sim)

    def test_bad_heading_during_turn(self):
        for value in (float("nan"), float("inf"), -float("inf"), None, True, "5"):
            class BrokenAngle(Simulation):
                def angle(self):
                    return value if self.rotation > 4 else self.rotation
            sim = BrokenAngle(a4_course(210)).run()
            self.assertIn("Winkel ungueltig", sim.messages())
            self.assertNotIn("STOPP ROT", sim.messages())
            self.assertTrue(4 < sim.rotation < 5)
            self.stopped(sim)

    def test_invalid_encoder_at_start(self):
        for bad_port in ("B", "C"):
            class BrokenMotor(Simulation):
                def encoder(self, port):
                    return float("nan") if port == bad_port else super().encoder(port)
            sim = BrokenMotor(a4_course(210)).run()
            self.assertIn("Winkel ungueltig", sim.messages())
            self.assertFalse(sim.events("drive"))
            self.assertEqual(sim.braked, {"B", "C"})
            self.stopped(sim)

    def test_invalid_heading_after_stop(self):
        class BadFinish(Simulation):
            def angle(self):
                if self.braked and self.rotation >= 360:
                    return float("nan")
                return self.rotation
        sim = BadFinish(a4_course(210)).run()
        self.assertIn("Winkel ungueltig", sim.messages())
        self.assertNotIn("STOPP ROT", sim.messages())
        self.assertFalse(any(row[0] >= sim.stop_time() for row in sim.events("tone")))
        self.stopped(sim)

    def test_boot_key_must_be_released(self):
        class Held(Simulation):
            def keys(self):
                if self.now < 300:
                    return ["CENTER"]
                return ["DOWN"] if self.now >= 3500 else []
        sim = Held([]).run()
        self.assertNotIn("START", sim.messages())
        self.assertFalse(sim.events("drive"))
        self.assertIn("Abgebrochen", sim.messages())

    def test_frozen_distance(self):
        class Frozen(Simulation):
            def distance(self):
                return 0
        sim = Frozen([]).run()
        self.assertIn("Weg pruefen", sim.messages())
        self.assertLess(sim.position, 16)
        self.stopped(sim)

    def test_invalid_distance(self):
        for invalid in (float("nan"), float("inf"), None, False, "10"):
            for start in (0, 10):
                class Invalid(Simulation):
                    def distance(self):
                        return invalid if self.position >= start else -self.position
                sim = Invalid([]).run()
                self.assertIn("Weg ungueltig", sim.messages())
                self.assertLess(sim.position, 12)
                self.stopped(sim)

    def test_late_blue_at_distance_limit(self):
        class Crossing(Simulation):
            def rgb(self):
                if self.position >= 1049:
                    self.wait(7)
                    return RGB["BLAU"]
                return RGB["-"]
        sim = Crossing([]).run()
        self.assertIn("Weglimit ohne Rot", sim.messages())
        self.assertEqual(sim.rotation, 0)
        self.stopped(sim)

    def test_change_to_red_while_braking(self):
        for first in ORDER[:3]:
            class Changed(Simulation):
                samples = iter([first, "ROT", "ROT", "ROT", "-"])
                def rgb(self):
                    return RGB[next(self.samples, "-") if self.position >= 20 else "-"]
            sim = Changed([]).run()
            self.assertEqual(sim.seen, ["ROT"])
            self.assertEqual(len(sim.events("drive")), 1)
            self.assertEqual(sim.rotation, 0)
            self.stopped(sim)

    def test_blocked_with_transient_signs(self):
        class Stuck(Simulation):
            def wait(self, ms):
                super().wait(ms)
                self.position = 0
            def rgb(self):
                return RGB["ROT"] if self.speed and self.now % 300 == 0 else RGB["-"]
        sim = Stuck([]).run()
        self.assertIn("Kein Fortschritt", sim.messages())
        self.assertLess(sim.stop_time()-2500, 900)
        self.stopped(sim)

    def test_button_hidden_by_slow_io(self):
        class Slow(Simulation):
            def rgb(self):
                if self.now == 2600:
                    self.wait(35)
                return RGB["-"]
        sim = Slow([], down=2605).run()
        self.assertIn("S3 zu langsam", sim.messages())
        self.assertEqual(sim.stop_time(), 2635)
        self.assertEqual(sim.braked, {"B","C"})

    def test_color_mix_at_red(self):
        class Mixed(Simulation):
            def rgb(self):
                if 230 <= self.position < 234:
                    return (40,41,8)
                return super().rgb()
        sim = Mixed(a4_course(210,colors=["GRUEN","ROT"])).run()
        self.assertEqual(sim.seen, ["GRUEN","ROT"])
        self.assertEqual(sim.first_red, sim.red_stop)
        self.stopped(sim)

    def test_duplicate_print_margins(self):
        for color, margin in product(ORDER[:3], (0,5,10,16)):
            sim = Simulation(a4_course(210,margin,[color,color,"ROT"])).run()
            self.assertEqual(sim.seen, [color]*(2 if margin==16 else 1)+["ROT"])
            self.stopped(sim)

    def test_probe_reports_extra_sign(self):
        sim = Rehearsal(ORDER, ["GRUEN","GELB","GRUEN","BLAU","ROT"]).run()
        self.assertIn("Andere Folge", sim.messages())
        self.assertEqual([e[2] for e in sim.events("tone") if e[2]][-4:], [1047,659,262,784])

    def test_right_does_not_delete_rehearsal(self):
        class Probe(Simulation):
            def pressed(self):
                if self.now < 50 or 800 <= self.now < 850:
                    return ["LEFT"]
                if 600 <= self.now < 650:
                    return ["RIGHT"]
                return ["DOWN"] if self.now >= 1500 else []
            def rgb(self):
                return RGB["GRUEN" if self.now < 800 else "GELB"]
        sim = Probe().run()
        self.assertIn("PROBE 2/4",sim.messages())
        self.assertFalse(sim.events("drive"))

    def test_motifs_and_red_led(self):
        sim = Simulation(a4_course(210)).run()
        notes = [e[2] for e in sim.events("tone") if e[2]]
        self.assertEqual(notes, [550,523,659,784,1047,523,587,659,392,330,262,
                                523,659,784,523,659,784,1047,1047,659,262,784])
        self.assertTrue(all(e[2]=="ROT" for e in sim.events("led") if e[0]>=sim.events("red")[0][0]))

    def test_single_red_finale(self):
        sim = Simulation(a4_course(210,colors=["ROT"])).run()
        self.assertEqual([e[2] for e in sim.events("tone") if e[2]], [550,523,659,784,784])

    def test_red_confirmation_matrix(self):
        # Alle 500 Kombinationen aus erstem Treffer und drei Standmessungen.
        from itertools import product
        sim = Simulation([]).run()
        confirm = sim.program['confirm_color']
        class PhaseStub:
            def check(self):
                pass
            def pause(self, ms):
                pass
        for first in ORDER:
            for seq in product(ORDER + ['-'], repeat=3):
                samples = iter(seq)
                sensor = SimpleNamespace(rgb=lambda: RGB[next(samples)])
                used = seq[:2] if seq[0] == seq[1] and seq[0] in (first, "ROT") else seq
                with self.subTest(first=first, seq=seq):
                    if 'ROT' in used and ('ROT', 'ROT') not in list(zip(used, used[1:])):
                        with self.assertRaisesRegex(sim.program['StopRun'], 'Rot unklar'):
                            confirm(sensor, first, PhaseStub())
                    else:
                        match = next((x for x,y in zip(used, used[1:]) if x==y and x in (first,'ROT')),None)
                        expected = (match, RGB[match]) if match else (None,None)
                        self.assertEqual(confirm(sensor, first, PhaseStub()),expected)

    def test_red_conflict_blocks_turn(self):
        class Conflict(Simulation):
            def rgb(self):
                if self.position < 15:
                    return RGB['-']
                return RGB[next(self.seq, '-')]
        for sequence in [('BLAU','ROT','BLAU','BLAU'),('ROT','ROT','-','ROT')]:
            sim = Conflict([])
            sim.seq = iter(sequence)
            sim.run()
            self.assertIn("Rot unklar",sim.messages())
            self.assertFalse(sim.seen)
            self.assertEqual(len(sim.events("drive")),1)
            self.assertEqual(sim.rotation,0)
            self.stopped(sim)

    def test_short_reverse_segments(self):
        class Reverse(Simulation):
            def drive(self, speed, rate):
                super().drive(-speed,rate)
            def rgb(self):
                return RGB['GRUEN' if self.speed else '-']
        sim = Reverse([]).run()
        self.assertIn("Richtung pruefen",sim.messages())
        self.assertGreater(sim.position,-11)
        self.assertGreater(len(sim.events('drive')),1)
        self.stopped(sim)

    def test_backtracking_after_progress(self):
        class RollBack(Simulation):
            def wait(self, ms):
                super().wait(ms)
                if self.speed and self.now >= 3000:
                    self.position -= 0.32 * ms
        sim = RollBack([]).run()
        self.assertIn("Richtung pruefen",sim.messages())
        self.assertGreater(sim.position,66)
        self.stopped(sim)

    def test_preflight_latency_warning(self):
        for delay in (14,15,24):
            class Lag(Simulation):
                calls = 0
                def pressed(self):
                    return ["RIGHT"] if self.now < 650 else ["DOWN"]
                def rgb(self):
                    self.calls += 1
                    if self.calls == 4:
                        self.wait(delay)
                    return RGB['GRUEN']
            sim = Lag().run()
            self.assertIn(('Langsam ' if delay >= 15 else 'Max ') + str(delay)+' ms',sim.messages())
            self.assertEqual(sim.events('led')[-2][2], 'ORANGE' if delay >= 15 else 'GRUEN')
            self.assertEqual(sim.calls,10)
            self.assertFalse(sim.events('drive'))

    def test_preflight_resets_maximum(self):
        class Twice(Simulation):
            def pressed(self):
                if self.now >= 1200:
                    return ["DOWN"]
                return ["RIGHT"] if self.now < 100 or 600 <= self.now < 700 else []
            def rgb(self):
                self.wait(18 if self.now < 100 else 2)
                return RGB["GELB"]
        sim = Twice().run()
        self.assertIn("Langsam 18 ms",sim.messages())
        self.assertIn("Max 2 ms",sim.messages())
        self.assertFalse(sim.events("drive"))

    def test_two_keys_do_not_start(self):
        class Chord(Simulation):
            def pressed(self):
                return ["CENTER","UP"] if self.now < 3000 else ["DOWN"]
        sim = Chord().run()
        self.assertNotIn('START',sim.messages())
        self.assertFalse(sim.events("drive"))

    def test_rgb_timeout_boundary(self):
        for delay in (14,15,16):
            class Lag(Simulation):
                def rgb(self):
                    if self.speed and self.now == 2510:
                        self.wait(10)
                        self.wait(delay-10)
                    return super().rgb()
            sim = Lag(a4_course(210)).run()
            if delay < 15:
                self.assertEqual(sim.seen, ORDER)
            else:
                self.assertIn("S3 zu langsam",sim.messages())
                self.assertEqual(sim.stop_time(),2510+delay)
                self.assertFalse(sim.seen)
            self.stopped(sim)

    def test_meter_invalid(self):
        for sample in [(101,10,1),(10,0),None,(1,False,3),(1,2,float("nan"))]:
            class Bad(Simulation):
                def rgb(self):
                    return sample
            sim = Bad().run(HERE / "rgb_messen.py")
            self.assertIn("S3 pruefen",sim.messages())
            self.assertFalse(sim.events("drive"))

    def test_after_abort_still_moving(self):
        class Rolling(Simulation):
            def wheel_speed(self, port):
                return 45
        sim = Rolling([],down=2700).run()
        self.assertIn("Raeder pruefen",sim.messages())
        self.assertEqual(sim.stop_time(),2700)
        self.assertEqual(sim.braked, {"B","C"})

    def test_meter(self):
        class Meter(Simulation):
            def pressed(self):
                return ["CENTER"] if self.now < 600 else ["DOWN"]
            def rgb(self):
                return (self.now//50, 48, 9)
        sim = Meter().run(HERE / 'rgb_messen.py')
        self.assertIn('(6, 48, 9)', sim.messages())
        self.assertEqual(len(sim.console.splitlines()), 10)
        self.assertFalse(sim.events("drive"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
