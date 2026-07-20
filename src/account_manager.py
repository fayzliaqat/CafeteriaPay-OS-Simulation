import threading

class AccountManager:
    def __init__(self):
        # FR1: Create 20 student wallet accounts 
        self.accounts = {}
        self.next_id = 1  # Track next available ID (max 20)
        for i in range(1, 21):
            self.accounts[i] = {
                "balance": 0.0,  # Start at 0 - user must create/fund
                "lock": threading.Lock() # Lock per wallet [cite: 15, 21]
            }

    def create_student(self, initial_balance=100.0):
        """User creates student via GUI - returns ID or None if max 20 reached"""
        if self.next_id > 20:
            return None
        student_id = self.next_id
        self.accounts[student_id]["balance"] = initial_balance
        self.next_id += 1
        return student_id

    def fund_student(self, student_id, amount):
        """User adds funds to existing student"""
        if student_id not in self.accounts or amount <= 0:
            return False
        with self.accounts[student_id]["lock"]:
            self.accounts[student_id]["balance"] += amount
        return True

    def get_student_list(self):
        """Returns active students for GUI dropdown (ID:balance)"""
        return {sid: acc["balance"] for sid, acc in self.accounts.items() if acc["balance"] > 0}

    def withdraw(self, student_id, amount):
        account = self.accounts[student_id]
        # C2: Only one worker can update a wallet at a time 
        with account["lock"]:
            if account["balance"] >= amount: # C1: Balance must not be negative 
                account["balance"] -= amount
                return True
            return False
