#!/usr/bin/env python3
"""Render the GitHub contribution calendar as 3D towers with a snake that eats them.

Usage:
  GITHUB_TOKEN=... python scripts/snake3d.py --user Jason-Omondi --out dist
  python scripts/snake3d.py --demo --out dist     # random data, no network

Writes github-snake-3d.svg (light) and github-snake-3d-dark.svg (dark).
Standard library only. The animation is SMIL, which GitHub renders in <img> tags.
"""
import argparse
import json
import math
import os
import random
import urllib.request

LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
          "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

THEMES = {
    "dark": {
        "levels": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
        "snake": {"body": "#22d3ee", "outline": "#0b4250", "sheen": "#cffafe",
                  "marks": "#0e7490", "eye": "#0f172a", "tongue": "#f43f5e"},
    },
    "light": {
        "levels": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "snake": {"body": "#06b6d4", "outline": "#083344", "sheen": "#ecfeff",
                  "marks": "#0e7490", "eye": "#0f172a", "tongue": "#e11d48"},
    },
}

S = 14.0                        # cell size in px
EX = (0.96 * S, 0.27 * S)       # screen step for +1 week
EY = (-0.46 * S, 0.50 * S)      # screen step for +1 weekday
HZ = 7.0                        # px of height per contribution level
SNAKE_Z = 4 * HZ + 7            # the snake glides just above the tallest tower
SPEED = 115.0                   # px per second along the route
BODY = 165.0                    # body length in px
# (stroke width, share of the body length): thick near the head, thin to the tail
LAYERS = [(2.6 + 7.4 * math.sin(i / 11 * math.pi / 2), 1.0 - 0.78 * i / 11) for i in range(12)]
REST = 0.08                     # fraction of the loop spent at rest before restarting


def fetch_calendar(user, token):
    query = """query($login:String!){user(login:$login){contributionsCollection{
      contributionCalendar{weeks{contributionDays{contributionLevel weekday}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        raise SystemExit(f"GraphQL error: {body['errors']}")
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {(w, d["weekday"]): LEVELS[d["contributionLevel"]]
            for w, week in enumerate(weeks) for d in week["contributionDays"]}


def demo_calendar(seed=7):
    rnd = random.Random(seed)
    cal = {}
    for w in range(53):
        for d in range(7):
            p = rnd.random()
            cal[(w, d)] = 0 if p < 0.55 else rnd.choice([1, 1, 2, 2, 3, 4])
    return cal


def tour(cal):
    """Greedy nearest-neighbour walk over the cells with contributions, as unit grid steps."""
    todo = {c for c, lvl in cal.items() if lvl > 0}
    pos = (0, 0)
    path = [pos]
    while todo:
        tgt = min(todo, key=lambda c: (abs(c[0] - pos[0]) + abs(c[1] - pos[1]), c))
        w, d = pos
        while w != tgt[0]:
            w += 1 if tgt[0] > w else -1
            path.append((w, d))
        while d != tgt[1]:
            d += 1 if tgt[1] > d else -1
            path.append((w, d))
        pos = tgt
        todo.discard(tgt)
    return path


def proj(w, d, z, ox, oy):
    return (ox + w * EX[0] + d * EY[0], oy + w * EX[1] + d * EY[1] - z)


def shade(hex_color, k):
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(c * k))) for c in (r, g, b))


def pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def smooth_route(points):
    """Path through the grid points with rounded corners. Returns (d, length, arrival length per point)."""
    if len(points) < 2:
        x, y = points[0]
        return f"M{x:.1f},{y:.1f} l0.1,0", 0.1, [0.0]
    mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    dist = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1])

    def qlen(p0, c, p1, n=12):
        prev, acc = p0, 0.0
        for i in range(1, n + 1):
            u = i / n
            q = ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * c[0] + u * u * p1[0],
                 (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * c[1] + u * u * p1[1])
            acc += dist(prev, q)
            prev = q
        return acc

    d = [f"M{points[0][0]:.1f},{points[0][1]:.1f}"]
    first = mid(points[0], points[1])
    d.append(f"L{first[0]:.1f},{first[1]:.1f}")
    length = dist(points[0], first)
    arrive = [0.0]
    cur = first
    for i in range(1, len(points) - 1):
        nxt = mid(points[i], points[i + 1])
        seg = qlen(cur, points[i], nxt)
        arrive.append(length + seg / 2)
        d.append(f"Q{points[i][0]:.1f},{points[i][1]:.1f} {nxt[0]:.1f},{nxt[1]:.1f}")
        length += seg
        cur = nxt
    length += dist(cur, points[-1])
    d.append(f"L{points[-1][0]:.1f},{points[-1][1]:.1f}")
    arrive.append(length)
    return " ".join(d), length, arrive


def draw_snake(d_attr, total, dur, m, c):
    """A tapered, outlined body that slides along the route, with a head and a flicking tongue."""
    gap = total + BODY + 50
    timing = f'dur="{dur:.2f}s" repeatCount="indefinite" keyTimes="0;{m:.4f};1"'

    def window(width, frac, color, extra=""):
        L = BODY * frac
        return (f'<use href="#route" fill="none" stroke="{color}" stroke-width="{width:.1f}" '
                f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{L:.1f} {gap:.1f}" {extra}>'
                f'<animate attributeName="stroke-dashoffset" {timing} '
                f'values="{L:.1f};{L - total:.1f};{L - total:.1f}"/></use>')

    out = [f'<defs><path id="route" d="{d_attr}"/></defs><g filter="url(#glow)">']
    out += [window(w + 2.4, f, c["outline"]) for w, f in LAYERS]
    out += [window(w, f, c["body"]) for w, f in LAYERS]
    # Scale bands, fixed to the body, clipped to its outline.
    out.append('<mask id="bodymask" maskUnits="userSpaceOnUse">'
               + "".join(window(w, f, "#fff") for w, f in LAYERS) + '</mask>')
    out.append(f'<use href="#route" fill="none" stroke="{c["marks"]}" stroke-width="12" stroke-opacity="0.55" '
               f'stroke-dasharray="2.2 6.5" mask="url(#bodymask)">'
               f'<animate attributeName="stroke-dashoffset" {timing} values="0;{-total:.1f};{-total:.1f}"/></use>')
    # Sheen along the top of the body.
    out += [window(w * 0.32, f * 0.97, c["sheen"], 'stroke-opacity="0.7" transform="translate(0,-1.8)"')
            for w, f in LAYERS[1:]]
    # Head.
    out.append(
        '<g>'
        f'<g><path d="M11,0 l5,0 l2.2,-1.8 M16,0 l2.2,1.8" stroke="{c["tongue"]}" stroke-width="1.1" '
        'fill="none" stroke-linecap="round">'
        '<animate attributeName="opacity" dur="0.9s" repeatCount="indefinite" '
        'keyTimes="0;0.35;0.4;0.6;0.65;1" values="0;0;1;1;0;0"/></path></g>'
        f'<ellipse cx="3" cy="0" rx="8.6" ry="6.4" fill="{c["outline"]}"/>'
        f'<ellipse cx="3" cy="0" rx="7.4" ry="5.3" fill="{c["body"]}"/>'
        f'<ellipse cx="3.5" cy="-1.6" rx="4.2" ry="1.4" fill="{c["sheen"]}" opacity="0.6"/>'
        f'<circle cx="6.4" cy="-2.9" r="1.3" fill="{c["eye"]}"/>'
        f'<circle cx="6.4" cy="2.9" r="1.3" fill="{c["eye"]}"/>'
        f'<animateMotion {timing} calcMode="linear" keyPoints="0;1;1" rotate="auto"><mpath href="#route"/></animateMotion>'
        '</g>')
    out.append("</g>")
    return "".join(out)


def render(cal, theme):
    t = THEMES[theme]
    weeks = max(w for w, _ in cal) + 1
    path = tour(cal)

    # Canvas bounds.
    corners = [proj(w, d, z, 0, 0) for w in (0, weeks) for d in (0, 7) for z in (0, SNAKE_Z + 8)]
    minx = min(x for x, _ in corners) - 12
    miny = min(y for _, y in corners) - 12
    maxx = max(x for x, _ in corners) + 12
    maxy = max(y for _, y in corners) + 12
    ox, oy = -minx, -miny
    W, H = maxx - minx, maxy - miny

    # The route: grid steps above the towers, with the corners rounded off.
    pts_ = [proj(w + .5, d + .5, SNAKE_Z, ox, oy) for (w, d) in path]
    d_attr, total, arrive = smooth_route(pts_)

    move = total / SPEED
    dur = move / (1 - REST)
    m = move / dur                                  # fraction of the loop spent moving
    eaten = {}
    for c, s_at in zip(path, arrive):
        if cal.get(c, 0) > 0 and c not in eaten:
            eaten[c] = s_at / total * m

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" '
           f'width="{W:.0f}" height="{H:.0f}">',
           "<defs>",
           '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%">'
           '<feGaussianBlur stdDeviation="2.2" result="b"/>'
           '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
           "</defs>"]

    # Floor tiles, then towers back to front.
    floor = t["levels"][0]
    for (w, d) in sorted(cal, key=lambda c: (c[0] + c[1], c[0])):
        base = [proj(w, d, 0, ox, oy), proj(w + 1, d, 0, ox, oy),
                proj(w + 1, d + 1, 0, ox, oy), proj(w, d + 1, 0, ox, oy)]
        inset = [(bx * 0.86 + cx * 0.14, by * 0.86 + cy * 0.14)
                 for (bx, by) in base
                 for (cx, cy) in [proj(w + .5, d + .5, 0, ox, oy)]]
        out.append(f'<polygon points="{pts(inset)}" fill="{floor}"/>')

    for (w, d) in sorted(cal, key=lambda c: (c[0] + c[1], c[0])):
        lvl = cal[(w, d)]
        if lvl == 0:
            continue
        g = 0.07                                    # gap between towers, in cells
        z = lvl * HZ
        a, b, c, e = (w + g, d + g), (w + 1 - g, d + g), (w + 1 - g, d + 1 - g), (w + g, d + 1 - g)
        top = [proj(*p, z, ox, oy) for p in (a, b, c, e)]
        right = [proj(*b, 0, ox, oy), proj(*c, 0, ox, oy), proj(*c, z, ox, oy), proj(*b, z, ox, oy)]
        front = [proj(*e, 0, ox, oy), proj(*c, 0, ox, oy), proj(*c, z, ox, oy), proj(*e, z, ox, oy)]
        col = t["levels"][lvl]
        te = eaten.get((w, d), m)
        k1, k2 = min(te + 0.004, 0.985), min(te + 0.03, 0.99)
        out.append('<g>'
                   f'<polygon points="{pts(right)}" fill="{shade(col, 0.62)}"/>'
                   f'<polygon points="{pts(front)}" fill="{shade(col, 0.80)}"/>'
                   f'<polygon points="{pts(top)}" fill="{col}"/>'
                   f'<animate attributeName="opacity" dur="{dur:.2f}s" repeatCount="indefinite" '
                   f'keyTimes="0;{k1:.4f};{k2:.4f};0.99;1" values="1;1;0;0;1"/>'
                   '</g>')

    out.append(draw_snake(d_attr, total, dur, m, t["snake"]))
    out.append("</svg>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user")
    ap.add_argument("--out", default="dist")
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()
    if args.demo:
        cal = demo_calendar()
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not (args.user and token):
            raise SystemExit("--user and GITHUB_TOKEN are required (or use --demo)")
        cal = fetch_calendar(args.user, token)
    os.makedirs(args.out, exist_ok=True)
    for theme, name in (("light", "github-snake-3d.svg"), ("dark", "github-snake-3d-dark.svg")):
        with open(os.path.join(args.out, name), "w", encoding="utf-8") as f:
            f.write(render(cal, theme))
    print(f"wrote {args.out}/github-snake-3d.svg and github-snake-3d-dark.svg")


if __name__ == "__main__":
    main()
