import os
import tkinter as tk
from tkinter import messagebox
from ticbook import TicketBookingApp
from admin_show import StageShowApp
from booking_cancellation import CancelTicket

#===================================================
# GLOBAL DATA
#===================================================
admin_id = 1234

def check_admin_id(text):
    text = text.strip()
    return text.isdigit() and int(text) == admin_id


class MainMenu:
    def __init__(self, menu):
        self.menu = menu
        self.menu.title("Main Menu")
        self.menu.geometry("700x540")
        self.ScreenMenu()

    def ScreenMenu(self):
        self.clear_window()
        self.menu.title("Main Menu")
        # Create buttons for each option
        self.frame = tk.Frame(self.menu, width=400, height=300, bg="lightgrey")
        self.frame.pack(fill="both", expand=True)
        title = tk.Label(self.frame, text="Stage Show Ticketing System", font=("Arial", 16), bg="darkred")
        title.pack(fill="x", ipady=40)

        btn_customer = tk.Button(self.frame, text="Customer", font=("Arial", 13, "bold"), width=50, height=4, command=self.open_customer)
        btn_customer.pack(pady=30)

        btn_admin = tk.Button(self.frame, text="Admin", font=("Arial", 13, "bold"), width=50, height=4, command=self.open_admin)
        btn_admin.pack(pady=10)

    def open_customer(self):
        self.clear_window()
        TicketBookingApp(self.menu, back=self.ScreenMenu)

    def open_admin(self):
        self.clear_window()
        self.screen_check_admin()
    

    #Check admin id and password
    def screen_check_admin(self):
        self.clear_window()
        self.menu.title("Admin Login")
        tk.Label(self.menu, text="Enter The ADMIN WORKER ID number:").pack(pady=5)
        entry = tk.Entry(self.menu, show="*", font=("Arial", 14))
        entry.pack(pady=10)

        #check admin id
        def verify():
            ok = check_admin_id(entry.get())
            if not ok:
                messagebox.showerror("Error", "Wrong Admin ID. Please try again.")
                return
            self.screen_admin_menu()

        tk.Button(self.menu, text="Login", width=16, command=verify).pack(pady=8)
        tk.Button(self.menu, text="Back", width=16, command=self.ScreenMenu).pack()
        
    def screen_admin_menu(self):
        self.clear_window()
        self.menu.title("Admin Menu")
        tk.Button(self.menu, text="1. Admin Show Menu", width=26, height=2, command=self.open_show_admin).pack(pady=8)
        tk.Button(self.menu, text="2. Cancel Customer Ticket", width=26, height=2, command=self.open_booking_cancellation).pack(pady=8)
        tk.Button(self.menu, text="3. Logout", width=26, height=2, command=self.ScreenMenu).pack(pady=8)      # 取代 EXIT()

    def open_show_admin(self):
        self.clear_window()
        StageShowApp(self.menu, back=self.screen_admin_menu)   

    def open_booking_cancellation(self):
        self.clear_window()
        CancelTicket(self.menu, back=self.screen_admin_menu)
        
    def clear_window(self):
        for w in self.menu.winfo_children():
            w.destroy()
if __name__ == "__main__":
    root = tk.Tk()
    main_menu = MainMenu(root)
    root.mainloop()