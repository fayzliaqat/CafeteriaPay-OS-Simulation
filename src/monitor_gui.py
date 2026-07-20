import tkinter as tk
from tkinter import ttk
import time

class CafeteriaGUI:
    def __init__(self, queue_mgr, account_mgr, logger=None):
        self.root = tk.Tk()
        self.root.title("CafeteriaPay Dashboard")
        self.queue_mgr = queue_mgr
        self.account_mgr = account_mgr
        self.logger = logger  # For stats display

        # Queue Status Section
        tk.Label(self.root, text="--- LIVE QUEUE STATUS ---", font=('bold', 12)).pack()
        self.q_label = tk.Label(self.root, text="Rush: 0 | Normal: 0", fg="blue")
        self.q_label.pack()

        # Stats Section (FR6 complete)
        tk.Label(self.root, text="--- PROCESSING STATS ---", font=('bold', 12)).pack(pady=(10,0))
        self.stats_label = tk.Label(self.root, text="Produced: 0 | Consumed: 0 | Success: 0 | Failed: 0", fg="green")
        self.stats_label.pack()

        # Wallet Status Section
        tk.Label(self.root, text="--- STUDENT WALLETS ---", font=('bold', 12)).pack(pady=(10,0))
        self.tree = ttk.Treeview(self.root, columns=("ID", "Balance"), show='headings', height=10)
        self.tree.heading("ID", text="Student ID")
        self.tree.heading("Balance", text="Balance ($)")
        self.tree.pack()

        # Student Management Section - CREATE STUDENTS
        tk.Label(self.root, text="--- CREATE STUDENTS (Max 20) ---", font=('bold', 12)).pack(pady=(20,5))
        student_frame = tk.Frame(self.root)
        student_frame.pack(pady=10)
        
        tk.Label(student_frame, text="Name:").grid(row=0, column=0, padx=5)
        self.name_entry = tk.Entry(student_frame, width=10)
        self.name_entry.grid(row=0, column=1, padx=5)
        
        tk.Label(student_frame, text="Init Bal:").grid(row=0, column=2, padx=5)
        self.init_bal_entry = tk.Entry(student_frame, width=8)
        self.init_bal_entry.insert(0, "100")
        self.init_bal_entry.grid(row=0, column=3, padx=5)
        
        def create_student():
            name = self.name_entry.get().strip()
            try:
                bal = float(self.init_bal_entry.get())
                sid = self.account_mgr.create_student(bal)
                if sid:
                    print(f"CREATED: STU-{sid:03d} '{name}' ${bal}")
                    self.name_entry.delete(0, tk.END)
                    self.update_student_dropdown()
                else:
                    print("ERROR: Max 20 students reached!")
            except ValueError:
                print("ERROR: Invalid balance")
        
        tk.Button(student_frame, text="CREATE STUDENT", command=create_student, bg="blue", fg="white").grid(row=0, column=4, padx=10)

        # Manual Payment Section - SELECT from created students
        tk.Label(self.root, text="--- MANUAL PAYMENT REQUEST ---", font=('bold', 12)).pack(pady=(20,5))
        payment_frame = tk.Frame(self.root)
        payment_frame.pack(pady=10)
        
        self.student_dropdown = ttk.Combobox(payment_frame, width=15, state="readonly")
        self.student_dropdown.grid(row=0, column=0, padx=5)
        self.update_student_dropdown()  # Populate initially
        
        tk.Label(payment_frame, text="Amount:").grid(row=0, column=1, padx=5)
        self.amount_entry = tk.Entry(payment_frame, width=8)
        self.amount_entry.insert(0, "10")
        self.amount_entry.grid(row=0, column=2, padx=5)
        
        self.prio_var = tk.StringVar(value="Normal")
        prio_menu = ttk.Combobox(payment_frame, textvariable=self.prio_var, values=["Rush", "Normal"], state="readonly", width=6)
        prio_menu.grid(row=0, column=3, padx=5)
        
        def manual_request():
            try:
                selected = self.student_dropdown.get()
                if not selected:
                    print("ERROR: Create students first!")
                    return
                sid = int(selected.split()[0].replace("STU-", ""))
                amt = float(self.amount_entry.get())
                prio = self.prio_var.get()
                
                # Create request dict matching EXACT producer/consumer format
                request = {
                    "request_id": f"manual_{int(time.time())}",
                    "student_id": sid,
                    "payment_amount": amt,
                    "priority": prio,
                    "timestamp": time.ctime()
                }
                
                self.queue_mgr.add_to_queue(request)  # Uses semaphores/blocks
                print(f"MANUAL: {prio} payment SID{sid} ${amt} -> Queue!")
                
                if self.logger:
                    self.logger.log_produce(request)
                self.amount_entry.delete(0, tk.END)
            except ValueError:
                print("ERROR: Invalid selection/amount")
        
        tk.Button(payment_frame, text="ADD TO QUEUE", command=manual_request, bg="green", fg="white").grid(row=0, column=4, padx=10)
        
        # Control buttons
        control_frame = tk.Frame(self.root)
        control_frame.pack(pady=10)
        tk.Button(control_frame, text="Clear Queues", command=self.clear_queues, bg="orange", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Fund Selected", command=self.fund_selected, bg="purple", fg="white").pack(side=tk.LEFT, padx=5)

        self.update_ui()  # Start the refresh loop

    def update_student_dropdown(self):
        """Update dropdown with created students (balance > 0)"""
        students = self.account_mgr.get_student_list()
        options = [f"STU-{sid:03d} (${bal:.2f})" for sid, bal in students.items() if bal > 0]
        self.student_dropdown['values'] = options

    def fund_selected(self):
        """Add $50 to selected student"""
        try:
            selected = self.student_dropdown.get()
            if selected:
                sid = int(selected.split()[0].replace("STU-", ""))
                if self.account_mgr.fund_student(sid, 50.0):
                    print(f"FUNDED: STU-{sid:03d} +$50")
                    self.update_student_dropdown()
        except:
            print("ERROR: Select valid student")

    def clear_queues(self):
        """Helper to demo empty queue blocking"""
        with self.queue_mgr.mutex:
            self.queue_mgr.rush_q.clear()
            self.queue_mgr.normal_q.clear()
            print("Queues cleared for testing!")

    def update_ui(self):
        # Update Queue Labels
        rush_count = len(self.queue_mgr.rush_q)
        norm_count = len(self.queue_mgr.normal_q)
        self.q_label.config(text=f"Rush: {rush_count} | Normal: {norm_count}")

        # Update Stats
        if self.logger:
            stats = self.logger.get_stats()
            self.stats_label.config(text=f"Produced: {stats['total_produced']} | Consumed: {stats['total_consumed']} | Success: {stats['successful']} | Failed: {stats['failed']}")

        # Update Wallet Table + dropdown
        for i in self.tree.get_children():
            self.tree.delete(i)
        students = self.account_mgr.get_student_list()
        for acc_id, data in self.account_mgr.accounts.items():
            self.tree.insert("", "end", values=(f"STU-{acc_id:03d}", f"{data['balance']:.2f}"))
        self.update_student_dropdown()

        # Refresh every 1000ms (1 second)
        self.root.after(1000, self.update_ui)

    def start(self):
        self.root.mainloop()
