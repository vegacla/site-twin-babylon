import json
from pathlib import Path


CANONICAL_SPATIAL = {
    "unit": "meter",
    "upAxis": "Y",
    "forwardAxis": "Z",
    "handedness": "right",
}


class SpecError(ValueError):
    pass


def load_asset_build_spec(path):
    spec_path = Path(path)
    try:
        spec = json.loads(spec_path.read_text(encoding="utf8"))
    except json.JSONDecodeError as error:
        raise SpecError(f"{spec_path}: invalid JSON: {error}") from error

    validate_spec(spec, spec_path)
    return spec


def validate_spec(spec, spec_path):
    require_string(spec, "schemaVersion", spec_path)
    require_string(spec, "id", spec_path)
    require_string(spec, "name", spec_path)
    require_string(spec, "assetTypeId", spec_path)
    require_string(spec, "assetBuilder", spec_path)

    if spec.get("spatial") != CANONICAL_SPATIAL:
        raise SpecError(f"{spec_path}: spatial must match canonical convention")

    dimensions = require_object(spec, "dimensionsMeters", spec_path)
    for axis in ("width", "height", "depth"):
        require_positive_number(dimensions, axis, spec_path)

    materials = spec.get("materials", [])
    if not isinstance(materials, list):
        raise SpecError(f"{spec_path}: materials must be a list")
    material_ids = set()
    for item in materials:
        material_ids.add(require_string(item, "id", spec_path))
        color = item.get("color")
        if not isinstance(color, list) or len(color) not in (3, 4):
            raise SpecError(f"{spec_path}: material.color must have 3 or 4 numbers")
        for value in color:
            if not isinstance(value, (int, float)):
                raise SpecError(f"{spec_path}: material.color values must be numbers")

    parts = spec.get("parts", [])
    if not isinstance(parts, list):
        raise SpecError(f"{spec_path}: parts must be a list")
    part_ids = set()
    for part in parts:
        part_id = require_string(part, "id", spec_path)
        if part_id in part_ids:
            raise SpecError(f"{spec_path}: duplicate part id {part_id}")
        part_ids.add(part_id)
        require_string(part, "name", spec_path)
        require_string(part, "kind", spec_path)
        require_string(part, "materialId", spec_path)
        if part["materialId"] not in material_ids:
            raise SpecError(f"{spec_path}: part {part_id} references missing material {part['materialId']}")
        part_dimensions = require_object(part, "dimensionsMeters", spec_path)
        for axis in ("width", "height", "depth"):
            require_positive_number(part_dimensions, axis, spec_path)
        physical_role = None
        if part["kind"] in ("c-channel", "lug", "u-lug", "bushing", "perforated-antislip-plate"):
            physical_role = require_object(part, "physicalRole", spec_path)
        validate_transform(require_object(part, "transform", spec_path), spec_path)
        geometry = require_object(part, "geometry", spec_path)
        primitive = require_string(geometry, "primitive", spec_path)
        if primitive == "hollow-cylinder":
            outer_radius = require_positive_number(geometry, "outerRadius", spec_path)
            inner_radius = require_positive_number(geometry, "innerRadius", spec_path)
            if inner_radius >= outer_radius:
                raise SpecError(f"{spec_path}: part {part_id} innerRadius must be smaller than outerRadius")
        if primitive == "tube-path":
            require_positive_number(geometry, "tubeRadius", spec_path)
            points = geometry.get("points")
            if not isinstance(points, list) or len(points) < 2:
                raise SpecError(f"{spec_path}: part {part_id} geometry.points must have at least 2 points")
            for point in points:
                validate_vector3(point, spec_path, f"part {part_id} geometry.points")

    connectors = spec.get("connectors", [])
    if not isinstance(connectors, list):
        raise SpecError(f"{spec_path}: connectors must be a list")
    connector_ids = set()
    for connector in connectors:
        connector_id = require_string(connector, "id", spec_path)
        if connector_id in connector_ids:
            raise SpecError(f"{spec_path}: duplicate connector id {connector_id}")
        connector_ids.add(connector_id)
        require_string(connector, "name", spec_path)
        require_string(connector, "typeId", spec_path)
        validate_vector3(connector.get("position"), spec_path, "connector.position")
        validate_quaternion(connector.get("rotation"), spec_path, "connector.rotation")


def require_object(value, key, spec_path):
    item = value.get(key)
    if not isinstance(item, dict):
        raise SpecError(f"{spec_path}: {key} must be an object")
    return item


def require_string(value, key, spec_path):
    item = value.get(key)
    if not isinstance(item, str) or not item:
        raise SpecError(f"{spec_path}: {key} must be a non-empty string")
    return item


def require_positive_number(value, key, spec_path):
    item = value.get(key)
    if not isinstance(item, (int, float)) or item <= 0:
        raise SpecError(f"{spec_path}: {key} must be a positive number")
    return item


def validate_transform(transform, spec_path):
    validate_vector3(transform.get("position"), spec_path, "transform.position")
    validate_quaternion(transform.get("rotation"), spec_path, "transform.rotation")


def validate_vector3(value, spec_path, label):
    if not isinstance(value, list) or len(value) != 3:
        raise SpecError(f"{spec_path}: {label} must have 3 numbers")
    for item in value:
        if not isinstance(item, (int, float)):
            raise SpecError(f"{spec_path}: {label} values must be numbers")


def validate_quaternion(value, spec_path, label):
    if not isinstance(value, list) or len(value) != 4:
        raise SpecError(f"{spec_path}: {label} must have 4 numbers")
    for item in value:
        if not isinstance(item, (int, float)):
            raise SpecError(f"{spec_path}: {label} values must be numbers")
