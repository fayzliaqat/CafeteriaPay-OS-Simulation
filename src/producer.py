import time
import random
import uuid

class Producer:
    def __init__(self, producer_id, queue_manager, logger=None):  # Accept logger for stats
        self.id = f"POS-{producer_id}" # FR3: Create POS counter threads
        self.queue_manager = queue_manager
        self.logger = logger  # Optional for stats tracking

    def run(self):
        while True:
            # FR2: Create a payment request with required fields
            request = {
                "request_id": str(uuid.uuid4())[:8],
                "student_id": random.randint(1, 20), # 20 student accounts
                "payment_amount": round(random.uniform(5.0, 50.0), 2),
                "priority": random.choice(["Rush", "Normal"]), # Rush/Normal priority
                "timestamp": time.ctime()
            }
            
            # Log production for stats (if logger provided)
            if self.logger:
                self.logger.log_produce(request)
            
            # C4: Producer blocks if queue is full
            self.queue_manager.add_to_queue(request)
            
            # FR3: Generate requests at random intervals
            time.sleep(random.uniform(1, 3))
