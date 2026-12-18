import math
import sys
from pathlib import Path

import bpy

sys.path.append(str(Path(__file__).resolve().parent))

from _blender_helpers import (  # noqa: E402
    connector,
    cube,
    curve_tube,
    cylinder,
    export_asset,
    material,
    reset_scene,
)


def connector_def(name, type_id, position, rotation=(0, 0, 0, 1)):
    return {
        "id": name,
        "name": name.replace("-", " ").title(),
        "typeId": type_id,
        "source": "blender-node",
        "transform": {
            "position": list(position),
            "rotation": list(rotation),
        },
    }


def add_connector(defs, name, loc, type_id, size=0.12):
    connector(name, loc, type_id, size)
    defs.append(connector_def(name, type_id, loc))


def add_box_asset(asset_name, dims, color, connector_specs, bevel=0.02, metallic=0.0):
    reset_scene()
    mat = material(asset_name, color, metallic, 0.45)
    cube(asset_name, (0, 0, 0), dims, mat, bevel)
    defs = []
    for name, loc, type_id in connector_specs:
        add_connector(defs, name, loc, type_id)
    export_asset(asset_name, defs, dims)


def build_pontoon(asset_name, length, width, height):
    reset_scene()
    pe = material("rotomolded pe pontoon", (0.08, 0.11, 0.13, 1), 0, 0.58)
    shadow = material("molded groove shadow", (0.018, 0.022, 0.026, 1), 0, 0.7)
    cube("rounded pontoon body", (0, 0, 0), (length, width, height), pe, 0.08)
    for x in (-length * 0.24, length * 0.24):
        cube("wedge track recess", (x, 0, height * 0.48), (0.10, width * 0.82, 0.04), shadow, 0.01)
    cube("top flat seat", (0, 0, height * 0.53), (length * 0.76, width * 0.72, 0.025), shadow, 0.01)
    defs = []
    add_connector(defs, "wedge-track-left", (-length * 0.25, 0, height * 0.55), "wedge-track")
    add_connector(defs, "wedge-track-right", (length * 0.25, 0, height * 0.55), "wedge-track")
    add_connector(defs, "top-seat", (0, 0, height * 0.58), "pontoon-seat")
    add_connector(defs, "center-of-buoyancy", (0, 0, 0), "buoyancy-center", 0.18)
    export_asset(asset_name, defs, (length, width, height))


def build_section(asset_name, length, width, outrigger=False):
    reset_scene()
    steel = material("hot dipped galvanized steel", (0.52, 0.54, 0.51, 1), 0.78, 0.32)
    deck = material("serrated galvanized grating", (0.36, 0.38, 0.37, 1), 0.7, 0.36)
    dark = material("open grating shadow", (0.06, 0.065, 0.06, 1), 0.2, 0.7)
    h = 0.28

    for y in (-width / 2, width / 2):
        cube("longitudinal side beam", (0, y, 0), (length, 0.10, h), steel, 0.015)
    for x in (-length / 2, length / 2):
        cube("end transverse beam", (x, 0, 0), (0.10, width, h), steel, 0.015)
    for i in range(5):
        x = -length * 0.32 + i * length * 0.16
        cube("internal cross member", (x, 0, 0.01), (0.055, width * 0.86, 0.16), steel, 0.008)
    cube("grating deck outer frame", (0, 0, h / 2 + 0.015), (length * 0.92, width * 0.72, 0.035), deck, 0.006)
    for i in range(9):
        x = -length * 0.38 + i * length * 0.095
        cube("grating slot", (x, 0, h / 2 + 0.04), (0.024, width * 0.68, 0.012), dark, 0)

    for y in (-width * 0.34, width * 0.34):
        cube("pontoon cradle rail", (0, y, -0.19), (length * 0.70, 0.07, 0.08), steel, 0.01)
    for x in (-length / 2, length / 2):
        cylinder("coupling bushing", 0.09, width * 0.18, (x, 0, 0), steel, 32, (math.radians(90), 0, 0))

    if outrigger:
        cube("outer outrigger lug plate", (0, -width / 2 - 0.22, 0), (length * 0.48, 0.08, 0.22), steel, 0.015)

    defs = []
    add_connector(defs, "walkway-end-a", (-length / 2, 0, 0), "walkway-end", 0.18)
    add_connector(defs, "walkway-end-b", (length / 2, 0, 0), "walkway-end", 0.18)
    add_connector(defs, "coupling-axis-a", (-length / 2, 0, 0), "coupling-axis", 0.16)
    add_connector(defs, "coupling-axis-b", (length / 2, 0, 0), "coupling-axis", 0.16)
    add_connector(defs, "pontoon-seat-left", (0, -width * 0.34, -0.26), "pontoon-seat")
    add_connector(defs, "pontoon-seat-right", (0, width * 0.34, -0.26), "pontoon-seat")
    for x in (-length * 0.35, 0, length * 0.35):
        add_connector(defs, f"post-socket-{x:.1f}", (x, width / 2, h / 2 + 0.05), "railing-mount", 0.10)
    add_connector(defs, "mooring-seat-a", (-length * 0.25, -width / 2, 0), "weld-point")
    add_connector(defs, "mooring-seat-b", (length * 0.25, -width / 2, 0), "weld-point")
    export_asset(asset_name, defs, (length, width, h + 0.52))


def build_bolt():
    reset_scene()
    steel = material("galvanized m27 bolt", (0.58, 0.60, 0.57, 1), 0.82, 0.28)
    cylinder("m27 threaded shaft", 0.0135, 0.32, (0, 0, 0), steel, 48, (0, math.radians(90), 0))
    cylinder("hex bolt head", 0.034, 0.026, (-0.173, 0, 0), steel, 6, (0, math.radians(90), 0))
    defs = []
    add_connector(defs, "bolt-axis", (0, 0, 0), "bolt-axis")
    add_connector(defs, "nut-side", (0.16, 0, 0), "thread-end")
    export_asset("bolt-m27", defs, (0.35, 0.07, 0.07))


def build_nut():
    reset_scene()
    steel = material("galvanized m27 nut", (0.58, 0.60, 0.57, 1), 0.82, 0.28)
    cylinder("m27 hex nut", 0.035, 0.028, (0, 0, 0), steel, 6, (0, math.radians(90), 0))
    cylinder("visible center thread", 0.015, 0.031, (0, 0, 0), material("dark inner thread", (0.05, 0.05, 0.045, 1)), 36, (0, math.radians(90), 0))
    defs = []
    add_connector(defs, "bolt-axis", (0, 0, 0), "bolt-axis")
    export_asset("nut-m27", defs, (0.07, 0.07, 0.03))


def build_torsion_parts():
    add_box_asset("locking-bracket", (0.26, 0.08, 0.18), (0.52, 0.54, 0.51, 1), [
        ("bracket-seat", (0, 0, -0.09), "bracket-seat"),
        ("bolt-axis", (0, 0, 0.03), "bolt-axis"),
    ], 0.012, 0.78)
    reset_scene()
    rubber = material("black vulcanized insert", (0.012, 0.012, 0.01, 1), 0, 0.82)
    cylinder("vulcanized torsion bushing", 0.09, 0.20, (0, 0, 0), rubber, 64, (0, math.radians(90), 0))
    defs = []
    add_connector(defs, "section-a-coupling-axis", (-0.10, 0, 0), "coupling-axis")
    add_connector(defs, "section-b-coupling-axis", (0.10, 0, 0), "coupling-axis")
    export_asset("torsion-coupling-vulcanized-insert", defs, (0.20, 0.18, 0.18))
    reset_scene()
    steel = material("galvanized coupling pipe", (0.52, 0.54, 0.51, 1), 0.78, 0.32)
    cylinder("coupling pipe sleeve", 0.07, 0.36, (0, 0, 0), steel, 48, (0, math.radians(90), 0))
    defs = []
    add_connector(defs, "section-a-coupling-axis", (-0.18, 0, 0), "coupling-axis")
    add_connector(defs, "section-b-coupling-axis", (0.18, 0, 0), "coupling-axis")
    export_asset("coupling-pipe", defs, (0.36, 0.14, 0.14))
    add_box_asset("t-bracket", (0.28, 0.18, 0.24), (0.52, 0.54, 0.51, 1), [
        ("bracket-seat", (0, 0, -0.12), "bracket-seat"),
        ("section-a-coupling-axis", (-0.14, 0, 0.04), "coupling-axis"),
        ("section-b-coupling-axis", (0.14, 0, 0.04), "coupling-axis"),
    ], 0.012, 0.78)


def build_torsion_preview():
    reset_scene()
    steel = material("galvanized coupling preview steel", (0.52, 0.54, 0.51, 1), 0.78, 0.32)
    rubber = material("black vulcanized insert", (0.012, 0.012, 0.01, 1), 0, 0.82)
    cylinder("coupling pipe", 0.07, 0.36, (0, 0, 0), steel, 48, (0, math.radians(90), 0))
    cylinder("vulcanized insert", 0.09, 0.18, (0, 0, 0), rubber, 64, (0, math.radians(90), 0))
    cube("left locking bracket", (-0.22, 0, -0.05), (0.12, 0.12, 0.20), steel, 0.01)
    cube("right t bracket", (0.22, 0, -0.05), (0.12, 0.18, 0.20), steel, 0.01)
    cylinder("m27 bolt through assembly", 0.0135, 0.56, (0, 0, 0), steel, 48, (0, math.radians(90), 0))
    defs = []
    for name, loc, type_id in [
        ("section-a-coupling-axis", (-0.28, 0, 0), "coupling-axis"),
        ("section-b-coupling-axis", (0.28, 0, 0), "coupling-axis"),
        ("bolt-axis", (0, 0, 0), "bolt-axis"),
        ("nut-side", (0.29, 0, 0), "thread-end"),
        ("bracket-seat", (0, 0, -0.14), "bracket-seat"),
    ]:
        add_connector(defs, name, loc, type_id)
    export_asset("torsion-coupling", defs, (0.62, 0.22, 0.25))


def build_mooring_point():
    reset_scene()
    steel = material("heavy galvanized mooring point", (0.50, 0.52, 0.50, 1), 0.82, 0.28)
    cube("weld base plate", (0, 0, -0.03), (0.36, 0.16, 0.06), steel, 0.01)
    cube("vertical high load lug", (0, 0, 0.13), (0.20, 0.045, 0.28), steel, 0.012)
    cylinder("reinforced eye rim", 0.07, 0.052, (0, 0, 0.17), steel, 48, (math.radians(90), 0, 0))
    defs = []
    add_connector(defs, "weld-seat", (0, 0, -0.065), "weld-point")
    add_connector(defs, "shackle-eye", (0, 0, 0.17), "mooring-eye")
    add_connector(defs, "load-axis", (0, -0.10, 0.17), "load-axis")
    export_asset("heavy-load-mooring-point", defs, (0.36, 0.18, 0.34))


def build_railing():
    reset_scene()
    steel = material("galvanized railing steel", (0.55, 0.57, 0.54, 1), 0.75, 0.30)
    cylinder("railing vertical post", 0.025, 1.0, (0, 0, 0.5), steel, 32)
    cube("base socket plate", (0, 0, 0.025), (0.12, 0.12, 0.05), steel, 0.008)
    defs = []
    add_connector(defs, "post-socket", (0, 0, 0), "railing-mount")
    add_connector(defs, "rail-top", (0, 0, 1.0), "rail-seat")
    add_connector(defs, "rail-mid", (0, 0, 0.55), "rail-seat")
    add_connector(defs, "net-hook-seat", (0, -0.025, 0.45), "net-attachment")
    export_asset("railing-post", defs, (0.14, 0.14, 1.0))
    reset_scene()
    steel = material("galvanized railing tube", (0.55, 0.57, 0.54, 1), 0.75, 0.30)
    curve_tube("straight railing tube", [(-1.0, 0, 0), (1.0, 0, 0)], 0.022, steel)
    defs = []
    add_connector(defs, "start", (-1.0, 0, 0), "rail-seat")
    add_connector(defs, "end", (1.0, 0, 0), "rail-seat")
    export_asset("railing-tube", defs, (2.0, 0.05, 0.05))
    reset_scene()
    steel = material("galvanized net hook", (0.55, 0.57, 0.54, 1), 0.75, 0.30)
    curve_tube("up and down net hook", [(0, 0, -0.11), (0, 0, 0), (0.055, 0, 0.07), (0, 0, 0.12)], 0.010, steel)
    defs = []
    add_connector(defs, "net-hook-seat", (0, 0, 0), "net-attachment")
    export_asset("net-hook", defs, (0.12, 0.04, 0.25))


def build_net(asset_name, width, height):
    reset_scene()
    rope = material("synthetic net cord", (0.72, 0.88, 0.92, 1), 0, 0.78)
    for i in range(7):
        x = -width / 2 + i * width / 6
        curve_tube("vertical net strand", [(x, 0, -height / 2), (x, 0, height / 2)], 0.004, rope, 1)
    for i in range(5):
        z = -height / 2 + i * height / 4
        curve_tube("horizontal net strand", [(-width / 2, 0, z), (width / 2, 0, z)], 0.004, rope, 1)
    defs = []
    for name, loc in [
        ("net-attachment-a", (-width / 2, 0, height / 2)),
        ("net-attachment-b", (width / 2, 0, height / 2)),
        ("net-attachment-c", (-width / 2, 0, -height / 2)),
        ("net-attachment-d", (width / 2, 0, -height / 2)),
    ]:
        add_connector(defs, name, loc, "net-attachment", 0.08)
    export_asset(asset_name, defs, (width, 0.02, height))


def build_all():
    build_pontoon("pontoon-750l", 1.70, 0.72, 0.62)
    build_pontoon("pontoon-900l", 1.92, 0.78, 0.68)
    build_section("catamaran-section", 3.0, 1.20)
    build_section("i-section", 2.4, 1.00)
    build_section("outrigger-section", 2.4, 0.82, True)
    build_bolt()
    build_nut()
    build_torsion_parts()
    build_torsion_preview()
    build_mooring_point()
    build_railing()
    build_net("net-panel-side", 2.4, 1.8)
    build_net("net-panel-bottom", 2.4, 2.4)


if __name__ == "__main__":
    build_all()
