import time

class Consumer:
    def __init__(self, worker_id, queue_manager, account_manager, scheduler, logger):
        self.id = f"Worker-{worker_id}" # FR4: Create worker threads [cite: 15]
        self.queue_manager = queue_manager
        self.account_manager = account_manager
        self.scheduler = scheduler
        self.logger = logger

    def run(self):
        while True:
            # C5: Consumer blocks if queue is empty [cite: 17]
            request = self.queue_manager.get_from_queue(self.scheduler)
            
            # SLOW PROCESSING + PRIORITY VISIBLE
            print(f"🔄 {self.id} → {request['priority']} REQ | SID{request['student_id']}")
            time.sleep(2)  # (Rush first!)
            
            # FR4: Process the request [cite: 15]
            # Check balance and deduct safely [cite: 15]
            success = self.account_manager.withdraw(
                request['student_id'], 
                request['payment_amount']
            )
            
            # FR4: Log the success or failure [cite: 15]
            status = "SUCCESS" if success else "FAILED (Low Balance)"
            self.logger.log_action(self.id, request, status)
