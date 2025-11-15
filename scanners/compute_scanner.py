# scanners/compute_scanner.py
from google.cloud import monitoring_v3
from datetime import datetime, timedelta, timezone

class ComputeScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        try:
            self.monitoring = monitoring_v3.MetricServiceClient()
            self.init_error = None
        except Exception as e:
            self.monitoring = None
            self.init_error = str(e)

    def scan(self):
        if self.monitoring is None:
            return [{
                "service": "Compute",
                "resource": "client_init",
                "issue": "client_initialization_failed",
                "details": self.init_error,
                "severity": "critical",
            }]

        results = []

        try:
            threshold = self.config["services"]["compute"]["checks"]["idle_vms"]["cpu_threshold_pct"] / 100
        except Exception:
            threshold = 0.10

        try:
            interval = monitoring_v3.TimeInterval(
                end_time=datetime.utcnow().replace(tzinfo=timezone.utc),
                start_time=(datetime.utcnow() - timedelta(days=7)).replace(tzinfo=timezone.utc),
            )

            request = monitoring_v3.ListTimeSeriesRequest(
                name=f"projects/{self.project_id}",
                filter='metric.type="compute.googleapis.com/instance/cpu/utilization"',
                interval=interval,
                view=monitoring_v3.ListTimeSeriesRequest.TimeSeriesView.FULL,
            )

            for ts in self.monitoring.list_time_series(request=request):
                pts = [p.value.double_value for p in ts.points]
                avg = (sum(pts) / len(pts)) if pts else 0

                if avg < threshold:
                    results.append({
                        "service": "Compute",
                        "resource": ts.resource.labels.get("instance_id"),
                        "issue": "idle_vm",
                        "details": f"Average CPU: {avg:.2%}",
                        "severity": "warning"
                    })

        except Exception as e:
            results.append({
                "service": "Compute",
                "resource": "metrics_api",
                "issue": "api_error",
                "details": str(e),
                "severity": "critical",
            })

        return results
