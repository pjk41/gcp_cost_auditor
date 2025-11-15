# scanners/network_scanner.py
from googleapiclient.discovery import build

class NetworkScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        try:
            self.compute = build("compute", "v1", cache_discovery=False)
            self.init_error = None
        except Exception as e:
            self.compute = None
            self.init_error = str(e)

    def scan(self):
        if self.compute is None:
            return [{
                "service": "Networking",
                "resource": "client_init",
                "issue": "client_initialization_failed",
                "details": self.init_error,
                "severity": "critical"
            }]

        results = []

        # Networks
        try:
            nets = self.compute.networks().list(project=self.project_id).execute()
        except Exception as e:
            return [{
                "service": "Networking",
                "resource": "networks",
                "issue": "api_error",
                "details": str(e),
                "severity": "critical"
            }]

        for net in nets.get("items", []):
            name = net.get("name")
            results.append({
                "service": "Networking",
                "resource": name,
                "issue": "vpc_found",
                "details": "",
                "severity": "ok"
            })

            # Firewall
            try:
                fw = self.compute.firewalls().list(
                    project=self.project_id,
                    filter=f'network="{net["selfLink"]}"'
                ).execute()

                for rule in fw.get("items", []):
                    if "0.0.0.0/0" in rule.get("sourceRanges", []):
                        results.append({
                            "service": "Networking",
                            "resource": rule.get("name"),
                            "issue": "open_firewall",
                            "details": "0.0.0.0/0 open",
                            "severity": "critical"
                        })

            except Exception as e:
                results.append({
                    "service": "Networking",
                    "resource": name,
                    "issue": "firewall_scan_failed",
                    "details": str(e),
                    "severity": "warning"
                })

        return results
