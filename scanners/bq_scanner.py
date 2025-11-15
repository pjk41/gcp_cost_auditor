# scanners/bq_scanner.py
from google.cloud import bigquery

class BigQueryScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        self.client = bigquery.Client(project=project_id)

    def run(self):
        """Legacy method — keeps compatibility with older dispatcher versions."""
        results = []

        # Example check: list datasets
        try:
            for dataset in self.client.list_datasets():
                results.append({
                    "service": "bigquery",
                    "dataset": dataset.dataset_id,
                    "issue": "dataset_found"
                })
        except Exception as e:
            results.append({
                "service": "bigquery",
                "error": str(e),
                "issue": "bq_scan_failed"
            })

        return results

    def scan(self):
        """New dispatcher-facing method"""
        if hasattr(self, "run"):
            return self.run()

        return []
