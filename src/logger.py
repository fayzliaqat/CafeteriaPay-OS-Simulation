import threading

class Logger:
    def __init__(self):
        self.log_file = "../logs/execution_log.txt"
        self.lock = threading.Lock() # Ensure log writes don't overlap
        
        # Stats counters for FR6 monitoring
        self.stats = {
            'total_produced': 0,
            'total_consumed': 0,
            'successful': 0,
            'failed': 0
        }
        self.stats_lock = threading.Lock()

    def log_produce(self, request):
        """Track produced requests"""
        with self.stats_lock:
            self.stats['total_produced'] += 1

    def get_stats(self):
        """Return current stats for GUI/monitor display"""
        with self.stats_lock:
            return self.stats.copy()

    def log_action(self, worker_id, request, status):
        log_entry = (f"[{request['timestamp']}] {worker_id} processed {request['request_id']} | "
                     f"Student: {request['student_id']} | Amount: ${request['payment_amount']} | "
                     f"Priority: {request['priority']} | Status: {status}")
        
        with self.lock:
            # Print to console for real-time viewing
            print(log_entry)
            
            # Update stats
            with self.stats_lock:
                self.stats['total_consumed'] += 1
                if status == "SUCCESS":
                    self.stats['successful'] += 1
                else:
                    self.stats['failed'] += 1
            
            # Write to file for Deliverable 2 [cite: 22]
            with open(self.log_file, "a") as f:
                f.write(log_entry + "\n")
