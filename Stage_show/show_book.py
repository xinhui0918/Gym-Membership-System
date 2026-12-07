import math
import os
import tkinter as tk
from tkinter import messagebox
from tkinter import *

"""File path management"""
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SHOWS_FILE = os.path.join(BASE_DIR, "shows.txt")
BOOKINGS_FILE = os.path.join(BASE_DIR, "bookings.txt")


"""validate_quantity(), book_tickets(), showsave_helper()"""
class Show:
    def __init__(self, show_id , name, date , time , price , quantity): 
        """Encapsulate the show details"""

        self.__showid = show_id
        self.__name = name
        self.__date = date
        self.__time = time
        self.__price = price
        self.__quantity = quantity

    """ Getter methods """
    def get_showid(self):
        return self.__showid
    
    def get_name(self):
        return self.__name
    
    def get_date(self):
        return self.__date
    
    def get_time(self):
        return self.__time
    
    def get_price(self):
        return self.__price

    def get_quantity(self):
        return self.__quantity


    def validate_quantity(self, qty):
        if qty <= 0:
            raise ValueError("Please enter a positive number of tickets.")
        if self.__quantity == 0:
            raise ValueError("Sorry, this show is sold out.")
        if qty > self.__quantity:
            raise ValueError(f"Only {self.__quantity} ticket(s) are available.")

    def book_tickets(self, qty):
        """Validate first then change"""
        self.validate_quantity(qty)
        self.__quantity -= qty

    def showsave_helper(self):
        return (f"{self.__showid},{self.__name},{self.__date},{self.__time},{self.__price:.2f},{self.__quantity}")


"""calculate_total(), get_summary(), booksave_helper()"""    
class Booking:
    def __init__(self, booking_id, show_name, show_date, show_time, ticket_price, quantity , status="CONFIRMED"):
        """Encapsulate the booking details"""

        self.__booking_id = booking_id
        self.__show_name = show_name
        self.__show_date = show_date
        self.__show_time = show_time
        self.__ticket_price = ticket_price
        self.__quantity = quantity
        self.__status = status

    """ Getter methods """
    def booking_id(self):
        return self.__booking_id

    def show_name(self):
        return self.__show_name

    def show_date(self):
        return self.__show_date

    def show_time(self):
        return self.__show_time

    def ticket_price(self):
        return self.__ticket_price

    def quantity(self):
        return self.__quantity

    def status(self):
        return self.__status


    @classmethod
    def from_show(cls, booking_id, show, quantity):
        return cls(booking_id, show.get_name(), show.get_date(),show.get_time(), show.get_price(), quantity)

    @classmethod
    def load_helper(cls, line):
        # unique_id, show_name, show_date, show_time, ticket_price, get_amount, total
        p = [x.strip() for x in line.split(",")]
        if len(p) != 8:
            raise ValueError("Wrong number of fields")
        status = p[7].upper()
        if status not in ("CONFIRMED", "CANCELLED"):
            raise ValueError("Invalid status")
        return cls(int(p[0]), p[1], p[2], p[3], float(p[4]), int(p[5]), status)

    def calculate_total(self):
        return round(self.__ticket_price * self.__quantity, 2)

    def get_summary(self):
        return (
            f"Booking ID       : {self.__booking_id}\n"
            f"Show             : {self.__show_name}\n"
            f"Date             : {self.__show_date}\n"
            f"Time             : {self.__show_time}\n"
            f"Ticket quantity  : {self.__quantity}\n"
            f"Price per ticket : RM {self.__ticket_price:.2f}\n"
            f"Total payable    : RM {self.calculate_total():.2f}"
        )

    def booksave_helper(self):
        return (f"{self.__booking_id},{self.__show_name},{self.__show_date},"
                f"{self.__show_time},{self.__ticket_price:.2f},"
                f"{self.__quantity},{self.calculate_total():.2f},{self.__status}")


"""loads and saves shows.txt"""
class ShowFileManager:
    DEFAULT_SHOWS = ["1001,GTA Live,15/12/2026,1900-2130,30.00,100",
                    "1002,Resident Evil 2,12/12/2026,1400-2000,200.00,44"]
    
    def __init__(self, filename=SHOWS_FILE):
            self.__filename = filename
            self.__shows = []
            # Check if the file exists, if not create it with default shows
            if not os.path.exists(filename):
                with open(filename, "w") as f:
                    f.write("\n".join(self.DEFAULT_SHOWS) + "\n")
            self.load()

    def load(self):
        self.__shows = []
        with open(self.__filename, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    p = [x.strip() for x in line.split(",")]
                    self.__shows.append(
                        Show(int(p[0]), p[1], p[2], p[3], float(p[4]), int(p[5])))
                except (ValueError, IndexError):
                    print(f"Invalid line in shows file: {line}")

    def save(self):
        with open(self.__filename, "w") as f:
            for i in self.__shows:
                f.write(i.showsave_helper() + "\n")

    def get_all(self):
        return list(self.__shows)

"""loads and saves bookings.txt, generate_unique_id()"""
class BookingsFileManager:
    def __init__(self, filename=BOOKINGS_FILE):
        self.__filename = filename
        self.__bookings = []
        if not os.path.exists(filename):
            open(filename, "w").close()
        self.load()

    def load(self):
        self.__bookings = []
        with open(self.__filename, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    self.__bookings.append(Booking.load_helper(line))
                except ValueError:
                    print(f"Invalid line in bookings file: {line}")

    def generate_unique_id(self):
        existing_ids = {booking.booking_id() for booking in self.__bookings}
        for unique_id in range(1000, 100000):
            if unique_id not in existing_ids:
                return unique_id
        raise ValueError("No unique ID available.")

    def add_booking(self, booking):
        self.__bookings.append(booking)
        with open(self.__filename, "a") as f:
            f.write(booking.booksave_helper() + "\n")


"""GUI PART"""
class TicketBookingApp():
    def __init__(self, window, on_exit):
        self.window = window
        self.on_exit = on_exit
        self.window.title("Stage Show Ticket Booking")
        # initialize ShowFileManager and BookingsFileManager
        self.show_manager = ShowFileManager()
        self.booking_manager = BookingsFileManager()

        self.screen_startup()

    def clear_window(self):
        for clear in self.window.winfo_children(): #return all stuff in the window then remove them
            clear.destroy()

    def screen_startup(self):
        self.clear_window()

        self.lbl_title = Label(self.window, text="Welcome to Stage Show Ticket Booking", font=("Arial", 16)).pack(pady=20 , anchor='n')
        self.exit_button = Button(self.window, text="Back to Menu", bg="red", fg="white", font=("Arial", 12 , "bold"), command=self.quitbooking).pack(padx=10, pady=10, anchor='ne')

        self.lbl_listbox = tk.Listbox(self.window, font=("Consolas", 10), width=85) # font set to monospace for better alignment
        header = f"{'ID':<10} {'Show':<30} {'Date':<15} {'Time':<15} {'Price (RM)':>12} {'Available':>12}"
        self.lbl_listbox.insert("end", header)
        self.lbl_listbox.insert("end", "-" * len(header))
        for show in self.show_manager.get_all():
            row = (
                f"{show.get_showid():<10} "
                f"{show.get_name():<30.30} "      
                f"{show.get_date():<15} "
                f"{show.get_time():<15} "
                f"{show.get_price():>12.2f} "     
                f"{show.get_quantity():>12}"
            )
            self.lbl_listbox.insert("end", row)
        self.lbl_listbox.pack(pady = 10 , fill = tk.BOTH, expand = True)

        self.lbl_hint = tk.Label(self.window, text="Enter the Show ID to book tickets:")
        self.lbl_hint.pack(pady=5)
        self.entry_id = tk.Entry(self.window)
        self.entry_id.pack(pady=5)
        self.btn_book = tk.Button(self.window, text="Book Ticket", command=self.book_ticket_prompt)
        self.btn_book.pack(pady=5)

    def book_ticket_prompt(self):
        try:
            user_input = int(self.entry_id.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid Show ID.")
            return
      
        show = None
        for s in self.show_manager.get_all():
            if s.get_showid() == user_input:
                show = s
                break

        if show == None:
            messagebox.showerror("Error", "Show not found.")
            return

        self.prompt_quantity(show)

    def prompt_quantity(self, show):
        self.clear_window()
        self.back_button = tk.Button(self.window, text="Back", command=self.screen_startup)
        self.back_button.place(x=630, y=20)

        self.center_frame = tk.Frame(self.window)
        self.center_frame.place(relx=0.5, rely=0.5, anchor="center")

        self.lbl_qty = tk.Label(self.center_frame, text=f"Enter the number of tickets to book for {show.get_name()}")
        self.lbl_qty.pack(pady=(0, 15))
        

        self.entry_qty = tk.Entry(self.center_frame, justify="center")
        self.entry_qty.pack(pady=(0, 15))
        self.btn_confirm = tk.Button(self.center_frame, text="Confirm Booking", command=lambda: self.confirm_booking(show)) #without lambda, the arguments will not be passed to the function
        self.btn_confirm.pack(pady=(0, 15))

    def confirm_booking(self, show):
        try:
            quantity = int(self.entry_qty.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number of tickets.")
            return

        try:
            show.validate_quantity(quantity)   # rules live in Show only
        except ValueError:
            messagebox.showerror("Error", f"Invalid quantity. Please enter a number between 1 and {show.get_quantity()}.")
            return

        self.payment_ticket(show, quantity)
    

    def payment_ticket(self, show, quantity): # create a new window for payment role play
        total_price = round(show.get_price() * quantity, 2)

        root = tk.Toplevel(self.window) #lock the main window until this one is closed
        root.transient(self.window)
        root.grab_set()

        root.title("Payment Window")
        self.lbl_payment = tk.Label(root, text="Payment", font=("Arial", 14, "bold"))
        self.lbl_payment.pack(pady=5)
        

        self.lbl_receipt = tk.Label(root, text=f"Ticket Receipt\n"
                                                f"Show: {show.get_name()}\n"
                                                f"Date: {show.get_date()}\n"
                                                f"Time: {show.get_time()}\n"
                                                f"Number of tickets: {quantity}\n"
                                                f"Total price: RM {total_price:.2f}\n\n"
                                                f"Please confirm your payment of RM {total_price:.2f} to complete the booking.\n\n"
                                                f"Enter payment amount below:"
                                                )
        self.lbl_receipt.pack(pady=5)
        self.entry_payment = tk.Entry(root)
        self.entry_payment.pack(pady=5)

        self.center_frame = tk.Frame(root)
        self.center_frame.pack(pady=5)

        self.btn_pay = tk.Button(self.center_frame, text="Pay", bg="green", fg="white",font = ("Arial", 10 , "bold"), command=lambda: self.process_payment(root, show, quantity, total_price))
        self.btn_pay.pack(side="left", padx=10, pady=5)
        self.exit_button = tk.Button(self.center_frame, text="Cancel" , bg="red", fg="white", font = ("Arial", 10 , "bold"), command=root.destroy)
        self.exit_button.pack(side="right", padx=10, pady=5)

    def process_payment(self, root, show, quantity, total_price):
        try:
            payment = float(self.entry_payment.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid payment amount.", parent=root)
            return

        if not math.isfinite(payment) or round(payment, 2) < total_price:
            messagebox.showerror(
                "Error",
                f"Payment is less than total price. Please pay at least RM {total_price:.2f}.",
                parent=root)
            return
        
        change = round(payment - total_price, 2)
        try:
            show.book_tickets(quantity)
            unique_id = self.booking_manager.generate_unique_id()
            booking = Booking.from_show(unique_id, show, quantity)
            self.booking_manager.add_booking(booking)
            self.show_manager.save()
        except ValueError as e:
            messagebox.showerror("Error", str(e), parent=root)
            return
        except OSError as e:
            messagebox.showerror("File error", f"Could not save data:\n{e}", parent=root)
            return

        messagebox.showinfo(
            "Success",
            f"Payment successful. Change: RM {change:.2f}\n"
            f"Booking successful! Your booking ID is {unique_id}.",
            parent=root)
        root.destroy()
        self.screen_startup()  # Return to the main screen after payment and booking
        
    def quitbooking(self):
            self.on_exit()          #on_exit store the function to call when exiting the booking screen, which is the main menu builder function


# """########################### DEBUGGING PURPOSES ###########################"""
# if __name__ == "__main__": 
#     window = Tk()
#     window.geometry('700x540')
#     app = TicketBookingApp(window)
#     window.mainloop()
