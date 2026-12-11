export type EdgeRoutePoint = { x: number; y: number };

export type GraphEdgeObstacle = {
  id: string;
  point: EdgeRoutePoint;
  radius: number;
};

export type GraphEdgeRoute = {
  path: string;
  midpoint: EdgeRoutePoint;
  routed: boolean;
};

type RouteOptions = {
  edgeId: string;
  source: EdgeRoutePoint;
  target: EdgeRoutePoint;
  sourceId: string;
  targetId: string;
  sourceRadius: number;
  targetRadius: number;
  obstacles: readonly GraphEdgeObstacle[];
};

const COLLISION_CLEARANCE = 12;
const SAMPLE_COUNT = 20;

function distancePointToSegment(
  point: EdgeRoutePoint,
  start: EdgeRoutePoint,
  end: EdgeRoutePoint,
): number {
  const dx = end.x - start.x;
  const dy = end.y - start.y;
  const lengthSquared = dx * dx + dy * dy;
  if (lengthSquared === 0) return Math.hypot(point.x - start.x, point.y - start.y);
  const t = Math.max(
    0,
    Math.min(1, ((point.x - start.x) * dx + (point.y - start.y) * dy) / lengthSquared),
  );
  return Math.hypot(point.x - (start.x + t * dx), point.y - (start.y + t * dy));
}

function trimTowards(center: EdgeRoutePoint, toward: EdgeRoutePoint, radius: number): EdgeRoutePoint {
  const dx = toward.x - center.x;
  const dy = toward.y - center.y;
  const distance = Math.max(1, Math.hypot(dx, dy));
  const inset = Math.min(radius, Math.max(0, distance / 2 - 1));
  return { x: center.x + (dx / distance) * inset, y: center.y + (dy / distance) * inset };
}

function quadraticPoint(
  start: EdgeRoutePoint,
  control: EdgeRoutePoint,
  end: EdgeRoutePoint,
  t: number,
): EdgeRoutePoint {
  const inverse = 1 - t;
  return {
    x: inverse * inverse * start.x + 2 * inverse * t * control.x + t * t * end.x,
    y: inverse * inverse * start.y + 2 * inverse * t * control.y + t * t * end.y,
  };
}

function clearSegment(
  start: EdgeRoutePoint,
  end: EdgeRoutePoint,
  obstacles: readonly GraphEdgeObstacle[],
): boolean {
  return obstacles.every(
    (obstacle) =>
      distancePointToSegment(obstacle.point, start, end) > obstacle.radius + COLLISION_CLEARANCE,
  );
}

function clearQuadratic(
  start: EdgeRoutePoint,
  control: EdgeRoutePoint,
  end: EdgeRoutePoint,
  obstacles: readonly GraphEdgeObstacle[],
): boolean {
  let previous = start;
  for (let index = 1; index <= SAMPLE_COUNT; index += 1) {
    const current = quadraticPoint(start, control, end, index / SAMPLE_COUNT);
    if (!clearSegment(previous, current, obstacles)) return false;
    previous = current;
  }
  return true;
}

function stableHash(value: string): number {
  let hash = 0;
  for (let index = 0; index < value.length; index += 1) {
    hash = (hash * 31 + value.charCodeAt(index)) | 0;
  }
  return Math.abs(hash);
}

function linePath(start: EdgeRoutePoint, end: EdgeRoutePoint): string {
  return `M ${start.x} ${start.y} L ${end.x} ${end.y}`;
}

function quadraticPath(start: EdgeRoutePoint, control: EdgeRoutePoint, end: EdgeRoutePoint): string {
  return `M ${start.x} ${start.y} Q ${control.x} ${control.y} ${end.x} ${end.y}`;
}

/**
 * Route a relationship around visible node bodies when its straight segment
 * would cross a third node. The candidate offsets are deterministic, so a
 * reload or a repeatable player-engine seed cannot make the graph jitter.
 */
export function routeGraphEdge({
  edgeId,
  source,
  target,
  sourceId,
  targetId,
  sourceRadius,
  targetRadius,
  obstacles,
}: RouteOptions): GraphEdgeRoute {
  const dx = target.x - source.x;
  const dy = target.y - source.y;
  const distance = Math.max(1, Math.hypot(dx, dy));
  const ux = dx / distance;
  const uy = dy / distance;
  const perpendicular = { x: -uy, y: ux };
  const midpoint = { x: (source.x + target.x) / 2, y: (source.y + target.y) / 2 };
  const relevantObstacles = obstacles.filter(
    (obstacle) => obstacle.id !== sourceId && obstacle.id !== targetId,
  );
  const straightStart = trimTowards(source, target, sourceRadius);
  const straightEnd = trimTowards(target, source, targetRadius);
  if (clearSegment(straightStart, straightEnd, relevantObstacles)) {
    return { path: linePath(straightStart, straightEnd), midpoint, routed: false };
  }

  const sign = stableHash(edgeId) % 2 === 0 ? 1 : -1;
  const baseOffset = Math.min(220, Math.max(78, distance * 0.3));
  const offsets = [
    baseOffset * sign,
    -baseOffset * sign,
    (baseOffset + 42) * sign,
    -(baseOffset + 42) * sign,
    (baseOffset + 84) * sign,
    -(baseOffset + 84) * sign,
  ];
  for (const offset of offsets) {
    const control = {
      x: midpoint.x + perpendicular.x * offset,
      y: midpoint.y + perpendicular.y * offset,
    };
    const start = trimTowards(source, control, sourceRadius);
    const end = trimTowards(target, control, targetRadius);
    if (!clearQuadratic(start, control, end, relevantObstacles)) continue;
    return {
      path: quadraticPath(start, control, end),
      midpoint: quadraticPoint(start, control, end, 0.5),
      routed: true,
    };
  }

  // A fallback route is still preferable to a line through a node. It keeps
  // the relationship visible when an unusually dense local neighbourhood
  // exhausts the collision-free candidates above.
  const fallbackOffset = (baseOffset + 126) * sign;
  const fallbackControl = {
    x: midpoint.x + perpendicular.x * fallbackOffset,
    y: midpoint.y + perpendicular.y * fallbackOffset,
  };
  const fallbackStart = trimTowards(source, fallbackControl, sourceRadius);
  const fallbackEnd = trimTowards(target, fallbackControl, targetRadius);
  return {
    path: quadraticPath(fallbackStart, fallbackControl, fallbackEnd),
    midpoint: quadraticPoint(fallbackStart, fallbackControl, fallbackEnd, 0.5),
    routed: true,
  };
}
