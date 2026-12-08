import os
import tkinter as tk
from tkinter import messagebox


# Keep this file in the same folder as shows.txt and bookings.txt.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SHOWS_FILE = os.path.join(BASE_DIR, "shows.txt")
BOOKINGS_FILE = os.path.join(BASE_DIR, "bookings.txt")


# ==========================================================
# BOOKING CLASS
# Stores one booking record and protects its attributes.
# ==========================================================
class Booking:
    def __init__(self, booking_id, show_name, show_date, show_time,
                 ticket_price, quantity, total_price, status="CONFIRMED"):
        self.__booking_id = int(booking_id)
        self.__show_name = str(show_name)
        self.__show_date = str(show_date)
        self.__show_time = str(show_time)
        self.__ticket_price = float(ticket_price)
        self.__quantity = int(quantity)
        self.__total_price = float(total_price)
        self.__status = str(status).strip().upper()

    # Getter methods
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

    def total_price(self):
        return self.__total_price

    def status(self):
        return self.__status

    # Setter method
    def set_status(self, new_status):
        self.__status = str(new_status).strip().upper()

    def save_helper(self):
        return (f"{self.__booking_id},{self.__show_name},{self.__show_date},"
                f"{self.__show_time},{self.__ticket_price:.2f},"
                f"{self.__quantity},{self.__total_price:.2f},{self.__status}")


# =========================================================================
# SHOW CLASS
# The available ticket quantity can be updated when a booking is cancelled.
# =========================================================================
class Show:
    def __init__(self, show_id, name, date, time, price, available_quantity):
        self.id = int(show_id)
        self.name = str(name)
        self.date = str(date)
        self.time = str(time)
        self.__price = float(price)
        self.__available_quantity = int(available_quantity)

    def get_price(self):
        return self.__price

    def get_seat(self):
        return self.__available_quantity

    def set_seat(self, new_quantity):
        if int(new_quantity) < 0:
            return False
        self.__available_quantity = int(new_quantity)
        return True

    def showsave_helper(self):
        return (f"{self.id},{self.name},{self.date},{self.time},"
                f"{self.__price:.2f},{self.__available_quantity}")


# ==========================================================
# FILE MANAGER CLASS
# Reads and saves shows.txt and bookings.txt.
# ==========================================================
class CancellationFileManager:
    def __init__(self, shows_file=SHOWS_FILE, bookings_file=BOOKINGS_FILE):
        self.shows_file = shows_file
        self.bookings_file = bookings_file

    def load_shows(self):
        shows = []
        with open(self.shows_file, "r") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()
                if not line:
                    continue
                parts = [item.strip() for item in line.split(",")]
                if len(parts) != 6:
                    raise ValueError(f"Invalid shows.txt record at line {line_number}.")
                shows.append(Show(parts[0], parts[1], parts[2], parts[3], parts[4], parts[5]))
        return shows

    def load_bookings(self):
        bookings = []
        with open(self.bookings_file, "r") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()
                if not line:
                    continue
                parts = [item.strip() for item in line.split(",")]
                # Older combined code may write 7 fields and leave a trailing
                # closing bracket after total_price. Clean that old format here.
                if len(parts) >= 7:
                    parts[6] = parts[6].rstrip(")").strip()
                if len(parts) == 7:
                    parts.append("CONFIRMED")
                if len(parts) != 8:
                    raise ValueError(f"Invalid bookings.txt record at line {line_number}.")
                bookings.append(Booking(parts[0], parts[1], parts[2], parts[3],
                                        parts[4], parts[5], parts[6], parts[7]))
        return bookings

    def save_shows(self, shows):
        with open(self.shows_file, "w", encoding="utf-8") as file:
            for show in shows:
                file.write(show.showsave_helper() + "\n")

    def save_bookings(self, bookings):
        with open(self.bookings_file, "w", encoding="utf-8") as file:
            for booking in bookings:
                file.write(booking.save_helper() + "\n")


# ==========================================================
# CANCELLATION CLASS
# Contains the main cancellation process
# ==========================================================
class Cancellation:
    def __init__(self, file_manager):
        self.file_manager = file_manager

    def find_booking(self, bookings, target_id):
        booking_dict = {booking.booking_id(): booking for booking in bookings}
        return booking_dict.get(target_id)

    def find_show(self, shows, booking):
        show_dict = {
            (show.name, show.date, show.time): show
            for show in shows
        }
        show_key = (booking.show_name(), booking.show_date(), booking.show_time())
        return show_dict.get(show_key)

    def cancel_booking(self, target_id):
        # Load the latest data from the text files before changing anything.
        shows = self.file_manager.load_shows()
        bookings = self.file_manager.load_bookings()

        booking = self.find_booking(bookings, target_id)
        if booking is None:
            return False, "Booking ID not found.", None

        if booking.status() == "CANCELLED":
            return False, "This booking has already been cancelled.", booking

        show = self.find_show(shows, booking)
        if show is None:
            return False, "The corresponding show could not be found. No changes were made.", booking

        # Update booking status and restore the tickets.
        booking.set_status("CANCELLED")
        restored_quantity = show.get_seat() + booking.quantity()
        show.set_seat(restored_quantity)

        # Save both updated files.
        self.file_manager.save_bookings(bookings)
        self.file_manager.save_shows(shows)

        return True, "Booking cancelled successfully.", booking


# ==========================================================
# TKINTER GUI CLASS
# ==========================================================
class CancelTicket:
    def __init__(self, master=None, file_manager=None, back=None):

        if master is None:
            self.root = tk.Tk()
        else:
            self.root = master #我删了tk toplevel，没有多弹窗了

        self.root.title("Cancel Ticket")
        self.root.geometry("700x540")
        self.old_bg = self.root.cget("bg") #load回原本的颜色

        self.file_manager = file_manager if file_manager else CancellationFileManager()
        self.cancellation = Cancellation(self.file_manager)
        self.current_booking = None
        self.back = back #加这个去call back main_menu.py
        self.create_widgets()

    
    def create_widgets(self):

        # Main background
        self.root.configure(bg="black")

        # Main frame
        self.frame = tk.Frame(
            self.root,
            bg="gray",
            relief="groove",
            bd=2
        )
        self.frame.place(x=20, y=15, width=680, height=510)

        # Main title
        self.title_label = tk.Label(
            self.frame,
            text="BOOKING CANCELLATION",
            font=("Helvetica", 20, "bold"),
            bg="gray",
            fg="white"
        )
        self.title_label.place(x=150, y=15, width=380, height=40)

        # Booking ID label
        self.id_label = tk.Label(
            self.frame,
            text="Enter Booking ID:",
            font=("Helvetica", 12, "bold"),
            bg="gray",
            fg="white"
        )
        self.id_label.place(x=65, y=75, width=150, height=30)

        # Booking ID entry
        self.entry_id = tk.Entry(
            self.frame,
            font=("Helvetica", 12),
            bg="gray",
            fg="white",
            insertbackground="white"
        )
        self.entry_id.place(x=225, y=75, width=220, height=30)

        # Search button
        self.search_button = tk.Button(
            self.frame,
            text="Search",
            command=self.search_booking,
            font=("Helvetica", 10, "bold"),
            bg="gray",
            fg="white"
        )
        self.search_button.place(x=465, y=75, width=110, height=30)

        # Information title
        self.details_title = tk.Label(
            self.frame,
            text="Show Ticket Information",
            font=("Helvetica", 15, "bold"),
            bg="gray",
            fg="white"
        )
        self.details_title.place(x=175, y=125, width=330, height=30)

        # Booking information
        self.value_labels = {}

        fields = [
            ("Booking ID", 170),
            ("Show Name", 210),
            ("Show Date", 250),
            ("Show Time", 290),
            ("Ticket Amount", 330),
            ("Total Amount", 370),
            ("Status", 410),
        ]

        for field_name, y_position in fields:

            label = tk.Label(
                self.frame,
                text=field_name + ":",
                anchor="w",
                font=("Helvetica", 11, "bold"),
                bg="gray",
                fg="white"
            )
            label.place(x=100, y=y_position, width=160, height=25)

            value = tk.Label(
                self.frame,
                text="-",
                anchor="w",
                font=("Helvetica", 11),
                bg="gray",
                fg="lightgray"
            )
            value.place(x=280, y=y_position, width=300, height=25)

            self.value_labels[field_name] = value

        # Confirmation message
        self.confirm_label = tk.Label(
            self.frame,
            text="Are you sure you want to cancel?",
            font=("Helvetica", 12, "bold"),
            bg="gray",
            fg="white"
        )
        self.confirm_label.place(x=155, y=445, width=370, height=25)

        # No button
        self.no_button = tk.Button(
            self.frame,
            text="No",
            command=self.go_back,
            font=("Helvetica", 11, "bold"),
            bg="red",
            fg="white"
        )
        self.no_button.place(x=205, y=475, width=100, height=28)

        # Yes button
        self.yes_button = tk.Button(
            self.frame,
            text="Yes",
            command=self.on_button_yes,
            font=("Helvetica", 11, "bold"),
            bg="green",
            fg="white"
        )
        self.yes_button.place(x=375, y=475, width=100, height=28)


    def clear_details(self):
        self.current_booking = None
        for value in self.value_labels.values():
            value.config(text="-")

    def search_booking(self):
        self.clear_details()
        user_input = self.entry_id.get().strip()

        if not user_input.isdigit():
            messagebox.showerror("Invalid Input", "Please enter a valid numeric Booking ID.", parent=self.root)
            return

        target_id = int(user_input)
        if target_id < 1000:
            messagebox.showerror("Invalid Booking ID", "Booking ID must be at least 1000.", parent=self.root)
            return

        try:
            bookings = self.file_manager.load_bookings()
            booking = self.cancellation.find_booking(bookings, target_id)

            if booking is None:
                messagebox.showerror("Not Found", "Booking ID not found.", parent=self.root)
                return

            if booking.status() == "CANCELLED":
                messagebox.showwarning("Already Cancelled", "This booking has already been cancelled.", parent=self.root)
                self.show_booking_details(booking)
                return

            shows = self.file_manager.load_shows()
            show = self.cancellation.find_show(shows, booking)
            if show is None:
                messagebox.showerror("Show Not Found", "The corresponding show could not be found.", parent=self.root)
                return

            self.current_booking = booking
            self.show_booking_details(booking)

        except FileNotFoundError as error:
            messagebox.showerror("File Error", f"File not found: {error.filename}", parent=self.root)
        except (ValueError, OSError) as error:
            messagebox.showerror("Data Error", str(error), parent=self.root)

    def show_booking_details(self, booking):
        self.value_labels["Booking ID"].config(text=str(booking.booking_id()))
        self.value_labels["Show Name"].config(text=booking.show_name())
        self.value_labels["Show Date"].config(text=booking.show_date())
        self.value_labels["Show Time"].config(text=booking.show_time())
        self.value_labels["Ticket Amount"].config(text=str(booking.quantity()))
        self.value_labels["Total Amount"].config(text=f"RM {booking.total_price():.2f}")
        self.value_labels["Status"].config(text=booking.status())

    def on_button_no(self):
        self.clear_details()
        self.entry_id.delete(0, tk.END)
        messagebox.showinfo("Cancelled", "Cancellation process stopped.", parent=self.root)

    def on_button_yes(self):
        if self.current_booking is None:
            messagebox.showerror("Error", "Please search for a valid booking first.", parent=self.root)
            return

        confirm = messagebox.askyesno(
            "Confirm Cancellation",
            "Are you sure you want to cancel this booking?",
            parent=self.root
        )
        if not confirm:
            return

        try:
            success, message, booking = self.cancellation.cancel_booking(
                self.current_booking.booking_id()
            )
            if success:
                self.show_booking_details(booking)
                messagebox.showinfo("Success", message, parent=self.root)
            else:
                messagebox.showerror("Cancellation Failed", message, parent=self.root)
                self.clear_details()

        except FileNotFoundError as error:
            messagebox.showerror("File Error", f"File not found: {error.filename}", parent=self.root)
        except (ValueError, OSError) as error:
            messagebox.showerror("Save Error", str(error), parent=self.root)


    def clear_window(self):
        for clear in self.root.winfo_children(): #return all stuff in the window then remove them
            clear.destroy()

    def go_back(self):
        self.clear_window()      # 拆掉自己的画面
        self.root.configure(bg=self.old_bg)    # 这个画面会把窗口背景改成黑色，返回前要改回来
        if self.back:
            self.back()
        else:
            self.root.destroy()

# ==========================================================
# import CancelTicket and call CancelTicket(root) from the Staff Menu.
# ==========================================================
if __name__ == "__main__":
    app = CancelTicket()
    app.root.mainloop()