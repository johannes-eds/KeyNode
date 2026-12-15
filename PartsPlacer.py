#!/usr/bin/env python3
"""Arrange components in a 3x5 KiCad grid and preview their positions."""

import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt


SCRIPT_FOLDER = Path(__file__).resolve().parent
INPUT_CSV = SCRIPT_FOLDER / "KeyNode-all-pos.csv"
OUTPUT_CSV = SCRIPT_FOLDER / "KeyNode-placed-3x5.csv"

GRID_COLUMNS = 3
GRID_ROWS = 5

# Grid spacing, in millimetres.
PITCH_X = 19.05
PITCH_Y = 19.05

# Reference-number starting points.
KEY_CAP_START = 42
KEY_RESISTOR_START = 22
LED_CAP_START = 20

# Component offsets, in millimetres.
KEY_CAP1_OFFSET = (-1.0, 2.9)
KEY_CAP2_OFFSET = (0.0, 2.9)
KEY_RESISTOR_OFFSET = (1.0, 2.9)
LED_CAP_OFFSET = (2.3, -2.8)

# Component rotations, in degrees.
KEY_CAP1_ROTATION = 90.0
KEY_CAP2_ROTATION = -90.0
KEY_RESISTOR_ROTATION = -90.0
LED_CAP_ROTATION_OFFSET = 180.0

# Position assigned to components that are not explicitly placed.
UNPLACED_POSITION = (-20.0, 0.0)

# SW1 position, in millimetres.
SW1_POSITION = (9.525, -44.8)

# Key layout, top to bottom and left to right.
# Numbers are zero-based: 0 maps to HALL1, 1 to HALL2, and so on.
KEY_LAYOUT = [
    [3, 5, 7],
    [2, 11, 9],
    [4, 10, 12],
    [1, 8, 14],
    [0, 6, 13],
]

# Keep components paired with their original HALL references.
# For example, HALL1 keeps C42, C43, and R22.
KEY_ORDER = [f"HALL{i}" for i in range(1, 16)]

KEY_COMPONENTS = {
    f"HALL{key_number + 1}": {
        "position": (column * PITCH_X, -row * PITCH_Y),
        "rotation": 180.0,
    }
    for row, row_keys in enumerate(KEY_LAYOUT)
    for column, key_number in enumerate(row_keys)
}

# Additional component positions and rotations.
EXTRA_COMPONENTS = {
    "U2": {"position": (PITCH_X / 2, -1.5 * PITCH_Y), "rotation": 0.0},
    "U5": {
        "position": (
            1.5 * PITCH_X + 1 - 0.35,
            -1.5 * PITCH_Y - 0.25,
        ),
        "rotation": 180.0,
    },
    "SW1": {"position": SW1_POSITION, "rotation": 180.0},
    "U1": {
        "position": (
            1.5 * PITCH_X - 2 - 0.15,
            -(2.5 * PITCH_Y - 1),
        ),
        "rotation": -90.0,
    },
    "U12": {"position": (4.0, -80.95), "rotation": 180.0},
    "C74": {"position": (0.9275 + 0.5, -81.775), "rotation": -90.0},
    "C73": {"position": (-0.125 + 0.5, -81.775), "rotation": -90.0},
    "C75": {"position": (6.585, -80.475), "rotation": 90.0},
    "NT1": {"position": (31.35, -46.6475), "rotation": 90.0},
}

# RGB components with absolute coordinates (x, y, rotation).
RGB_COMPONENTS = {
    "U4": {"position": (21.825, -22.775), "rotation": -90.0},
    "R9": {"position": (22.325, -25.275), "rotation": 90.0},
    "C13": {"position": (21.325, -25.275), "rotation": -90.0},
    "LED_EX1": {"position": (-4.1, -72), "rotation": 0.0},
    "R12": {"position": (0.2, -72), "rotation": 0.0},
    "U6": {"position": (0.04, -73.1), "rotation": 0.0},
    "D9": {"position": (-4.5 + 0.405, -78.5), "rotation": 180.0},
}

# SWD components with absolute coordinates (x, y, rotation).
SWD_COMPONENTS = {
    "SWD1": {"position": (-4.1, -14.85), "rotation": 0.0},
    "U11": {"position": (-4.1, -21.5), "rotation": -90.0},
}

# Boot0 and debug jumpers with absolute coordinates (x, y, rotation).
JUMPER_COMPONENTS = {
    "JP1": {"position": (-3.6, -52.6), "rotation": 0.0},
    "JP2": {"position": (1.0, -52.6), "rotation": 0.0},
}

# LED capacitors with absolute coordinates (x, y, rotation).
ABSOLUTE_LED_CAPS = {
    "C17": {"position": (-4.5 + 0.405, -80.9), "rotation": 180.0},
}

# Status LED components at absolute positions, in millimetres.
STATUS_LED_COMPONENTS = {
    "D8": {"position": (16.05 + 1.9, -14.5 + 0.15), "rotation": -90.0},
    "D6": {"position": (17.60 + 1.9, -14.5 + 0.15), "rotation": 90.0},
    "D7": {"position": (18.70 + 1.9, -14.5 + 0.15), "rotation": -90.0},
    "D4": {"position": (19.80 + 1.9, -14.5 + 0.15), "rotation": 90.0},
    "D5": {"position": (20.90 + 1.9, -14.5 + 0.15), "rotation": -90.0},
    "D3": {"position": (22.55 + 1.9, -14.5 + 0.15), "rotation": 90.0},
    "R8": {"position": (22.55 + 1.9, -16.7 + 0.15), "rotation": -90.0},
    "D1": {"position": (23.65 + 1.9, -14.5 + 0.15), "rotation": 90.0},
    "R5": {"position": (23.65 + 1.9, -16.7 + 0.15), "rotation": -90.0},
    "R13": {"position": (16.60 + 1.9, -12.9 + 0.15), "rotation": 0.0},
}

# MCU quartz components relative to U2, in millimetres.
MCU_QUARTZ_COMPONENTS = {
    "Y1": {"offset": (-5.36, -6.65), "rotation": 180.0},
    "C1": {"offset": (-4.75, -4.35), "rotation": 180.0},
    "C3": {"offset": (-8.0, -5.8), "rotation": 90.0},
    "R4": {"offset": (-7.4, -4.08), "rotation": 180.0},
}

# MCU decoupling components relative to U2, in millimetres.
MCU_DECOUPLING_COMPONENTS = {
    "C4": {"offset": (3.2, 6.7), "rotation": 180.0},
    "C5": {"offset": (-2.73, -6.15), "rotation": -90.0},
    "C6": {"offset": (4.75, -4.15), "rotation": 0.0},
    "C7": {"offset": (3.2, 5.7), "rotation": 180.0},
    "C10": {"offset": (-6.15, 2.75), "rotation": 180.0},
    "C9": {"offset": (-6.15, 3.75), "rotation": 180.0},
    "FB1": {"offset": (-6.15, 5.15), "rotation": 0.0},
    "C12": {"offset": (-7.6, 3.25), "rotation": -90.0},
}

# Supply components relative to U1, in millimetres.
SUPPLY_COMPONENTS = {
    "R3": {"offset": (-1.4, -5.0), "rotation": 180.0},
    "R2": {"offset": (4.5, 3.75), "rotation": 180.0},
    "R1": {"offset": (4.5, 2.2), "rotation": 180.0},
    "D2": {"offset": (3.6, -2.8), "rotation": 90.0},
    "C8": {"offset": (5.7, -5.0), "rotation": 0.0},
    "U3": {"offset": (5.7, -2.8), "rotation": -90.0},
    "C11": {"offset": (5.7, -0.6), "rotation": 0.0},
    "C2": {"offset": (1.9, -4.325), "rotation": 180.0},
}

# CH334U components relative to U5, in millimetres.
CH334U_COMPONENTS = {
    "Y2": {"offset": (4.4, 6.4), "rotation": 180.0},
    "C14": {"offset": (3.125, -5.55), "rotation": 90.0},
    "C15": {"offset": (-4.225, -0.8), "rotation": 90.0},
    "C16": {"offset": (-5.2, -0.8), "rotation": 90.0},
    "R11": {"offset": (-4.7, 0.95), "rotation": 0.0},
    "R10": {"offset": (-4.7, 1.95), "rotation": 0.0},
}

# USB resistors relative to U2, in millimetres.
USB_RESISTORS = {
    "R6": {"offset": (9.0, -4.45), "rotation": 180.0},
    "R7": {"offset": (9.0, -6.0), "rotation": 180.0},
}

# Reset-network offsets from SW1, in millimetres.
RESET_COMPONENTS = {
    "R18": {"offset": (-5.0, -3.775), "rotation": 90.0},
    "C19": {"offset": (-4.0, -3.775), "rotation": -90.0},
    "R14": {"offset": (-2.2, -3.775), "rotation": -90.0},
    "R15": {"offset": (-1.2, -3.775), "rotation": 90.0},
    "R20": {"offset": (-0.2, -3.775), "rotation": 90.0},
    "Q1": {"offset": (-4.1, -6.5), "rotation": 180.0},
    "R19": {"offset": (-1.15, -5.35), "rotation": 0.0},
    "Q2": {"offset": (0.75, -6.5), "rotation": 180.0},
    "R21": {"offset": (3.25, -6.0), "rotation": 90.0},
    "R16": {"offset": (4.55, -4.6), "rotation": -90.0},
    "C18": {"offset": (5.0, -8.5), "rotation": -90.0},
    "D10": {"offset": (2.05, -3.775), "rotation": 180.0},
    "R17": {"offset": (3.25, -8.0), "rotation": -90.0},
}

# Resistors relative to mounting holes, in millimetres.
HOLE_RESISTORS = {
    "R37": {
        "hole": "H1",
        "offset": (-0.825, -3.5),
        "rotation": 180.0,
    },
}

# USB offsets from the specified grid position, in millimetres.
USB_RIGHT_OFFSET = (-4.1, 4.2)
USB_LEFT_OFFSET = (-USB_RIGHT_OFFSET[0], USB_RIGHT_OFFSET[1])
USB_ROTATION = 0.0

USB_PLACEMENTS = {
    "USB1": {"grid_position": (2, 0), "offset": USB_RIGHT_OFFSET},
    "USB4": {"grid_position": (1, 2), "offset": USB_LEFT_OFFSET},
    "USB3": {"grid_position": (2, 2), "offset": USB_LEFT_OFFSET},
    "USB2": {"grid_position": (3, 2), "offset": USB_LEFT_OFFSET},
}

# Offsets and rotations for USB-associated components.
USB_D_OFFSET = (0.0, -6.5)
USB_U_OFFSET = (0.125, -8.7)
USB_U_X_ADJUSTMENT = 0
USB_D_ROTATION = 180.0
USB_U_ROTATION = 90.0

USB_ATTACHED_COMPONENTS = {
    "USB1": {"D": "D11", "U": "U7"},
    "USB2": {"D": "D12", "U": "U8"},
    "USB3": {"D": "D13", "U": "U9"},
    "USB4": {"D": "D14", "U": "U10"},
}

# USB capacitors: offsets are relative to the USB connector.
USB_CAP_OFFSET = (-4.55, 0.55)
USB_CAP_OFFSET_2 = (-6.85, 0.55)
USB_CAP_OFFSET_3 = (-9.15, 0.55)
USB_CAP_ROTATION_OFFSET = -90.0

USB_CAPACITORS = {
    "USB2": [("C76", USB_CAP_OFFSET), ("C79", USB_CAP_OFFSET_2)],
    "USB3": [("C77", USB_CAP_OFFSET), ("C80", USB_CAP_OFFSET_2)],
    "USB4": [
        ("C78", USB_CAP_OFFSET),
        ("C81", USB_CAP_OFFSET_2),
        ("C82", USB_CAP_OFFSET_3),
    ],
}

# Mounting holes at the centres of the four corner 2x2 sensor groups.
HOLE_ORDER = ["H1", "H2", "H3", "H4"]
HOLE_POSITIONS = {
    "H1": (PITCH_X / 2, -PITCH_Y / 2),
    "H2": (2 * PITCH_X - PITCH_X / 2, -PITCH_Y / 2),
    "H3": (PITCH_X / 2, -4 * PITCH_Y + PITCH_Y / 2),
    "H4": (2 * PITCH_X - PITCH_X / 2, -4 * PITCH_Y + PITCH_Y / 2),
}

# LED positions and rotations, reassigned to match the numbering in the image.
LED_COMPONENTS = {
    # Horizontal gaps, top to bottom; left LED then right LED.
    "LED18": {"position": (0.5 * PITCH_X, 0 * PITCH_Y), "rotation": 90.0},
    "LED17": {"position": (1.5 * PITCH_X, 0 * PITCH_Y), "rotation": 90.0},
    "LED8": {"position": (0.5 * PITCH_X, -1 * PITCH_Y), "rotation": -90.0},
    "LED6": {"position": (1.5 * PITCH_X, -1 * PITCH_Y), "rotation": 90.0},
    "LED9": {"position": (0.5 * PITCH_X, -2 * PITCH_Y), "rotation": -90.0},
    "LED5": {"position": (1.5 * PITCH_X, -2 * PITCH_Y), "rotation": 90.0},
    "LED10": {"position": (0.5 * PITCH_X, -3 * PITCH_Y), "rotation": -90.0},
    "LED4": {"position": (1.5 * PITCH_X, -3 * PITCH_Y), "rotation": 90.0},
    "LED11": {"position": (0.5 * PITCH_X, -4 * PITCH_Y), "rotation": -90.0},
    "LED12": {"position": (1.5 * PITCH_X, -4 * PITCH_Y), "rotation": -90.0},

    # Vertical gaps, top to bottom; left, centre, then right.
    "LED19": {"position": (0 * PITCH_X, -0.5 * PITCH_Y), "rotation": 0.0},
    "LED7": {"position": (1 * PITCH_X, -0.5 * PITCH_Y), "rotation": 180.0},
    "LED16": {"position": (2 * PITCH_X, -0.5 * PITCH_Y), "rotation": 180.0},
    "LED20": {"position": (0 * PITCH_X, -1.5 * PITCH_Y), "rotation": 0.0},
    "LED1": {"position": (1 * PITCH_X, -1.5 * PITCH_Y), "rotation": 180.0},
    "LED15": {"position": (2 * PITCH_X, -1.5 * PITCH_Y), "rotation": 180.0},
    "LED21": {"position": (0 * PITCH_X, -2.5 * PITCH_Y), "rotation": 0.0},
    "LED2": {"position": (1 * PITCH_X, -2.5 * PITCH_Y), "rotation": 180.0},
    "LED14": {"position": (2 * PITCH_X, -2.5 * PITCH_Y), "rotation": 180.0},
    "LED22": {"position": (0 * PITCH_X, -3.5 * PITCH_Y), "rotation": 0.0},
    "LED3": {"position": (1 * PITCH_X, -3.5 * PITCH_Y), "rotation": 0.0},
    "LED13": {"position": (2 * PITCH_X, -3.5 * PITCH_Y), "rotation": 180.0},
}

LED_ORDER = [f"LED{i}" for i in range(1, 23)]


def get_rotation(row):
    """Return a row's rotation in degrees, treating a blank value as zero."""
    value = row.get("Rot", "")
    return float(value) if str(value).strip() else 0.0


def rotate_offset(offset, rotation_degrees):
    """Rotate an (x, y) offset by an angle in degrees."""
    angle = math.radians(rotation_degrees)
    dx, dy = offset
    return (
        dx * math.cos(angle) - dy * math.sin(angle),
        dx * math.sin(angle) + dy * math.cos(angle),
    )


def build_component_references():
    """Build mappings for key capacitors, resistors, and LED capacitors."""
    key_cap_refs = {
        key_ref: (
            f"C{KEY_CAP_START + 2 * index}",
            f"C{KEY_CAP_START + 2 * index + 1}",
        )
        for index, key_ref in enumerate(KEY_ORDER)
    }
    key_resistor_refs = {
        key_ref: f"R{KEY_RESISTOR_START + index}"
        for index, key_ref in enumerate(KEY_ORDER)
    }
    led_cap_refs = [
        f"C{LED_CAP_START + index}"
        for index in range(len(LED_ORDER))
    ]
    return key_cap_refs, key_resistor_refs, led_cap_refs


def get_placed_references(key_cap_refs, key_resistor_refs, led_cap_refs):
    """Return all component references that this script explicitly places."""
    usb_attached_refs = {
        ref
        for components in USB_ATTACHED_COMPONENTS.values()
        for ref in components.values()
    }
    usb_cap_refs = {
        cap_ref
        for capacitors in USB_CAPACITORS.values()
        for cap_ref, _ in capacitors
    }

    return (
        set(KEY_COMPONENTS)
        | set(HOLE_ORDER)
        | set(HOLE_RESISTORS)
        | set(LED_COMPONENTS)
        | {ref for refs in key_cap_refs.values() for ref in refs}
        | set(key_resistor_refs.values())
        | set(led_cap_refs)
        | set(EXTRA_COMPONENTS)
        | set(RGB_COMPONENTS)
        | set(SWD_COMPONENTS)
        | set(JUMPER_COMPONENTS)
        | set(ABSOLUTE_LED_CAPS)
        | set(STATUS_LED_COMPONENTS)
        | set(MCU_QUARTZ_COMPONENTS)
        | set(MCU_DECOUPLING_COMPONENTS)
        | set(SUPPLY_COMPONENTS)
        | set(CH334U_COMPONENTS)
        | set(USB_RESISTORS)
        | set(RESET_COMPONENTS)
        | set(USB_PLACEMENTS)
        | usb_cap_refs
        | usb_attached_refs
    )


def validate_references(rows, required_refs):
    """Check that the input CSV contains every required component reference."""
    by_ref = {row["Ref"]: row for row in rows}
    missing_refs = required_refs - by_ref.keys()

    if missing_refs:
        raise ValueError(
            "Reference(s) not found in the CSV: "
            + ", ".join(sorted(missing_refs))
        )

    return by_ref


def place_relative_components(by_ref, components, origin_x, origin_y):
    """Place components using offsets relative to an origin."""
    for ref, settings in components.items():
        dx, dy = settings["offset"]
        by_ref[ref]["PosX"] = str(origin_x + dx)
        by_ref[ref]["PosY"] = str(origin_y + dy)
        by_ref[ref]["Rot"] = str(settings["rotation"] % 360.0)


def place_components(
    by_ref,
    key_cap_refs,
    key_resistor_refs,
    led_cap_refs,
):
    """Assign positions and rotations to the configured components."""

    # Place keys and their associated capacitors and resistors.
    for ref, settings in KEY_COMPONENTS.items():
        x, y = settings["position"]
        key_rotation = settings["rotation"] % 360.0

        by_ref[ref]["PosX"] = str(x)
        by_ref[ref]["PosY"] = str(y)
        by_ref[ref]["Rot"] = str(key_rotation)

        key_parts = [
            (key_cap_refs[ref][0], KEY_CAP1_OFFSET, KEY_CAP1_ROTATION),
            (key_cap_refs[ref][1], KEY_CAP2_OFFSET, KEY_CAP2_ROTATION),
            (
                key_resistor_refs[ref],
                KEY_RESISTOR_OFFSET,
                KEY_RESISTOR_ROTATION,
            ),
        ]

        for part_ref, offset, part_rotation in key_parts:
            dx, dy = rotate_offset(offset, key_rotation)
            by_ref[part_ref]["PosX"] = str(x + dx)
            by_ref[part_ref]["PosY"] = str(y + dy)
            by_ref[part_ref]["Rot"] = str(
                (part_rotation + key_rotation) % 360.0
            )

    # Place mounting holes.
    for ref, (x, y) in HOLE_POSITIONS.items():
        by_ref[ref]["PosX"] = str(x)
        by_ref[ref]["PosY"] = str(y)

    # Place resistors relative to mounting holes.
    for ref, settings in HOLE_RESISTORS.items():
        hole_ref = settings["hole"]
        hole_x = float(by_ref[hole_ref]["PosX"])
        hole_y = float(by_ref[hole_ref]["PosY"])
        dx, dy = settings["offset"]

        by_ref[ref]["PosX"] = str(hole_x + dx)
        by_ref[ref]["PosY"] = str(hole_y + dy)
        by_ref[ref]["Rot"] = str(settings["rotation"] % 360.0)

    # Place additional components.
    for ref, settings in EXTRA_COMPONENTS.items():
        x, y = settings["position"]
        by_ref[ref]["PosX"] = str(x)
        by_ref[ref]["PosY"] = str(y)
        by_ref[ref]["Rot"] = str(settings["rotation"] % 360.0)

    # Place absolute-position component groups.
    absolute_groups = (
        RGB_COMPONENTS,
        SWD_COMPONENTS,
        JUMPER_COMPONENTS,
        ABSOLUTE_LED_CAPS,
        STATUS_LED_COMPONENTS,
    )
    for component_group in absolute_groups:
        for ref, settings in component_group.items():
            x, y = settings["position"]
            by_ref[ref]["PosX"] = str(x)
            by_ref[ref]["PosY"] = str(y)
            by_ref[ref]["Rot"] = str(settings["rotation"] % 360.0)

    # Place supply components relative to U1.
    u1_x = float(by_ref["U1"]["PosX"])
    u1_y = float(by_ref["U1"]["PosY"])
    place_relative_components(by_ref, SUPPLY_COMPONENTS, u1_x, u1_y)

    # Place MCU components and USB resistors relative to U2.
    u2_x = float(by_ref["U2"]["PosX"])
    u2_y = float(by_ref["U2"]["PosY"])
    place_relative_components(by_ref, MCU_QUARTZ_COMPONENTS, u2_x, u2_y)
    place_relative_components(by_ref, MCU_DECOUPLING_COMPONENTS, u2_x, u2_y)
    place_relative_components(by_ref, USB_RESISTORS, u2_x, u2_y)

    # Place CH334U components relative to U5.
    u5_x = float(by_ref["U5"]["PosX"])
    u5_y = float(by_ref["U5"]["PosY"])
    place_relative_components(by_ref, CH334U_COMPONENTS, u5_x, u5_y)

    # Place reset-network components relative to SW1.
    sw1_x = float(by_ref["SW1"]["PosX"])
    sw1_y = float(by_ref["SW1"]["PosY"])
    place_relative_components(by_ref, RESET_COMPONENTS, sw1_x, sw1_y)

    # Place USB connectors relative to fixed grid positions.
    for ref, settings in USB_PLACEMENTS.items():
        grid_row, grid_column = settings["grid_position"]
        grid_x = grid_column * PITCH_X
        grid_y = -grid_row * PITCH_Y
        offset_x, offset_y = settings["offset"]

        by_ref[ref]["PosX"] = str(grid_x + offset_x)
        by_ref[ref]["PosY"] = str(grid_y + offset_y)
        by_ref[ref]["Rot"] = str(USB_ROTATION % 360.0)

    # Place each USB's diode and IC relative to its connector.
    component_settings = {
        "D": (USB_D_OFFSET, USB_D_ROTATION),
        "U": (USB_U_OFFSET, USB_U_ROTATION),
    }

    for usb_ref, components in USB_ATTACHED_COMPONENTS.items():
        usb = by_ref[usb_ref]
        usb_x = float(usb["PosX"])
        usb_y = float(usb["PosY"])

        mirror_x = (
            -1.0
            if USB_PLACEMENTS[usb_ref]["offset"][0] < 0
            else 1.0
        )

        for role, component_ref in components.items():
            (offset_x, offset_y), rotation = component_settings[role]
            x_adjustment = USB_U_X_ADJUSTMENT if role == "U" else 0.0

            by_ref[component_ref]["PosX"] = str(
                usb_x + mirror_x * offset_x + x_adjustment
            )
            by_ref[component_ref]["PosY"] = str(usb_y + offset_y)
            by_ref[component_ref]["Rot"] = str(rotation % 360.0)

    # Place USB capacitors relative to their connectors.
    for usb_ref, capacitors in USB_CAPACITORS.items():
        usb = by_ref[usb_ref]
        for cap_ref, (dx, dy) in capacitors:
            by_ref[cap_ref]["PosX"] = str(float(usb["PosX"]) + dx)
            by_ref[cap_ref]["PosY"] = str(float(usb["PosY"]) + dy)
            by_ref[cap_ref]["Rot"] = str(
                (float(usb["Rot"]) + USB_CAP_ROTATION_OFFSET) % 360.0
            )

    # Place LEDs.
    for ref, settings in LED_COMPONENTS.items():
        x, y = settings["position"]
        led_rotation = settings["rotation"] % 360.0
        by_ref[ref]["PosX"] = str(x)
        by_ref[ref]["PosY"] = str(y)
        by_ref[ref]["Rot"] = str(led_rotation)

    # Place each LED capacitor relative to its LED.
    for led_ref, cap_ref in zip(LED_ORDER, led_cap_refs):
        led = by_ref[led_ref]
        cap = by_ref[cap_ref]
        led_rotation = get_rotation(led)

        dx, dy = rotate_offset(LED_CAP_OFFSET, led_rotation)
        cap["PosX"] = str(float(led["PosX"]) + dx)
        cap["PosY"] = str(float(led["PosY"]) + dy)
        cap["Rot"] = str(
            (led_rotation + LED_CAP_ROTATION_OFFSET) % 360.0
        )


def show_preview(rows, by_ref, key_cap_refs, key_resistor_refs, led_cap_refs):
    """Preview placed components; markers do not represent footprint sizes."""
    fig, ax = plt.subplots()

    def scatter_refs(refs, marker, label, annotate=False, fontsize=8):
        selected = [by_ref[ref] for ref in refs]
        ax.scatter(
            [float(row["PosX"]) for row in selected],
            [float(row["PosY"]) for row in selected],
            marker=marker,
            label=label,
        )

        if annotate:
            for row in selected:
                ax.annotate(
                    row["Ref"],
                    (float(row["PosX"]), float(row["PosY"])),
                    xytext=(4, 4),
                    textcoords="offset points",
                    fontsize=fontsize,
                )

    key_cap_ref_list = [
        ref for refs in key_cap_refs.values() for ref in refs
    ]
    key_resistor_ref_list = list(key_resistor_refs.values())
    usb_attached_ref_list = [
        ref
        for components in USB_ATTACHED_COMPONENTS.values()
        for ref in components.values()
    ]
    usb_cap_ref_list = [
        cap_ref
        for capacitors in USB_CAPACITORS.values()
        for cap_ref, _ in capacitors
    ]

    scatter_refs(list(KEY_COMPONENTS), "o", "Hall sensors", annotate=True)
    scatter_refs(list(LED_COMPONENTS), "^", "LEDs", annotate=True, fontsize=7)
    scatter_refs(key_cap_ref_list, "v", "Key capacitors")
    scatter_refs(key_resistor_ref_list, "D", "Key resistors")
    scatter_refs(led_cap_refs, "P", "LED capacitors")
    scatter_refs(HOLE_ORDER, "s", "Mounting holes", annotate=True)
    scatter_refs(
        list(HOLE_RESISTORS),
        "D",
        "Mounting-hole resistors",
        annotate=True,
    )
    scatter_refs(
        list(EXTRA_COMPONENTS),
        "*",
        "Additional components",
        annotate=True,
    )
    scatter_refs(list(RGB_COMPONENTS), "P", "RGB components", annotate=True)
    scatter_refs(list(SWD_COMPONENTS), "P", "SWD components", annotate=True)
    scatter_refs(
        list(JUMPER_COMPONENTS),
        "P",
        "Boot0/debug jumpers",
        annotate=True,
    )
    scatter_refs(
        list(ABSOLUTE_LED_CAPS),
        "v",
        "LED capacitors (absolute)",
        annotate=True,
    )
    scatter_refs(
        list(STATUS_LED_COMPONENTS),
        "P",
        "Status LED components",
        annotate=True,
    )
    scatter_refs(
        list(SUPPLY_COMPONENTS),
        "P",
        "Supply components",
        annotate=True,
    )
    scatter_refs(
        list(MCU_QUARTZ_COMPONENTS),
        "P",
        "MCU quartz components",
        annotate=True,
    )
    scatter_refs(
        list(MCU_DECOUPLING_COMPONENTS),
        "s",
        "MCU decoupling components",
        annotate=True,
    )
    scatter_refs(
        list(CH334U_COMPONENTS),
        "P",
        "CH334U components",
        annotate=True,
    )
    scatter_refs(list(USB_RESISTORS), "D", "USB resistors", annotate=True)
    scatter_refs(
        list(RESET_COMPONENTS),
        "P",
        "Reset-network components",
        annotate=True,
    )
    scatter_refs(list(USB_PLACEMENTS), "X", "USB connectors", annotate=True)
    scatter_refs(
        usb_attached_ref_list,
        "P",
        "USB diodes and ICs",
        annotate=True,
    )
    scatter_refs(
        usb_cap_ref_list,
        "v",
        "USB capacitors",
        annotate=True,
    )

    placed_refs = get_placed_references(
        key_cap_refs, key_resistor_refs, led_cap_refs
    )
    unplaced_refs = {
        row["Ref"] for row in rows
        if row["Ref"] not in placed_refs
    }
    if unplaced_refs:
        scatter_refs(
            sorted(unplaced_refs),
            "x",
            "Unplaced components moved to (-20, 0)",
            annotate=True,
        )

    ax.set_title("Component positions (markers are not to scale)")
    ax.set_xlabel("PosX (mm)")
    ax.set_ylabel("PosY (mm)")
    ax.set_aspect("equal", adjustable="datalim")
    ax.grid(True)
    ax.legend()
    fig.tight_layout()
    plt.show()


def main():
    expected_keys = {f"HALL{i}" for i in range(1, 16)}
    expected_leds = {f"LED{i}" for i in range(1, 23)}

    if set(KEY_COMPONENTS) != expected_keys:
        raise ValueError("KEY_COMPONENTS must define HALL1 through HALL15.")

    if set(LED_COMPONENTS) != expected_leds:
        raise ValueError("LED_COMPONENTS must define LED1 through LED22.")

    if not INPUT_CSV.is_file():
        raise FileNotFoundError(f"Input CSV not found: {INPUT_CSV}")

    with INPUT_CSV.open("r", newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        fieldnames = reader.fieldnames

        if (
            not fieldnames
            or not {"Ref", "PosX", "PosY", "Rot"}.issubset(fieldnames)
        ):
            raise ValueError(
                "CSV must contain Ref, PosX, PosY, and Rot columns."
            )

        rows = list(reader)

    key_cap_refs, key_resistor_refs, led_cap_refs = (
        build_component_references()
    )
    placed_refs = get_placed_references(
        key_cap_refs, key_resistor_refs, led_cap_refs
    )
    by_ref = validate_references(rows, placed_refs)

    place_components(
        by_ref,
        key_cap_refs,
        key_resistor_refs,
        led_cap_refs,
    )

    # Move all components not explicitly placed to the configured position.
    for row in rows:
        if row["Ref"] not in placed_refs:
            row["PosX"] = str(UNPLACED_POSITION[0])
            row["PosY"] = str(UNPLACED_POSITION[1])

    # Write every input component, including those moved to (-20, 0).
    with OUTPUT_CSV.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    show_preview(
        rows,
        by_ref,
        key_cap_refs,
        key_resistor_refs,
        led_cap_refs,
    )
    print(f"Edited CSV saved to: {OUTPUT_CSV}")


if __name__ == "__main__":
    main()