# scanners/gke_scanner.py
from google.cloud import container_v1

class GkeScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        try:
            self.client = container_v1.ClusterManagerClient()
            self.init_error = None
        except Exception as e:
            self.client = None
            self.init_error = str(e)

    def scan(self):
        if self.client is None:
            return [{
                "service": "GKE",
                "resource": "client_init",
                "issue": "client_initialization_failed",
                "details": self.init_error,
                "severity": "critical"
            }]

        results = []

        locations = self.config["services"]["gke"].get("locations", ["us-central1", "asia-south1"])

        for loc in locations:
            parent = f"projects/{self.project_id}/locations/{loc}"

            try:
                resp = self.client.list_clusters(parent=parent)
                clusters = resp.clusters or []
            except Exception as e:
                results.append({
                    "service": "GKE",
                    "resource": loc,
                    "issue": "cluster_list_failed",
                    "details": str(e),
                    "severity": "critical"
                })
                continue

            for c in clusters:
                try:
                    enabled = getattr(c.autoscaling, "enable_node_autoprovisioning", False)
                    if not enabled:
                        results.append({
                            "service": "GKE",
                            "resource": c.name,
                            "issue": "autoscaling_disabled",
                            "details": f"location: {loc}",
                            "severity": "warning",
                        })
                except Exception as e:
                    results.append({
                        "service": "GKE",
                        "resource": c.name,
                        "issue": "cluster_scan_error",
                        "details": str(e),
                        "severity": "warning"
                    })

        return results
