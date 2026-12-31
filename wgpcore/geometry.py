"""Periodic circuit geometry, independent of Pygame."""
import math
import numpy as np

# Original fictional circuits, redesigned around a long start/grid straight.
# Coordinates are (x, z) metres; first vertex is the timing line, not a corner.
LAYOUTS = {
    'VELOCE': [(0,0),(0,450),(-110,590),(-390,590),(-500,470),(-500,220),(-420,145),(-500,60),(-500,-270),(-360,-410),(-130,-410),(0,-310)],
    'ARDENNES': [(0,0),(0,350),(-105,470),(-65,600),(-210,740),(-510,710),(-655,560),(-600,390),(-770,260),(-740,20),(-550,-70),(-470,-250),(-190,-420),(0,-320)],
    'PACIFICA': [(0,0),(0,320),(-140,440),(-265,370),(-350,510),(-485,450),(-590,590),(-800,510),(-865,320),(-750,170),(-570,180),(-490,40),(-570,-130),(-425,-310),(-150,-410),(0,-310)],
    'HARBOR': [(0,0),(0,320),(-120,430),(-340,430),(-400,330),(-330,230),(-475,205),(-600,285),(-690,170),(-690,25),(-570,-35),(-465,40),(-360,-105),(-440,-240),(-290,-385),(-100,-385),(0,-310)],
    'HIGHLANDS': [(0,0),(0,370),(-120,490),(-240,430),(-340,550),(-565,505),(-660,345),(-550,220),(-660,95),(-530,-10),(-360,40),(-270,-130),(-400,-285),(-240,-420),(-90,-410),(0,-315)],
    'ADRIATIC': [(0,0),(0,465),(-145,590),(-365,555),(-490,690),(-735,610),(-860,410),(-740,255),(-850,60),(-680,-135),(-480,-90),(-365,-275),(-475,-455),(-230,-560),(0,-420)],
    'VEGAS': [(0,0),(0,530),(-230,530),(-230,365),(-450,365),(-450,510),(-710,510),(-710,50),(-560,50),(-560,-150),(-310,-150),(-310,-400),(0,-400)],
}


def rounded_loop(vertices, spacing=5.0):
    """Round polygon corners using tangent quadratic Beziers, resample by arc length.

    Vertex 0 is intentionally collinear with its neighbours for a straight seam.
    """
    v = np.asarray(vertices, dtype=float)
    if len(v) < 4 or not np.isfinite(v).all():
        raise ValueError('Invalid circuit vertices')
    dense = [v[0]]
    for i in range(1, len(v)):
        p, c, q = v[i-1], v[i], v[(i+1)%len(v)]
        a, b = p-c, q-c
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        if min(la, lb) < 1:
            raise ValueError('Duplicate circuit vertex')
        trim = min(75., .32*la, .32*lb)
        start, end = c+a/la*trim, c+b/lb*trim
        dense.append(start)
        for t in np.linspace(0, 1, 65)[1:]:
            dense.append((1-t)**2*start+2*t*(1-t)*c+t*t*end)
    dense.append(v[0])
    dense = np.asarray(dense)
    lengths = np.linalg.norm(np.diff(dense,axis=0),axis=1)
    cumulative = np.r_[0., np.cumsum(lengths)]
    count = max(4, round(cumulative[-1]/spacing))
    target = np.linspace(0., cumulative[-1], count, endpoint=False)
    return np.column_stack([np.interp(target,cumulative,dense[:,j]) for j in range(2)])


def aero_zones(curvature, distances, length, threshold=.0035, min_length=85.):
    """Aero permitted only on sustained low-curvature stretches; leave corner margins."""
    safe = np.abs(curvature) < threshold
    result = []
    # Work in linear intervals; the start/finish may split a valid straight.
    start = None
    for i, flag in enumerate(np.r_[safe, False]):
        if flag and start is None:
            start = i
        elif not flag and start is not None:
            end = distances[i] if i < len(distances) else length
            lo = distances[start] + (15. if start else 0.)
            hi = end - (25. if i < len(distances) else 0.)
            if hi-lo >= min_length:
                result.append((float(lo),float(hi)))
            start = None
    return result


def project_polyline(points, vectors, lengths, cumulative, total, x, z, hint):
    """Closest segment projection; prefer local continuity, recover globally off-track."""
    n = len(points)
    p = np.array([x,z])
    def closest(indices):
        rel = p-points[indices]
        u = np.clip(np.sum(rel*vectors[indices],axis=1)/lengths[indices]**2,0.,1.)
        residual = rel-u[:,None]*vectors[indices]
        d2 = np.sum(residual**2,axis=1)
        j = int(np.argmin(d2))
        return int(indices[j]), float(u[j]), residual[j], float(d2[j])
    idx,u,res,d2 = closest((hint+np.arange(-20,21))%n)
    if d2 > 25.**2:
        idx,u,res,d2 = closest(np.arange(n))
    tangent = vectors[idx]/lengths[idx]
    lat = float(np.dot(res,[tangent[1],-tangent[0]]))
    # At a segment endpoint residual can be longitudinal; preserve distance magnitude.
    if abs(lat) < math.sqrt(d2)*.5:
        lat = math.copysign(math.sqrt(d2),lat)
    return idx,lat,float((cumulative[idx]+u*lengths[idx])%total)
