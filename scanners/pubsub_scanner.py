# scanners/pubsub_scanner.py
import google.cloud.pubsub_v1 as pubsub_v1

class PubSubScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        try:
            self.publisher = pubsub_v1.PublisherClient()
            self.subscriber = pubsub_v1.SubscriberClient()
            self.init_error = None
        except Exception as e:
            self.publisher = None
            self.subscriber = None
            self.init_error = str(e)

    def scan(self):
        if self.publisher is None:
            return [{
                "service": "Pub/Sub",
                "resource": "client_init",
                "issue": "client_initialization_failed",
                "details": self.init_error,
                "severity": "critical"
            }]

        results = []
        proj = f"projects/{self.project_id}"

        # Topics
        try:
            for topic in self.publisher.list_topics(request={"project": proj}):
                results.append({
                    "service": "Pub/Sub",
                    "resource": topic.name,
                    "issue": "topic_found",
                    "details": "",
                    "severity": "ok"
                })
        except Exception as e:
            results.append({
                "service": "Pub/Sub",
                "resource": "topics",
                "issue": "topics_list_failed",
                "details": str(e),
                "severity": "critical"
            })

        # Subscriptions
        try:
            for sub in self.subscriber.list_subscriptions(request={"project": proj}):
                results.append({
                    "service": "Pub/Sub",
                    "resource": sub.name,
                    "issue": "subscription_found",
                    "details": "",
                    "severity": "ok"
                })
        except Exception as e:
            results.append({
                "service": "Pub/Sub",
                "resource": "subscriptions",
                "issue": "subscriptions_list_failed",
                "details": str(e),
                "severity": "critical"
            })

        return results
