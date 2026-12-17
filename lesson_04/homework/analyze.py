# Прогон логики скетчей и разбор CSV.
# АЦП смоделирован: шум на потенциометре, обрыв как raw 0 и 1023.

import math
import random
from pathlib import Path

random.seed(4)
ROOT = Path(__file__).resolve().parent


def stdev(xs):
    n = len(xs)
    if n < 2:
        return 0.0
    m = sum(xs) / n
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def volts(raw):
    return raw * 5.0 / 1023.0


def calibrate(v):
    return (v - 1.0) * 100.0 / 3.0


def noisy(center, spread=12):
    v = int(round(center + random.gauss(0, spread)))
    return max(0, min(1023, v))


def target_raw(t):
    if t < 8:
        return 360
    if t < 16:
        return 360 + (560 - 360) * (t - 8) / 8
    if t < 24:
        return 560 - (560 - 400) * (t - 16) / 8
    if t < 28:
        return None
    if t < 32:
        return 1024
    return 400


def run_thermostat():
    n = 8
    buf = [0] * n
    idx = 0
    total = 0
    heater = False
    rows = []
    t_ms = 0
    while t_ms < 40000:
        t_ms += 250
        t = t_ms / 1000
        goal = target_raw(t)
        if goal is None:
            raw = 0
        elif goal >= 1024:
            raw = 1023
        else:
            raw = noisy(goal)
        total -= buf[idx]
        buf[idx] = raw
        total += raw
        idx = (idx + 1) % n
        avg = total / float(n)
        v = volts(avg)
        ok = 5 < raw < 1018
        temp = calibrate(v)
        if not ok:
            heater = False
        elif temp < 40.0:
            heater = True
        elif temp > 45.0:
            heater = False
        rows.append((t_ms, raw, v, temp if ok else None, int(heater), int(ok)))
    return rows


def write_thermostat(rows):
    path = ROOT / "thermostat" / "telemetry.csv"
    lines = ["time_ms,raw,voltage,temp_c,heater,sensor_ok"]
    for t_ms, raw, v, temp, heater, ok in rows:
        temp_s = "" if temp is None else f"{temp:.2f}"
        lines.append(f"{t_ms},{raw},{v:.3f},{temp_s},{heater},{ok}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def plot_thermostat(rows):
    good = [(r[0] / 1000, calibrate(volts(r[1])), r[3], r[4]) for r in rows if r[5]]
    xs = [g[0] for g in good]
    raw_t = [g[1] for g in good]
    filt = [g[2] for g in good]
    w, h = 800, 420
    pad_l, pad_r, pad_t, pad_b = 56, 20, 24, 40

    def xmap(t):
        return pad_l + (t - xs[0]) / (xs[-1] - xs[0]) * (w - pad_l - pad_r)

    ymin, ymax = 0, 80

    def ymap(temp):
        return pad_t + (ymax - temp) / (ymax - ymin) * (h - pad_t - pad_b)

    def poly(vals):
        return " ".join(f"{xmap(xs[i]):.1f},{ymap(vals[i]):.1f}" for i in range(len(xs)))

    y40, y45 = ymap(40), ymap(45)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="#fff"/>',
        f'<line x1="{pad_l}" y1="{ymap(ymax)}" x2="{pad_l}" y2="{ymap(ymin)}" stroke="#222"/>',
        f'<line x1="{pad_l}" y1="{ymap(ymin)}" x2="{w - pad_r}" y2="{ymap(ymin)}" stroke="#222"/>',
        f'<line x1="{pad_l}" y1="{y40}" x2="{w - pad_r}" y2="{y40}" stroke="#c45c26" stroke-dasharray="5 4"/>',
        f'<line x1="{pad_l}" y1="{y45}" x2="{w - pad_r}" y2="{y45}" stroke="#1d4e89" stroke-dasharray="5 4"/>',
        f'<text x="{w - pad_r - 4}" y="{y40 - 4}" text-anchor="end" font-size="12" fill="#c45c26">40 C</text>',
        f'<text x="{w - pad_r - 4}" y="{y45 - 4}" text-anchor="end" font-size="12" fill="#1d4e89">45 C</text>',
        f'<polyline fill="none" stroke="#b9b9b9" stroke-width="1.2" points="{poly(raw_t)}"/>',
        f'<polyline fill="none" stroke="#111" stroke-width="1.8" points="{poly(filt)}"/>',
    ]
    for temp in range(0, 81, 20):
        y = ymap(temp)
        parts.append(f'<text x="8" y="{y + 4}" font-size="12" fill="#333">{temp}</text>')
    for sec in range(0, 41, 10):
        x = xmap(sec)
        parts.append(f'<text x="{x}" y="{h - 16}" text-anchor="middle" font-size="12" fill="#333">{sec}</text>')
    parts.append('<text x="400" y="16" text-anchor="middle" font-size="13" fill="#111">Серое: температура из raw. Чёрное: после среднего по 8.</text>')
    parts.append("</svg>")
    path = ROOT / "thermostat" / "plot.svg"
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def run_two():
    rows = []
    alarm = 0
    t_ms = 0
    while t_ms < 40000:
        t_ms += 50
        t = t_ms / 1000
        if 10 <= t < 18 or 30 <= t < 36:
            alarm = 1
        else:
            alarm = 0
        if t_ms % 500 != 0:
            continue
        if 25 <= t < 30:
            raw = 0
        else:
            raw = noisy(410, 10)
        ok = 5 < raw < 1018
        rows.append((t_ms, raw, volts(raw), alarm, int(ok)))
    return rows


def write_two(rows):
    path = ROOT / "two" / "telemetry.csv"
    lines = ["time_ms,raw_a,voltage_a,alarm_b,sensor_a_ok"]
    for t_ms, raw, v, alarm, ok in rows:
        lines.append(f"{t_ms},{raw},{v:.3f},{alarm},{ok}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def plot_two(rows):
    w, h = 800, 360
    pad_l, pad_r, pad_t, pad_b = 56, 20, 24, 40
    xs = [r[0] / 1000 for r in rows]
    ys = [r[1] if r[4] else None for r in rows]

    def xmap(t):
        return pad_l + t / 40 * (w - pad_l - pad_r)

    def ymap(raw):
        return pad_t + (700 - raw) / 700 * (h - pad_t - pad_b)

    pts = []
    for t, raw in zip(xs, ys):
        if raw is None:
            pts.append(None)
        else:
            pts.append(f"{xmap(t):.1f},{ymap(raw):.1f}")
    segs = []
    cur = []
    for p in pts:
        if p is None:
            if len(cur) > 1:
                segs.append(" ".join(cur))
            cur = []
        else:
            cur.append(p)
    if len(cur) > 1:
        segs.append(" ".join(cur))
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="#fff"/>',
        f'<rect x="{xmap(10)}" y="{pad_t}" width="{xmap(18) - xmap(10)}" height="{h - pad_t - pad_b}" fill="#f6e2e2"/>',
        f'<rect x="{xmap(30)}" y="{pad_t}" width="{xmap(36) - xmap(30)}" height="{h - pad_t - pad_b}" fill="#f6e2e2"/>',
        f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{h - pad_b}" stroke="#222"/>',
        f'<line x1="{pad_l}" y1="{h - pad_b}" x2="{w - pad_r}" y2="{h - pad_b}" stroke="#222"/>',
    ]
    for seg in segs:
        parts.append(f'<polyline fill="none" stroke="#111" stroke-width="1.6" points="{seg}"/>')
    for sec in range(0, 41, 10):
        parts.append(f'<text x="{xmap(sec)}" y="{h - 16}" text-anchor="middle" font-size="12">{sec}</text>')
    parts.append('<text x="400" y="16" text-anchor="middle" font-size="13">raw_a. Розовая полоса: тревога B.</text>')
    parts.append("</svg>")
    path = ROOT / "two" / "plot.svg"
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def report_thermostat(rows):
    stable = [r for r in rows if r[0] <= 8000 and r[5]]
    raw_s = stdev([r[1] for r in stable])
    filt_s = stdev([calibrate(volts(r[1])) and r[3] for r in stable])
    # r[3] is filtered temp
    filt_s = stdev([r[3] for r in stable])
    raw_temp_s = stdev([calibrate(volts(r[1])) for r in stable])
    fails = [r for r in rows if not r[5]]
    switches = []
    prev = rows[0][4]
    for r in rows[1:]:
        if r[4] != prev:
            switches.append((r[0], r[4], r[3]))
            prev = r[4]
    print("THERMOSTAT")
    print("rows", len(rows), "fail", len(fails))
    print("stable raw std", round(raw_s, 2), "raw temp std", round(raw_temp_s, 2), "filt temp std", round(filt_s, 2))
    print("switch", switches)
    print("fail sample", fails[0], fails[len(fails) // 2])
    print("head", rows[20])
    print("mid heat", [r for r in rows if r[0] == 12000][0])


def report_two(rows):
    alarm_rows = [r for r in rows if r[3] == 1]
    calm = [r[1] for r in rows if r[3] == 0 and r[4]]
    hot = [r[1] for r in rows if r[3] == 1 and r[4]]
    fails = [r for r in rows if not r[4]]
    print("TWO")
    print("rows", len(rows), "alarm share", round(len(alarm_rows) / len(rows), 3))
    print("std calm", round(stdev(calm), 2), "std alarm", round(stdev(hot), 2))
    print("fail", fails[0], "nfail", len(fails))
    print("stuck sample", [r for r in rows if r[0] == 32000][0])


if __name__ == "__main__":
    trows = run_thermostat()
    write_thermostat(trows)
    plot_thermostat(trows)
    report_thermostat(trows)
    urows = run_two()
    write_two(urows)
    plot_two(urows)
    report_two(urows)
