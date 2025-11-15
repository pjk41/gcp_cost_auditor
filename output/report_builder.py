# output/report_builder.py

import json

HTML_TEMPLATE = """
<html>
<head>
<title>GCP Audit Report</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f6fa; }}
h1 {{ color: #1a73e8; text-align: center; margin-bottom: 30px; }}

.card {{
    background: white;
    border-radius: 10px;
    box-shadow: 0 3px 10px rgba(0,0,0,0.1);
    padding: 20px;
    margin-bottom: 20px;
}}

.section-header {{
    cursor: pointer;
    padding: 10px 0;
    display: flex;
    justify-content: space-between;
    font-size: 20px;
}}

.badge {{
    padding: 4px 10px;
    border-radius: 5px;
    font-size: 12px;
    color: white;
}}

.badge-ok {{ background: #2ecc71; }}
.badge-warning {{ background: #f1c40f; }}
.badge-critical {{ background: #e74c3c; }}

table {{
    width: 100%;
    border-collapse: collapse;
    margin-top: 10px;
}}

th, td {{
    padding: 10px;
    border-bottom: 1px solid #ddd;
}}

th {{
    background: #f1f3f4;
    text-align: left;
}}

.hidden {{ display: none; }}

.summary-box {{
    display: flex;
    gap: 20px;
    margin-bottom: 30px;
}}

.summary-card {{
    flex: 1;
    background: white;
    padding: 20px;
    border-radius: 10px;
    text-align: center;
    box-shadow: 0 3px 10px rgba(0,0,0,0.1);
    font-size: 18px;
}}
</style>

<script>
function toggleSection(id) {{
    let el = document.getElementById(id);
    el.classList.toggle("hidden");
}}
</script>

</head>
<body>

<h1>🚀 GCP Audit Report</h1>

<div class="summary-box">
  <div class="summary-card">🔴 Critical: <b>{critical}</b></div>
  <div class="summary-card">🟠 Warning: <b>{warning}</b></div>
  <div class="summary-card">🟢 OK: <b>{ok}</b></div>
</div>

{sections}

</body>
</html>
"""


def build_report(results):
    # Aggregate severity counts
    critical = sum(1 for r in results if "critical" in r.get("severity", ""))
    warning = sum(1 for r in results if "warning" in r.get("severity", ""))
    ok = sum(1 for r in results if "ok" in r.get("severity", ""))

    # Group by service
    grouped = {}
    for r in results:
        svc = r.get("service", "unknown")
        grouped.setdefault(svc, []).append(r)

    # Build section HTML
    html_sections = ""

    for service, items in grouped.items():
        section_id = f"section_{service.replace(' ', '_')}"
        html_sections += f"""
        <div class="card">
            <div class="section-header" onclick="toggleSection('{section_id}')">
                <b>{service}</b>
                <span>▼</span>
            </div>

            <div id="{section_id}">
                <table>
                    <tr>
                        <th>Resource</th>
                        <th>Issue</th>
                        <th>Details</th>
                        <th>Severity</th>
                    </tr>
        """

        for item in items:
            sev = item.get("severity", "ok")
            badge_class = {
                "critical": "badge-critical",
                "warning": "badge-warning",
                "ok": "badge-ok",
            }.get(sev, "badge-ok")

            html_sections += f"""
            <tr>
                <td>{item.get('resource', '-')}</td>
                <td>{item.get('issue', '-')}</td>
                <td>{item.get('details', '-')}</td>
                <td><span class="badge {badge_class}">{sev.upper()}</span></td>
            </tr>
            """

        html_sections += """
                </table>
            </div>
        </div>
        """

    return HTML_TEMPLATE.format(
        critical=critical,
        warning=warning,
        ok=ok,
        sections=html_sections
    )
