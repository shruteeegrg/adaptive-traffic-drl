#!/usr/bin/env bash
# Regenerates the three-way (T) signalized junction network with SUMO's netconvert.
#
# One traffic-light-controlled junction "A1" at the centre, three arms with boundary junctions at their ends:
#   B1 = east, B3 = west (the through road), B4 = south (the side road that joins it).
# The ids match the four-way network (scripts/generate_network.sh) so routes and edge names read the same way.
#
# Usage: ./scripts/generate_t_network.sh [output_path]
set -euo pipefail

OUT="${1:-configs/t_junction.net.xml}"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

cat > "$TMP_DIR/t.nod.xml" <<'XML'
<nodes>
    <node id="A1" x="0" y="0" type="traffic_light"/>
    <node id="B1" x="100" y="0" type="priority"/>
    <node id="B3" x="-100" y="0" type="priority"/>
    <node id="B4" x="0" y="-100" type="priority"/>
</nodes>
XML

cat > "$TMP_DIR/t.edg.xml" <<'XML'
<edges>
    <edge id="A1B1" from="A1" to="B1" numLanes="1" speed="13.9"/>
    <edge id="B1A1" from="B1" to="A1" numLanes="1" speed="13.9"/>
    <edge id="A1B3" from="A1" to="B3" numLanes="1" speed="13.9"/>
    <edge id="B3A1" from="B3" to="A1" numLanes="1" speed="13.9"/>
    <edge id="A1B4" from="A1" to="B4" numLanes="1" speed="13.9"/>
    <edge id="B4A1" from="B4" to="A1" numLanes="1" speed="13.9"/>
</edges>
XML

netconvert --node-files="$TMP_DIR/t.nod.xml" --edge-files="$TMP_DIR/t.edg.xml" --tls.default-type=static -o "$OUT"
echo "Wrote $OUT"
