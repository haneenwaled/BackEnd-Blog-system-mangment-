import os
from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/monitoring", tags=["Monitoring"])


def read_logs():
    if not os.path.exists("logs/app.log"):
        return []
    with open("logs/app.log", "r") as f:
        return f.readlines()


def parse_stats(lines):
    stats = {"total": 0, "info": 0, "warning": 0, "error": 0, "critical": 0, "debug": 0}
    for line in lines:
        stats["total"] += 1
        if "CRITICAL" in line: stats["critical"] += 1
        elif "ERROR"   in line: stats["error"] += 1
        elif "WARNING" in line: stats["warning"] += 1
        elif "INFO"    in line: stats["info"] += 1
        elif "DEBUG"   in line: stats["debug"] += 1
    return stats


@router.get("/logs")
def get_logs():
    lines = read_logs()
    stats = parse_stats(lines)
    parsed = []
    for line in reversed(lines[-100:]):
        parts = line.strip().split("|")
        if len(parts) >= 3:
            parsed.append({
                "time":    parts[0].strip(),
                "level":   parts[1].strip(),
                "logger":  parts[2].strip(),
                "message": " | ".join(p.strip() for p in parts[3:]),
                "dashboard_url": "http://127.0.0.1:8000/monitoring/dashboard"
            })
    return {"stats": stats, "total": len(parsed), "logs": parsed}


@router.get("/stats")
def get_stats():
    lines = read_logs()
    return parse_stats(lines)


@router.get("/dashboard", response_class=HTMLResponse)
def get_dashboard():
    lines = read_logs()
    stats = parse_stats(lines)

    response_times = []
    error_logs = []
    for line in lines:
        if "RESPONSE" in line and "ms" in line:
            try:
                time_val = float(line.split("|")[-1].replace("ms", "").strip())
                response_times.append(time_val)
            except: pass
        if "ERROR" in line or "CRITICAL" in line:
            error_logs.append(line.strip())

    avg_time   = round(sum(response_times) / len(response_times), 2) if response_times else 0
    error_rate = round((stats["error"] / stats["total"]) * 100, 1) if stats["total"] > 0 else 0
    health     = "Healthy" if stats["critical"] == 0 and error_rate < 10 else "Degraded"
    health_color = "#3b6d11" if health == "Healthy" else "#a32d2d"

    rows = ""
    for line in reversed(lines[-50:]):
        line  = line.strip()
        parts = line.split("|")
        time_p  = parts[0].strip() if len(parts) > 0 else ""
        level_p = parts[1].strip() if len(parts) > 1 else ""
        msg_p   = " | ".join(p.strip() for p in parts[3:]) if len(parts) > 3 else line

        if   "CRITICAL" in level_p: left, bg = "#7c0000", "#fff0f0"
        elif "ERROR"    in level_p: left, bg = "#e24b4a", "#fff1f1"
        elif "WARNING"  in level_p: left, bg = "#ba7517", "#fffbeb"
        elif "DEBUG"    in level_p: left, bg = "#888888", "#f8f8f8"
        else:                       left, bg = "#378add", "#ffffff"

        rows += f"""<div style="display:flex;gap:12px;padding:8px 14px;margin-bottom:4px;
            border-radius:8px;border-left:3px solid {left};background:{bg};
            font-family:monospace;font-size:12px">
            <span style="color:#999;min-width:145px;flex-shrink:0">{time_p}</span>
            <span style="min-width:75px;font-weight:500;color:{left};flex-shrink:0">{level_p}</span>
            <span style="color:#444">{msg_p}</span>
        </div>"""

    recent_errors = "".join(
        f'<div style="font-family:monospace;font-size:11px;color:#a32d2d;padding:4px 0;border-bottom:0.5px solid #fcc">{e}</div>'
        for e in error_logs[-5:]
    ) or "<p style='color:#888;font-size:12px'>No errors</p>"

    return f"""<!DOCTYPE html><html><head>
    <title>Monitoring Dashboard</title>
    <meta http-equiv="refresh" content="10">
    <style>
        *{{box-sizing:border-box;margin:0;padding:0}}
        body{{font-family:system-ui,sans-serif;background:#f8f8f7;padding:28px;color:#1a1a1a}}
        .grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:24px}}
        .grid2{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:24px}}
        .card{{background:#fff;border-radius:10px;padding:18px;border:0.5px solid #e8e8e8}}
        .label{{font-size:12px;color:#888;margin-bottom:6px}}
        .value{{font-size:28px;font-weight:500}}
        h2{{font-size:20px;font-weight:500;margin-bottom:4px}}
        .sub{{font-size:12px;color:#888;margin-bottom:20px}}
        .section-title{{font-size:15px;font-weight:500;margin-bottom:12px}}
    </style></head><body>
    <h2>Blog system — monitoring dashboard</h2>
    <p class="sub">Auto-refresh every 10s</p>

    <div class="grid">
        <div class="card"><p class="label">Total requests</p>
            <p class="value" style="color:#378add">{stats['total']}</p></div>
        <div class="card"><p class="label">Avg response time</p>
            <p class="value" style="color:#185fa5">{avg_time}ms</p></div>
        <div class="card"><p class="label">Error rate</p>
            <p class="value" style="color:#a32d2d">{error_rate}%</p></div>
        <div class="card"><p class="label">System health</p>
            <p class="value" style="font-size:20px;margin-top:6px;color:{health_color}">{health}</p></div>
    </div>

    <div class="grid">
        <div class="card"><p class="label">DEBUG</p>
            <p class="value" style="color:#888">{stats['debug']}</p></div>
        <div class="card"><p class="label">INFO</p>
            <p class="value" style="color:#3b6d11">{stats['info']}</p></div>
        <div class="card"><p class="label">WARNING</p>
            <p class="value" style="color:#854f0b">{stats['warning']}</p></div>
        <div class="card"><p class="label">ERROR / CRITICAL</p>
            <p class="value" style="color:#a32d2d">{stats['error'] + stats['critical']}</p></div>
    </div>

    <div class="grid2">
        <div class="card"><p class="section-title">Recent errors</p>{recent_errors}</div>
        <div class="card"><p class="section-title">Log level breakdown</p>
            <p style="font-size:13px;color:#888;margin-top:8px">DEBUG: {stats['debug']}</p>
            <p style="font-size:13px;color:#3b6d11;margin-top:6px">INFO: {stats['info']}</p>
            <p style="font-size:13px;color:#854f0b;margin-top:6px">WARNING: {stats['warning']}</p>
            <p style="font-size:13px;color:#a32d2d;margin-top:6px">ERROR: {stats['error']}</p>
            <p style="font-size:13px;color:#7c0000;margin-top:6px">CRITICAL: {stats['critical']}</p>
        </div>
    </div>

    <p class="section-title">Recent activity</p>
    {rows}
    </body></html>"""