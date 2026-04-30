from google.cloud import pubsub_v1
import time
import random
import json
from datetime import datetime

# 🔹 GCP details
project_id = "planar-pagoda-493416-n2"
topic_id = "ecommerce-events"

publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(project_id, topic_id)

users = [f"U{100+i}" for i in range(50)]

products = [
    {"name": "laptop", "category": "electronics", "price": 70000},
    {"name": "phone", "category": "electronics", "price": 30000},
    {"name": "shoes", "category": "fashion", "price": 2000},
    {"name": "watch", "category": "fashion", "price": 5000},
    {"name": "headphones", "category": "electronics", "price": 2500}
]

event_types = ["view_product"] * 5 + ["add_to_cart"] * 3 + ["purchase"] * 2

def generate_event():
    user = random.choice(users)
    product = random.choice(products)
    event = random.choice(event_types)

    return {
        "user_id": user,
        "event_type": event,
        "product": product["name"],
        "category": product["category"],
        "price": product["price"],
        "timestamp": datetime.utcnow().isoformat()
    }

count = 0

while True:
    count += 1
    event = generate_event()

    data = json.dumps(event).encode("utf-8")

    # 🔥 Send to Pub/Sub
    future = publisher.publish(topic_path, data)
    future.result()

    print(f"Sent Event #{count}: {event}")

    time.sleep(1)