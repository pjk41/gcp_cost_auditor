from scanners.gcs_scanner import StorageScanner
from scanners.bq_scanner import BigQueryScanner
from scanners.compute_scanner import ComputeScanner
from scanners.gke_scanner import GkeScanner
from scanners.sql_scanner import SqlScanner
from scanners.iam_scanner import IamScanner
from scanners.network_scanner import NetworkScanner
from scanners.pubsub_scanner import PubSubScanner
from scanners.run_scanner import RunServicesScanner


class Dispatcher:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config

    def run(self):
        results = []
        services = self.config.get("services", {})

        if services.get("storage", {}).get("enabled", False):
            results += StorageScanner(self.project_id, self.config).scan()

        if services.get("bigquery", {}).get("enabled", False):
            results += BigQueryScanner(self.project_id, self.config).scan()

        if services.get("compute", {}).get("enabled", False):
            results += ComputeScanner(self.project_id, self.config).scan()

        if services.get("gke", {}).get("enabled", False):
            results += GkeScanner(self.project_id, self.config).scan()

        if services.get("cloud_sql", {}).get("enabled", False):
            results += SqlScanner(self.project_id, self.config).scan()

        if services.get("iam", {}).get("enabled", False):
            results += IamScanner(self.project_id, self.config).scan()

        if services.get("networking", {}).get("enabled", False):
            results += NetworkScanner(self.project_id, self.config).scan()

        if services.get("pubsub", {}).get("enabled", False):
            results += PubSubScanner(self.project_id, self.config).scan()

        if services.get("serverless", {}).get("enabled", False):
            results += RunServicesScanner(self.project_id, self.config).scan()

        return results
