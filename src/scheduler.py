import threading

class Scheduler:
    def __init__(self):
        self.rush_processed = 0
        self.lock = threading.Lock()  # Thread safe

    def pick_next(self, rush_q, normal_q):
        with self.lock:
            # FR5: STRICT 2 Rush → 1 Normal rule
            if rush_q and self.rush_processed < 2:
                # Take Rush if less than 2 Rush processed in cycle
                self.rush_processed += 1
                return rush_q.pop(0)
            elif normal_q:
                # Take Normal, reset Rush counter
                self.rush_processed = 0
                return normal_q.pop(0)
            elif rush_q:
                # Fallback: Take remaining Rush
                self.rush_processed += 1
                return rush_q.pop(0)
            return None
