import time
import os

class Monitor:
    def __init__(self, queue_manager, account_manager, logger=None):
        self.queue_manager = queue_manager
        self.account_manager = account_manager
        self.logger = logger

    def run(self):
        while True:
            time.sleep(15)  # Every 15 seconds
            
            total_rush = len(self.queue_manager.rush_q)
            total_normal = len(self.queue_manager.normal_q)
            
            # Print exactly every 5 payments OR queue busy
            should_print = False
            if self.logger:
                stats = self.logger.get_stats()
                if (total_rush + total_normal > 0 or  # Queue activity
                    stats['total_consumed'] % 5 == 0 and stats['total_consumed'] > 0):
                    should_print = True
            
            if should_print:
                stats = self.logger.get_stats()
                print("\n" + "="*60)
                print("AUTO UPDATE")
                print(f"Queue: Rush={total_rush} | Normal={total_normal} | Pending={total_rush+total_normal}")
                print(f"Processed: {stats['total_consumed']} | Success={stats['successful']} | Failed={stats['failed']}")
                print(f"Total Produced: {stats['total_produced']}")
                print("="*60 + "\n")
