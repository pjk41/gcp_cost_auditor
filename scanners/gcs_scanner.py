# scanners/gcs_scanner.py
# Minimal, compatible StorageScanner that exposes `scan()` for Dispatcher
from google.cloud import storage
from datetime import datetime, timezone

class StorageScanner:
    def __init__(self, project_id, config):
        """
        project_id: string, e.g. "gcp-auditor-test"
        config: full config dict
        """
        self.project_id = project_id
        self.config = config
        # explicitly pass project to avoid OSError about missing project
        self.client = storage.Client(project=project_id)

    def run(self):
        """Legacy method — keeps previous behavior if other code calls .run()"""
        results = []
        # safe navigation for config keys
        stale_days = None
        try:
            stale_days = self.config["services"]["storage"]["checks"]["stale_objects"]["stale_days"]
        except Exception:
            stale_days = 90  # default fallback

        # list_buckets does not require existing objects; it will list zero if empty
        for bucket in self.client.list_buckets(project=self.project_id):
            # bucket-level checks (example: public access)
            try:
                # You can check IAM or other properties here. Keep simple for now.
                if getattr(bucket, "iam_configuration", None):
                    pass
            except Exception:
                pass

            # object-level check
            try:
                for blob in self.client.list_blobs(bucket.name):
                    # blob.updated is a datetime in UTC
                    age_days = (datetime.now(timezone.utc) - blob.updated).days
                    if age_days > stale_days:
                        results.append({
                            "service": "storage",
                            "resource": f"gs://{bucket.name}/{blob.name}",
                            "issue": "stale_object",
                            "age_days": age_days
                        })
            except Exception:
                # ignore buckets we can't list or access
                continue

        return results

    def scan(self):
        """Primary Dispatcher-facing method. Point to whichever method does the work."""
        # if older code calls run(), keep compatibility:
        if hasattr(self, "run"):
            return self.run()
        # otherwise, implement scanning logic here (not expected)
        return []
