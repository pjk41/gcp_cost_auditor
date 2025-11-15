# scanners/gcs_scanner.py
from google.cloud import storage
from datetime import datetime, timezone


class StorageScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config

        # Try client init
        try:
            self.client = storage.Client(project=project_id)
            self.init_error = None
        except Exception as e:
            # Mark client as unusable
            self.client = None
            self.init_error = str(e)

    def scan(self):
        results = []

        # If initialization failed → return as critical scanner error
        if self.client is None:
            return [{
                "service": "Storage",
                "resource": "client_init",
                "issue": "client_initialization_failed",
                "details": self.init_error,
                "severity": "critical"
            }]

        # Safe config fetch
        try:
            stale_days = self.config["services"]["storage"]["checks"]["stale_objects"]["stale_days"]
        except Exception:
            stale_days = 90

        # Try listing buckets
        try:
            buckets = self.client.list_buckets(project=self.project_id)
        except Exception as e:
            return [{
                "service": "Storage",
                "resource": "list_buckets",
                "issue": "api_error",
                "details": str(e),
                "severity": "critical"
            }]

        # Loop through buckets
        for bucket in buckets:
            bucket_name = bucket.name

            # Try listing blobs inside bucket
            try:
                blobs = self.client.list_blobs(bucket_name)
            except Exception as e:
                # Log bucket-level access issue
                results.append({
                    "service": "Storage",
                    "resource": bucket_name,
                    "issue": "bucket_access_denied",
                    "details": str(e),
                    "severity": "warning"
                })
                continue

            # Loop through blobs
            for blob in blobs:
                try:
                    age_days = (datetime.now(timezone.utc) - blob.updated).days
                    if age_days > stale_days:
                        results.append({
                            "service": "Storage",
                            "resource": f"gs://{bucket_name}/{blob.name}",
                            "issue": "stale_object",
                            "details": f"{age_days} days old",
                            "severity": "warning"
                        })
                except Exception as e:
                    results.append({
                        "service": "Storage",
                        "resource": f"gs://{bucket_name}/{blob.name}",
                        "issue": "object_scan_error",
                        "details": str(e),
                        "severity": "warning"
                    })

        return results
