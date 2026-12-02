"""Evaluate an agent-authored weight function on a model_mesh_repair preview."""

import json
import math
import struct
from pathlib import Path


def select(preview, source_sha256, target_node_id, influence):
    """Return an MCP spatial.weights value. influence(x, y, z) runs in the workspace."""
    data = memoryview(Path(preview).read_bytes())
    magic, version, total, size, kind = struct.unpack_from("<4sIII4s", data)
    if (magic, version, total, kind) != (b"glTF", 2, len(data), b"JSON"):
        raise ValueError("expected a GLB selection preview")
    doc = json.loads(bytes(data[20:20 + size]))
    length, kind = struct.unpack_from("<I4s", data, 20 + size)
    binary = data[28 + size:]
    if kind != b"BIN\0" or len(binary) != length:
        raise ValueError("incomplete GLB binary chunk")
    node = int(target_node_id.removeprefix("node_"))
    if node < 0 or target_node_id != f"node_{node}":
        raise ValueError("invalid target node ID")
    mesh = doc["meshes"][doc["nodes"][node]["mesh"]]
    report = mesh["extras"]["contentFactorySpatialSelection"]
    if (report["sourceSha256"], report["targetNodeId"]) != (source_sha256, target_node_id):
        raise ValueError("preview belongs to a different scene revision or instance")

    vertices = []
    for primitive, part in enumerate(report["primitives"]):
        accessor = doc["accessors"][part["worldPositionsAccessor"]]
        view = doc["bufferViews"][accessor["bufferView"]]
        if (accessor["type"], accessor["componentType"], view["buffer"]) != ("VEC3", 5126, 0):
            raise ValueError("expected a float32 world-position accessor")
        start = view.get("byteOffset", 0)
        end = start + view["byteLength"]
        stride = view.get("byteStride", 12)
        offset = start + accessor.get("byteOffset", 0)
        count = accessor["count"]
        if start < 0 or end > length or offset < start or count <= 0 or stride < 12 or offset + (count - 1) * stride + 12 > end:
            raise ValueError("invalid world-position buffer bounds")
        for index in range(count):
            point = struct.unpack_from("<fff", binary, offset + stride * index)
            weight = float(influence(*point))
            if not math.isfinite(weight) or not 0 <= weight <= 1:
                raise ValueError(f"invalid influence at primitive {primitive}, vertex {index}")
            if weight:
                vertices.append({"primitiveIndex": primitive, "vertexIndex": index, "weight": weight})
    return {"sourceSha256": source_sha256, "targetNodeId": target_node_id, "vertices": vertices}
