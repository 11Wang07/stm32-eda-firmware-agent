"""Validate the two deliberately small, single-sheet legacy KiCad fixtures."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# J1 pin, net, STM32 pin/pad, ESP32 GPIO/pad.
CONTRACT = [
    (1, "DBG_TX", "PA9", 30, 17, 10),
    (2, "DBG_RX", "PA10", 31, 18, 11),
    (3, "KEY1", "PB0", 18, 4, 4),
    (4, "KEY2", "PB1", 19, 5, 5),
    (5, "LED_EN", "PB12", 25, 6, 6),
    (6, "PWM_A", "PA0", 10, 7, 7),
    (7, "PWM_B", "PA1", 11, 15, 8),
]


def connections(board, schematic):
    library = (ROOT / f"{board}-cache.lib").read_text()
    nodes = {}
    for block in schematic.split("$Comp\n")[1:]:
        component = block.split("$EndComp")[0]
        symbol, ref = re.search(r"^L (\S+) (\S+)$", component, re.M).groups()
        x, y = map(int, re.search(r"^P (\d+) (\d+)$", component, re.M).groups())
        definition = library.split(f"DEF {symbol} ", 1)[1].split("ENDDEF")[0]
        for pin, pad, dx, dy in re.findall(r"^X (\S+) (\d+) (-?\d+) (-?\d+)", definition, re.M):
            nodes[x + int(dx), y - int(dy)] = (ref, pin, int(pad))
    labels = {(int(x), int(y)): net for x, y, net in re.findall(
        r"^Text Label (\d+) (\d+).*\n(\w+)$", schematic, re.M)}
    result = {}
    for wire in re.findall(r"^Wire Wire Line\n\s*([\d \t]+)$", schematic, re.M):
        x, y, xx, yy = map(int, wire.split())
        ends = [(x, y), (xx, yy)]
        connector, chip = sorted(nodes[p] for p in ends)
        net = next(labels[p] for p in ends if p in labels)
        if connector[0] != "J1" or chip[0] != "U1" or net in result:
            raise ValueError(f"{board}: invalid wire {net}")
        result[net] = (connector[2], chip[1], chip[2])
    return result


def check(target, sketch):
    source = connections("source", (ROOT / "source.sch").read_text())
    dest = connections("target", target)
    firmware = dict(re.findall(r"^constexpr int (\w+) = (\d+);$", sketch, re.M))
    if set(source) != set(dest) or len(dest) != len(CONTRACT):
        raise ValueError("signal set changed")
    for j, net, old, old_pad, gpio, new_pad in CONTRACT:
        if source.get(net) != (j, old, old_pad):
            raise ValueError(f"{net}: source wiring mismatch")
        if dest.get(net) != (j, f"GPIO{gpio}", new_pad):
            raise ValueError(f"{net}: target wiring mismatch")
        if firmware.get(net) != str(gpio):
            raise ValueError(f"{net}: firmware GPIO mismatch")


if __name__ == "__main__":
    target = (ROOT / "target.sch").read_text()
    sketch = (ROOT / "s3_demo/s3_demo.ino").read_text()
    if sys.argv[1:] == ["--fault"]:
        sketch = sketch.replace("PWM_B = 15;", "PWM_B = 7;")
    elif sys.argv[1:]:
        sys.exit("usage: verify.py [--fault]")
    try:
        check(target, sketch)
    except (KeyError, ValueError, StopIteration) as error:
        sys.exit(f"FAIL: {error}")
    print("PASS: 7 source and target nets, connector pins, package pads and firmware GPIOs")
