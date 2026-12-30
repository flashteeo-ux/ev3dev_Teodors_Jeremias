"""Nur auf dem Computer im Ordner EV3/3_Tests/MicroPython starten."""
import sys
import radmodell
if not __debug__:
    raise SystemExit("Tests ohne -O starten")
count = 0

# Der eigenstaendige Prozess benutzt das PC-Modell statt der EV3-Geraete.
if 'pybricks' in sys.modules:
    raise SystemExit("Nur in einem eigenen PC-Prozess ausfuehren.")
for key in ('pybricks', 'pybricks.hubs', 'pybricks.ev3devices',
            'pybricks.robotics', 'pybricks.parameters', 'pybricks.tools'):
    sys.modules[key] = radmodell
sys.path.insert(0, '../../1_Moodle')
import main as program

ev3 = program.ev3
full = (1, 2, 3, 4)


def run(*args, **kwargs):
    global count
    ev3.setup(*args, **kwargs)
    program.main()
    assert 'FEHLER' not in ev3.lines, ev3.lines
    assert not ev3.active and not ev3.sound and not ev3.overlap
    count += 1
    if ev3.starts:
        assert all(wheel.braked for wheel in ev3.wheels.values())


for width in (210, 297):
    for deceleration in (2000, 3000, 4000):
        run(full, width, deceleration)
        assert 'STOPP ROT' in ev3.lines and 'GR GE BL RO' in ev3.lines, ev3.lines
        assert ev3.notes[-4:] == [1047, 659, 262, 784]
        assert abs(ev3.heading()-360) < 2 and not ev3.moving()
        print(width, 'mm |', deceleration, 'Grad/s^2 | Weg ab Rotkante in mm',
              '%.2f' % (ev3.x - 20 - 3*width),
              '| Modellwinkel', '%.2f' % ev3.heading())

run((1, 2, 3))
assert 'Weglimit ohne Rot' in ev3.lines and abs(ev3.heading()-360) < 2
assert ev3.stop_at is not None and not 'STOPP ROT' in ev3.lines
run((4,))
assert 'Farben: 1/4' in ev3.lines and 'Fehlt: GR GE BL' in ev3.lines
assert ev3.notes == [550, 523, 659, 784, 784] and ev3.starts == 1
run((3, 2, 1, 4))
assert 'BL GE GR RO' in ev3.lines and ev3.notes[-4:] == [262, 659, 1047, 784]
run(full, cancel=3100)
assert 'Abgebrochen' in ev3.lines and 3100 <= ev3.stop_at <= 3120
run(full, cancel=750, menu=True)
assert 'S3 GRUEN' in ev3.lines and '10/10 gleich' in ev3.lines
assert ev3.starts == 0 and 'Abgebrochen' in ev3.lines
run(full, drag=0.65)
assert 'Radwege ungleich' in ev3.lines and 'STOPP ROT' not in ev3.lines
run(full, overrun=14)
assert any(msg in ev3.lines for msg in ('Winkel 373 Grad', 'Winkel 374 Grad')) and 'STOPP ROT' not in ev3.lines
run(full, plan=full)
assert 'Probe stimmt' in ev3.lines and ev3.notes[:4] == ev3.notes[-4:]
run((3, 2, 1, 4), plan=full)
assert 'Andere Folge' in ev3.lines
assert ev3.notes[:4] == [1047, 659, 262, 784]
assert ev3.notes[-4:] == [262, 659, 1047, 784]
for fault in ('stuck', 'jump'):
    run(full, angle_fault=fault)
    assert 'Winkel pruefen' in ev3.lines and 'STOPP ROT' not in ev3.lines
    assert 0 < ev3.heading() < 30
run(full, width=297, drag=0.96)
assert "STOPP ROT" not in ev3.lines and "Weglimit ohne Rot" in ev3.lines, ev3.lines
assert abs(ev3.y) > 105
print(count, "Modellfaelle bestanden.")
