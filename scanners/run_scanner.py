from googleapiclient.discovery import build


class RunServicesScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        self.run = build("run", "v1", cache_discovery=False)

    def scan(self):
        results = []

        # "-" lists all regions
        parent = f"projects/{self.project_id}/locations/-"

        request = self.run.projects().locations().services().list(parent=parent)

        while request is not None:
            response = request.execute()

            for svc in response.get("items", []):
                metadata = svc.get("metadata", {})
                spec = svc.get("spec", {})
                status = svc.get("status", {})

                results.append({
                    "name": metadata.get("name"),
                    "region": metadata.get("namespace", "unknown"),
                    "ingress": spec.get("ingress"),
                    "latestReadyRevision": status.get("latestReadyRevisionName"),
                    "traffic": spec.get("traffic", []),
                })

            request = self.run.projects().locations().services().list_next(
                previous_request=request,
                previous_response=response
            )

        return results
