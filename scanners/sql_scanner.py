# scanners/sql_scanner.py
from googleapiclient.discovery import build
from google.oauth2 import service_account

class SqlScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        self.client = build("sqladmin", "v1", cache_discovery=False)

    def scan(self):
        results = []

        request = self.client.instances().list(project=self.project_id)
        response = request.execute()

        for instance in response.get("items", []):
            results.append({
                "name": instance.get("name"),
                "databaseVersion": instance.get("databaseVersion"),
                "region": instance.get("region"),
                "state": instance.get("state"),
                "cpu": instance.get("settings", {}).get("tier"),
                "storageSizeGb": instance.get("settings", {}).get("dataDiskSizeGb"),
                "backupEnabled": instance.get("settings", {}).get("backupConfiguration", {}).get("enabled"),
            })

        return results
