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
    def __init__(self, config):
        self.config = config
        self.projects = config.get("projects", [])

    def run(self):
        """Run scan for ALL projects and merge results."""
        all_results = []

        for project_id in self.projects:
            print(f"\n🔍 Scanning Project: {project_id}")
            project_results = self.run_for_project(project_id)

            # Add project_id into every record
            for r in project_results:
                r["project_id"] = project_id

            all_results.extend(project_results)

        return all_results

    def run_for_project(self, project_id):
        """Run scanners for a single project."""
        results = []

        services = self.config.get("services", {})

        def safe_run(scanner_class, service_name):
            try:
                scanner = scanner_class(project_id, self.config)
                return scanner.scan()
            except Exception as e:
                return [{
                    "service": service_name,
                    "resource": "scanner_init",
                    "issue": "scanner_crashed",
                    "details": str(e),
                    "severity": "critical"
                }]

        if services.get("storage", {}).get("enabled", False):
            results += safe_run(StorageScanner, "Storage")

        if services.get("bigquery", {}).get("enabled", False):
            results += safe_run(BigQueryScanner, "BigQuery")

        if services.get("compute", {}).get("enabled", False):
            results += safe_run(ComputeScanner, "Compute")

        if services.get("gke", {}).get("enabled", False):
            results += safe_run(GkeScanner, "GKE")

        if services.get("cloud_sql", {}).get("enabled", False):
            results += safe_run(SqlScanner, "Cloud SQL")

        if services.get("iam", {}).get("enabled", False):
            results += safe_run(IamScanner, "IAM")

        if services.get("networking", {}).get("enabled", False):
            results += safe_run(NetworkScanner, "Networking")

        if services.get("pubsub", {}).get("enabled", False):
            results += safe_run(PubSubScanner, "Pub/Sub")

        if services.get("serverless", {}).get("enabled", False):
            results += safe_run(RunServicesScanner, "Cloud Run")

        return results
