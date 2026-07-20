import threading
import time
from monitor_gui import CafeteriaGUI

# Importing classes from src folder
from account_manager import AccountManager
from queue_manager import QueueManager
from scheduler import Scheduler
from producer import Producer
from consumer import Consumer
from logger import Logger
from monitor import Monitor

def main():
    print("----------------------------------------")
    print("--- Starting CafeteriaPay Simulation ---")
    print("----------------------------------------")

    # Initialize Shared Resources + Auto creating 3 demo wallets
    account_mgr = AccountManager()
    sid1 = account_mgr.create_student(100.0)
    sid2 = account_mgr.create_student(150.0)
    sid3 = account_mgr.create_student(200.0)
    print(f"AUTO CREATED: SID-{sid1:03d}($100) | SID-{sid2:03d}($150) | SID-{sid3:03d}($200)")
    
    queue_mgr = QueueManager() # C3: Bounded queue 
    sched = Scheduler() # FR5: Priority scheduling 
    log_mgr = Logger() # Deliverable 2: Execution logs

    # Starting the Monitor Thread (Smart printing)
    system_monitor = Monitor(queue_mgr, account_mgr, log_mgr)
    monitor_thread = threading.Thread(target=system_monitor.run, daemon=True)
    monitor_thread.start()

    # Create Worker Threads BUT DON'T START YET
    consumers = []
    for i in range(2):
        c = Consumer(i, queue_mgr, account_mgr, sched, log_mgr)
        t = threading.Thread(target=c.run, name=f"Worker-{i}", daemon=True)
        consumers.append(t)
        # DON'T START YET - wait for demo queue

    # Fill ALL then Process
    def demo_fill():
        # TEST ORDER: 2 Normal FIRST → 2 Rush (Rush must JUMP!)
        demo_requests = [
            {"request_id": "norm1", "student_id": 2, "payment_amount": 15, "priority": "Normal", "timestamp": time.ctime()},
            {"request_id": "norm2", "student_id": 1, "payment_amount": 20, "priority": "Normal", "timestamp": time.ctime()},
            {"request_id": "rush1", "student_id": 3, "payment_amount": 25, "priority": "Rush", "timestamp": time.ctime()},
            {"request_id": "rush2", "student_id": 1, "payment_amount": 10, "priority": "Rush", "timestamp": time.ctime()}
        ]
        
        # Fill ALL requests FIRST (no race condition)
        for i, req in enumerate(demo_requests, 1):
            queue_mgr.add_to_queue(req)
            log_mgr.log_produce(req)
        
        print("Priority test queue ready")

    # EXECUTE: Fill queue → THEN start workers
    demo_thread = threading.Thread(target=demo_fill)
    demo_thread.start()
    demo_thread.join()  # CRITICAL: Wait for FULL queue

    for t in consumers:
        t.start()

    gui = CafeteriaGUI(queue_mgr, account_mgr, log_mgr)
    gui.start()

if __name__ == "__main__":
    main()
