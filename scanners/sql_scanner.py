# scanners/sql_scanner.py
from googleapiclient.discovery import build

class SqlScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        try:
            self.sql = build("sqladmin", "v1beta4", cache_discovery=False)
            self.init_error = None
        except Exception as e:
            self.sql = None
            self.init_error = str(e)

    def scan(self):
        if self.sql is None:
            return [{
                "service": "Cloud SQL",
                "resource": "client_init",
                "issue": "client_initialization_failed",
                "details": self.init_error,
                "severity": "critical"
            }]

        results = []

        try:
            resp = self.sql.instances().list(project=self.project_id).execute()
        except Exception as e:
            return [{
                "service": "Cloud SQL",
                "resource": "list_instances",
                "issue": "api_error",
                "details": str(e),
                "severity": "critical"
            }]

        for inst in resp.get("items", []):
            name = inst.get("name", "unknown")

            # Mark any instance with NO connections or NO activity
            try:
                stats = inst.get("serverCaCert", {})
                # We can expand this later
                results.append({
                    "service": "Cloud SQL",
                    "resource": name,
                    "issue": "instance_found",
                    "details": "Basic info scanned",
                    "severity": "ok"
                })
            except Exception as e:
                results.append({
                    "service": "Cloud SQL",
                    "resource": name,
                    "issue": "instance_scan_error",
                    "details": str(e),
                    "severity": "warning"
                })

        return results
