#!/usr/bin/env pybricks-micropython
# Team: Teodors Babins, Jeremias Bienz
# Hilfsprogramm fuer Pybricks EV3, S3 nach unten. Keine Motorbefehle.
# Mitte: zehn Proben. Unten: Ende. KI: Codex fuer Umsetzung und PC-Test.
from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor
from pybricks.parameters import Port, Button
from pybricks.tools import wait


def measure(sensor, brick):
    totals = [0, 0, 0]
    for index in range(10):
        for _ in range(5):
            if Button.DOWN in brick.buttons.pressed():
                return None
            wait(10)
        red, green, blue = sensor.rgb()
        sample = red, green, blue
        for value in sample:
            if type(value) not in (int, float) or not 0 <= value <= 100:
                raise ValueError("RGB")
        print(index + 1, sample)
        for channel in range(3):
            totals[channel] += sample[channel]
    return tuple(int(value / 10 + 0.5) for value in totals)


def main():
    brick = EV3Brick()
    try:
        sensor = ColorSensor(Port.S3)
        brick.screen.clear()
        brick.screen.print("S3: Mitte messen")
        brick.screen.print("Unten: Ende")
        held = False
        while True:
            buttons = brick.buttons.pressed()
            if Button.DOWN in buttons:
                return
            if Button.CENTER in buttons and not held:
                brick.screen.clear()
                brick.screen.print("Messen ...")
                average = measure(sensor, brick)
                if average is None:
                    return
                brick.screen.clear()
                brick.screen.print("RGB Mittel (10)")
                brick.screen.print(str(average))
                brick.screen.print("Mitte: neu")
                brick.screen.print("Unten: Ende")
            held = Button.CENTER in buttons
            wait(20)
    except (TypeError, ValueError, OSError) as error:
        brick.screen.clear()
        brick.screen.print("S3 pruefen")
        print(error)
        for _ in range(250):
            if Button.DOWN in brick.buttons.pressed():
                return
            wait(10)


if __name__ == "__main__":
    main()
