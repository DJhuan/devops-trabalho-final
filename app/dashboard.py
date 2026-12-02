"""Single-page HTML dashboard with inline CSS (no external dependencies)."""

from html import escape

# Default badge color per platform; APP_COLOR overrides it.
PLATFORM_COLORS = {
    "docker": "#2496ed",
    "kubernetes": "#326ce5",
    "nomad": "#00ca8e",
}
FALLBACK_COLOR = "#8b5cf6"


def _format_uptime(seconds: float) -> str:
    seconds = int(seconds)
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours}h {minutes}m {secs}s"
    if minutes:
        return f"{minutes}m {secs}s"
    return f"{secs}s"


def render(info: dict, color: str | None = None) -> str:
    platform = str(info.get("platform", "Docker"))
    badge = color or PLATFORM_COLORS.get(platform.lower(), FALLBACK_COLOR)
    version = str(info.get("version", "dev"))
    short_version = version[:7] if len(version) == 40 else version  # shorten full commit SHAs

    app = escape(str(info.get("app", "devops-api")))
    rows = [
        ("Version", escape(short_version)),
        ("Hostname", escape(str(info.get("hostname", "")))),
        ("Uptime", _format_uptime(float(info.get("uptime_seconds", 0)))),
    ]
    rows_html = "".join(
        f'<div class="row"><span class="label">{k}</span><span class="value">{v}</span></div>'
        for k, v in rows
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="5">
<title>{app} · {escape(platform)}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    min-height: 100vh; display: grid; place-items: center; padding: 24px;
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    color: #e5e7eb;
    background: radial-gradient(circle at 20% 10%, #1e293b 0%, #0f172a 45%, #020617 100%);
  }}
  .card {{
    width: 100%; max-width: 440px; padding: 32px;
    background: rgba(15, 23, 42, 0.75); border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 20px; box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
  }}
  h1 {{ font-size: 1.75rem; font-weight: 700; letter-spacing: -0.02em; }}
  .subtitle {{ color: #94a3b8; font-size: 0.9rem; margin-top: 4px; }}
  .badge {{
    display: inline-flex; align-items: center; gap: 8px; margin: 20px 0 24px;
    padding: 6px 14px; border-radius: 999px; font-weight: 600; font-size: 0.95rem;
    color: #fff; background: {badge}; box-shadow: 0 0 24px {badge}66;
  }}
  .dot {{ width: 8px; height: 8px; border-radius: 50%; background: #fff;
    animation: pulse 1.6s ease-in-out infinite; }}
  @keyframes pulse {{ 50% {{ opacity: 0.3; }} }}
  .row {{ display: flex; justify-content: space-between; gap: 16px; padding: 12px 0;
    border-top: 1px solid rgba(148, 163, 184, 0.12); }}
  .label {{ color: #94a3b8; }}
  .value {{ font-family: ui-monospace, "SF Mono", Menlo, monospace; text-align: right;
    word-break: break-all; }}
  .links {{ display: flex; gap: 12px; margin-top: 24px; }}
  .links a {{
    flex: 1; text-align: center; padding: 10px; border-radius: 10px; text-decoration: none;
    color: #e5e7eb; background: rgba(148, 163, 184, 0.1);
    border: 1px solid rgba(148, 163, 184, 0.18);
  }}
  .links a:hover {{ background: rgba(148, 163, 184, 0.2); }}
  footer {{ margin-top: 18px; text-align: center; color: #64748b; font-size: 0.75rem; }}
</style>
</head>
<body>
  <main class="card">
    <h1>{app}</h1>
    <p class="subtitle">DevOps final project microservice</p>
    <span class="badge"><span class="dot"></span>Running on {escape(platform)}</span>
    {rows_html}
    <nav class="links">
      <a href="/docs">API docs</a>
      <a href="/api/info">/api/info</a>
    </nav>
    <footer>Auto-refreshes every 5 s</footer>
  </main>
</body>
</html>"""
