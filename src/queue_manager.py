import threading

class QueueManager:
    def __init__(self):
        self.capacity = 10 # C3: Fixed memory limit 
        self.rush_q = []
        self.normal_q = []
        
        # Synchronization Requirements 
        self.mutex = threading.Lock() # To protect the lists
        self.empty_slots = threading.Semaphore(10) # Starts at capacity 
        self.filled_slots = threading.Semaphore(0) # Starts at zero 

    def add_to_queue(self, request):
        self.empty_slots.acquire() # C4: Block if queue is full 
        with self.mutex:
            if request['priority'] == "Rush":
                self.rush_q.append(request)
            else:
                self.normal_q.append(request)
        self.filled_slots.release() # Signal that data is ready

    def get_from_queue(self, scheduler):
        self.filled_slots.acquire() # C5: Block if queue is empty [cite: 17]
        with self.mutex:
            # Scheduler handles the 2 Rush : 1 Normal rule 
            return scheduler.pick_next(self.rush_q, self.normal_q)