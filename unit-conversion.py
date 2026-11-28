# Authors: Jarrett Clark & Katherine Pavlak
# Class: CS 361: Software Engineering 1
# Fle: Unit Conversion Microservice
# Date Created: 7 Nov 2026
# Date Last Modified: 27 Nov 2026

import zmq
import json

UNIT_RATIOS = {
    # Distance convresions
    "inch": ("centimeter", 2.54),
    "in": ("cm", 2.54),
    "centimeter": ("inch", 1 / 2.54),
    "cm": ("in", 1 / 2.54),
    "foot": ("meter", 1 / 3.281),
    "ft": ("m", 1 / 3.281),
    "yard": ("meter", 1 / 1.094),
    "yd": ("m", 1 / 1.094),
    "meter": ("foot", 3.281),
    "m": ("ft", 3.281),
    "mile": ("kilometer", 1.609),
    "mi": ("km", 1.609),
    "kilometer": ("mile", 1 / 1.609),
    "km": ("mi", 1 / 1.609),

    # Weight convresions
    "ounce": ("gram", 28.35),
    "oz": ("g", 28.35),
    "gram": ("ounce", 1 / 28.35),
    "g": ("oz", 1 / 28.35),
    "pound": ("kilogram", 1 / 2.205),
    "lb": ("kg", 1 / 2.205),
    "kilogram": ("pound", 2.205),
    "kg": ("lb", 2.205),

    # Speed conversions
    "miles per hour": ("kilometers per hour", 1.609),
    "mph": ("kph", 1.609),
    "kilometers per hour": ("miles per hour", 1 / 1.609),
    "kph": ("mph", 1 / 1.609),
}

# Receive and send a JSON message with ZeroMQ. Assumes message received is valid JSON.
def start_unit_conversion_service():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind("tcp://*:5000")

    while True:
        json_received = socket.recv_string()
        data = json.loads(json_received)
        new_unit, new_value = convert_units(data["unit"], data["value"])
        new_json = {
            "unit": new_unit,
            "value": new_value
        }
        json_send = json.dumps(new_json)
        socket.send_string(json_send)

# Converts a value to a new unit. The new unit is automatically inferred by the source unit.
def convert_units(source_unit: str, source_value: float) -> tuple:
    unit = source_unit.lower()

    if unit in UNIT_RATIOS:
        new_unit, ratio = UNIT_RATIOS[unit]
        new_value = source_value * ratio
        return new_unit, new_value
    elif unit in ("f", "fahrenheit", "c", "celsius"):
        return convert_temperature(unit, source_value)
    else:
        return None, None

# Convert between C and F and vice versa.
def convert_temperature(source_unit: str, source_value: float) -> tuple:
    match source_unit.lower():
        case "f":
            new_unit = "c"
        case "fahrenheit":
            new_unit = "celsius"
        case "c":
            new_unit = "f"
        case "celsius":
            new_unit = "fahrenheit"
        case _:
            new_unit = None

    if new_unit in ("c", "celsius"):
        new_value = (source_value - 32) * (5/9)
    elif new_unit in ("f", "fahrenheit"):
        new_value = (source_value * (9/5)) + 32
    else:
        new_value = None

    return new_unit, new_value

if __name__ == "__main__":
    start_unit_conversion_service()