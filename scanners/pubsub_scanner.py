# scanners/pubsub_scanner.py

from google.cloud import pubsub_v1

class PubSubScanner:
    def __init__(self, project_id, config):
        self.project_id = project_id
        self.config = config
        self.publisher = pubsub_v1.PublisherClient()
        self.subscriber = pubsub_v1.SubscriberClient()

    def scan(self):
        results = []

        # 1. Topics
        proj_path = f"projects/{self.project_id}"
        for topic in self.publisher.list_topics(request={"project": proj_path}):
            results.append({
                "resource": topic.name,
                "type": "pubsub_topic",
                "kms_key": topic.kms_key_name if hasattr(topic, "kms_key_name") else None
            })

        # 2. Subscriptions
        for sub in self.subscriber.list_subscriptions(
            request={"project": proj_path}
        ):
            config = {
                "resource": sub.name,
                "type": "pubsub_subscription",
                "topic": sub.topic,
                "ack_deadline": sub.ack_deadline_seconds,
                "retain_acked": sub.retain_acked_messages,
                "message_retention": str(sub.message_retention_duration),
                "expiration": str(sub.expiration_policy.ttl) if sub.expiration_policy else None,
            }

            # DLQ
            if sub.dead_letter_policy:
                config["dead_letter_topic"] = sub.dead_letter_policy.dead_letter_topic
                config["max_delivery_attempts"] = sub.dead_letter_policy.max_delivery_attempts

            # Push endpoint
            if sub.push_config and sub.push_config.push_endpoint:
                config["push_endpoint"] = sub.push_config.push_endpoint

            results.append(config)

        return results
