# scanners/gke_scanner.py
from google.cloud import container_v1


class GkeScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        self.client = container_v1.ClusterManagerClient()

        # Allow user to specify regions in config. If not present, fallback.
        try:
            self.locations = self.config["services"]["gke"]["locations"]
        except Exception:
            self.locations = ["us-central1", "us-east1", "asia-south1"]

    def scan(self):
        results = []

        for loc in self.locations:
            parent = f"projects/{self.project_id}/locations/{loc}"

            try:
                response = self.client.list_clusters(parent=parent)
                clusters = response.clusters or []
            except Exception:
                # If region doesn't exist in project skip silently
                continue

            for c in clusters:
                cluster_name = c.name

                # Check autoscaling safely
                autoscaling_disabled = False
                try:
                    # Some clusters may not have autoscaling block at all
                    if not (c.autoscaling and c.autoscaling.enable_node_autoprovisioning):
                        autoscaling_disabled = True
                except Exception:
                    autoscaling_disabled = True

                if autoscaling_disabled:
                    results.append({
                        "service": "gke",
                        "cluster_name": cluster_name,
                        "location": loc,
                        "issue": "autoscaling_disabled",
                    })

        return results
