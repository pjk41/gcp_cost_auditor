# scanners/compute_scanner.py
from google.cloud import monitoring_v3
from datetime import datetime, timedelta, timezone


class ComputeScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        self.monitoring = monitoring_v3.MetricServiceClient()

    def scan(self):
        """Scan for idle VMs using CPU utilization time series."""
        results = []

        # Get CPU threshold safely
        try:
            threshold_pct = self.config["services"]["compute"]["checks"]["idle_vms"]["cpu_threshold_pct"]
            threshold = threshold_pct / 100
        except Exception:
            threshold = 0.10  # default = 10%

        # Time interval (last 7 days)
        interval = monitoring_v3.TimeInterval(
            end_time=datetime.utcnow().replace(tzinfo=timezone.utc),
            start_time=(datetime.utcnow() - timedelta(days=7)).replace(tzinfo=timezone.utc),
        )

        # Create request
        request = monitoring_v3.ListTimeSeriesRequest(
            name=f"projects/{self.project_id}",
            filter='metric.type="compute.googleapis.com/instance/cpu/utilization"',
            interval=interval,
            view=monitoring_v3.ListTimeSeriesRequest.TimeSeriesView.FULL,
        )

        # Collect results
        try:
            for ts in self.monitoring.list_time_series(request=request):
                pts = [p.value.double_value for p in ts.points]
                avg = sum(pts) / len(pts) if pts else 0

                if avg < threshold:
                    results.append({
                        "service": "compute",
                        "instance_id": ts.resource.labels.get("instance_id"),
                        "zone": ts.resource.labels.get("zone"),
                        "avg_cpu": avg,
                        "issue": "idle_vm",
                    })

        except Exception as e:
            results.append({
                "service": "compute",
                "error": str(e),
                "issue": "compute_scan_failed",
            })

        return results
