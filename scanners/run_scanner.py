# scanners/run_scanner.py
from googleapiclient.discovery import build

class RunServicesScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        try:
            self.run = build("run", "v1", cache_discovery=False)
            self.init_error = None
        except Exception as e:
            self.run = None
            self.init_error = str(e)

    def scan(self):
        if self.run is None:
            return [{
                "service": "Cloud Run",
                "resource": "client_init",
                "issue": "client_initialization_failed",
                "details": self.init_error,
                "severity": "critical"
            }]

        results = []
        parent = f"projects/{self.project_id}/locations/-"

        try:
            req = self.run.projects().locations().services().list(parent=parent)
            resp = req.execute()
        except Exception as e:
            return [{
                "service": "Cloud Run",
                "resource": "services",
                "issue": "list_failed",
                "details": str(e),
                "severity": "critical"
            }]

        for svc in resp.get("items", []):
            try:
                results.append({
                    "service": "Cloud Run",
                    "resource": svc["metadata"].get("name"),
                    "issue": "service_found",
                    "details": svc["metadata"].get("namespace"),
                    "severity": "ok"
                })
            except Exception as e:
                results.append({
                    "service": "Cloud Run",
                    "resource": "unknown",
                    "issue": "service_scan_error",
                    "details": str(e),
                    "severity": "warning"
                })

        return results
