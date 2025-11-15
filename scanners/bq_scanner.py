# scanners/bq_scanner.py
from google.cloud import bigquery
from datetime import datetime, timezone

class BigQueryScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        try:
            self.client = bigquery.Client(project=project_id)
            self.init_error = None
        except Exception as e:
            self.client = None
            self.init_error = str(e)

    def scan(self):
        if self.client is None:
            return [{
                "service": "BigQuery",
                "resource": "client_init",
                "issue": "client_initialization_failed",
                "details": self.init_error,
                "severity": "critical"
            }]

        results = []

        try:
            for dataset in self.client.list_datasets():
                ds_id = dataset.dataset_id

                try:
                    tables = self.client.list_tables(dataset.reference)
                except Exception as e:
                    results.append({
                        "service": "BigQuery",
                        "resource": ds_id,
                        "issue": "dataset_access_denied",
                        "details": str(e),
                        "severity": "warning"
                    })
                    continue

                for table in tables:
                    try:
                        table_obj = self.client.get_table(table.reference)
                        last_modified = datetime.fromtimestamp(table_obj.modified.timestamp(), tz=timezone.utc)
                        age_days = (datetime.now(timezone.utc) - last_modified).days

                        if age_days > 90:
                            results.append({
                                "service": "BigQuery",
                                "resource": f"{ds_id}.{table.table_id}",
                                "issue": "stale_table",
                                "details": f"Last modified {age_days} days ago",
                                "severity": "warning"
                            })
                    except Exception as e:
                        results.append({
                            "service": "BigQuery",
                            "resource": f"{ds_id}.{table.table_id}",
                            "issue": "table_scan_error",
                            "details": str(e),
                            "severity": "warning",
                        })

        except Exception as e:
            results.append({
                "service": "BigQuery",
                "resource": "list_datasets",
                "issue": "api_error",
                "details": str(e),
                "severity": "critical"
            })

        return results
