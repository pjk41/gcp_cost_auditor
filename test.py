from output.report_builder import build_report

def main():
    dummy_results = [

        # ---------------- STORAGE ----------------
        {
            "service": "Storage",
            "resource": "bucket-logs",
            "issue": "stale_object",
            "details": "15 objects older than 180 days",
            "severity": "warning"
        },
        {
            "service": "Storage",
            "resource": "audit-bucket",
            "issue": "public_access",
            "details": "AllUsers → Storage Object Viewer",
            "severity": "critical"
        },
        {
            "service": "Storage",
            "resource": "daily-backups",
            "issue": "ok",
            "details": "All objects recent",
            "severity": "ok"
        },

        # ---------------- BIGQUERY ----------------
        {
            "service": "BigQuery",
            "resource": "analytics.events",
            "issue": "large_table",
            "details": "Table size: 420 GB",
            "severity": "warning"
        },
        {
            "service": "BigQuery",
            "resource": "sales.transactions",
            "issue": "stale_table",
            "details": "Last modified 260 days ago",
            "severity": "critical"
        },
        {
            "service": "BigQuery",
            "resource": "prod.fact_orders",
            "issue": "ok",
            "details": "Healthy",
            "severity": "ok"
        },

        # ---------------- COMPUTE ----------------
        {
            "service": "Compute",
            "resource": "vm-web-1",
            "issue": "idle_vm",
            "details": "Avg CPU: 0.8%",
            "severity": "warning"
        },
        {
            "service": "Compute",
            "resource": "vm-analytics",
            "issue": "stopped_without_reason",
            "details": "Stopped > 90 days",
            "severity": "critical"
        },
        {
            "service": "Compute",
            "resource": "vm-prod-1",
            "issue": "ok",
            "details": "Utilization normal",
            "severity": "ok"
        },

        # ---------------- GKE ----------------
        {
            "service": "GKE",
            "resource": "cluster-staging",
            "issue": "autoscaling_disabled",
            "details": "Node auto-provisioning off",
            "severity": "critical"
        },
        {
            "service": "GKE",
            "resource": "cluster-prod",
            "issue": "ok",
            "details": "Healthy configuration",
            "severity": "ok"
        },

        # ---------------- SQL ----------------
        {
            "service": "SQL",
            "resource": "mysql-staging",
            "issue": "no_recent_connections",
            "details": "Zero connections in 45 days",
            "severity": "warning"
        },
        {
            "service": "SQL",
            "resource": "postgres-prod",
            "issue": "ok",
            "details": "Connections stable",
            "severity": "ok"
        },

        # ---------------- IAM ----------------
        {
            "service": "IAM",
            "resource": "service-account@appspot.gserviceaccount.com",
            "issue": "broad_permissions",
            "details": "roles/editor",
            "severity": "critical"
        },
        {
            "service": "IAM",
            "resource": "allUsers",
            "issue": "public_access_detected",
            "details": "Binding found in storage",
            "severity": "critical"
        },
        {
            "service": "IAM",
            "resource": "ci-cd@project.iam.gserviceaccount.com",
            "issue": "ok",
            "details": "Least privilege applied",
            "severity": "ok"
        },

        # ---------------- NETWORK ----------------
        {
            "service": "Networking",
            "resource": "default-allow-ssh",
            "issue": "open_to_world",
            "details": "0.0.0.0/0 → tcp:22",
            "severity": "critical"
        },
        {
            "service": "Networking",
            "resource": "unused-ip-34-71-XX-XX",
            "issue": "unused_static_ip",
            "details": "RESERVED but not attached",
            "severity": "warning"
        },
        {
            "service": "Networking",
            "resource": "custom-vpc",
            "issue": "ok",
            "details": "Firewall rules limited",
            "severity": "ok"
        },

        # ---------------- PUB/SUB ----------------
        {
            "service": "PubSub",
            "resource": "orders-sub",
            "issue": "high_backlog",
            "details": "18,500 messages pending",
            "severity": "warning"
        },
        {
            "service": "PubSub",
            "resource": "billing-topic",
            "issue": "no_subscribers",
            "details": "Topic has 0 subscriptions",
            "severity": "critical"
        },
        {
            "service": "PubSub",
            "resource": "events-sub",
            "issue": "ok",
            "details": "Ack times normal",
            "severity": "ok"
        },

        # ---------------- CLOUD RUN ----------------
        {
            "service": "Cloud Run",
            "resource": "service-api-v1",
            "issue": "public_ingress",
            "details": "Allowing all traffic",
            "severity": "warning"
        },
        {
            "service": "Cloud Run",
            "resource": "background-worker",
            "issue": "ok",
            "details": "Ingress private",
            "severity": "ok"
        }
    ]

    report = build_report(dummy_results)
    with open("report.html", "w") as f:
        f.write(report)

    print("Dummy report created: report.html")


if __name__ == "__main__":
    main()
