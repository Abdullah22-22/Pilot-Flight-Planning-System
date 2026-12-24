import { MAP } from "./mapConfig.js";

// =========================
// LAT/LON TO SVG COORDINATES
// =========================
export function latLonToSvg(lat, lon) {
  const x =
    ((lon - MAP.minLon) / (MAP.maxLon - MAP.minLon)) * MAP.width;

  const y =
    MAP.height -
    ((lat - MAP.minLat) / (MAP.maxLat - MAP.minLat)) * MAP.height;

  return { x, y };
}

// =========================
// SHORTEST PATH ON THE GLOBE
// Points between two airports, so the line matches the real flight
// =========================
export function greatCirclePoints(from, to, steps = 64) {
  const rad = Math.PI / 180;

  // Position on a globe with radius 1
  const toVector = ({ lat, lon }) => [
    Math.cos(lat * rad) * Math.cos(lon * rad),
    Math.cos(lat * rad) * Math.sin(lon * rad),
    Math.sin(lat * rad)
  ];

  const a = toVector(from);
  const b = toVector(to);
  const dot = a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const angle = Math.acos(Math.min(1, Math.max(-1, dot)));

  if (angle === 0) return [from, to];

  const points = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const wa = Math.sin((1 - t) * angle) / Math.sin(angle);
    const wb = Math.sin(t * angle) / Math.sin(angle);
    const [x, y, z] = a.map((value, k) => wa * value + wb * b[k]);

    points.push({
      lat: Math.atan2(z, Math.hypot(x, y)) / rad,
      lon: Math.atan2(y, x) / rad
    });
  }
  return points;
}

// =========================
// SPLIT AT THE 180 DEGREE LINE
// A path that leaves one edge of the map continues on the other edge
// =========================
export function splitAtMapEdge(points) {
  const lines = [[points[0]]];

  for (let i = 1; i < points.length; i++) {
    const prev = points[i - 1];
    const next = points[i];

    if (Math.abs(next.lon - prev.lon) > 180) {
      const edge = prev.lon > 0 ? 180 : -180;
      const nextLon = next.lon + 2 * edge;
      const t = (edge - prev.lon) / (nextLon - prev.lon);
      const lat = prev.lat + t * (next.lat - prev.lat);

      lines[lines.length - 1].push({ lat, lon: edge });
      lines.push([{ lat, lon: -edge }]);
    }

    lines[lines.length - 1].push(next);
  }
  return lines;
}