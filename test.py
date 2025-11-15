from output.report_builder import build_report

def main():
    dummy_results = [
        {
            "service": "Storage",
            "resource": "bucket-1",
            "issue": "stale_bucket",
            "details": "No writes for 200 days",
            "severity": "warning"
        },
        {
            "service": "BigQuery",
            "resource": "dataset.table",
            "issue": "large_table",
            "details": "300 GB size",
            "severity": "critical"
        },
        {
            "service": "IAM",
            "resource": "service-account@appspot.gserviceaccount.com",
            "issue": "broad_permissions",
            "details": "roles/editor",
            "severity": "critical"
        },
        {
            "service": "Networking",
            "resource": "firewall-rule",
            "issue": "open_to_world",
            "details": "0.0.0.0/0",
            "severity": "warning"
        },
        {
            "service": "Storage",
            "resource": "logs-bucket",
            "issue": "ok",
            "details": "Healthy",
            "severity": "ok"
        }
    ]

    report = build_report(dummy_results)
    with open("report.html", "w") as f:
        f.write(report)

    print("Dummy report created: report.html")

if __name__ == "__main__":
    main()
