import os
import tkinter as tk
from tkinter import messagebox
from datetime import datetime          # 【新增】原本没 import

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SHOWS_FILE = os.path.join(BASE_DIR, "shows.txt")
BOOKINGS_FILE = os.path.join(BASE_DIR, "bookings.txt")

#===================================================
# GLOBAL DATA
#===================================================
admin_id = 1234
exist_show = []
max_num_show = 50
existed_payment = []


#===================================================
# DATA CLASSES
#===================================================
class StageShow:
    def __init__(self, id, name, date, time, price, seat):
        self.id = int(id)
        self.name = str(name)
        self.date = str(date)
        self.time = str(time)
        self.__price = float(price)
        self.__seat = int(seat)

    def get_price(self):
        return self.__price

    def set_price(self, ticket_price):
        if float(ticket_price) > 0:
            self.__price = float(ticket_price)
            return True
        return False

    def get_seat(self):
        return self.__seat

    def set_seat(self, ticket_quantity):
        if int(ticket_quantity) > 0:
            self.__seat = int(ticket_quantity)
            return True
        return False



class BookingShow:                          
    def __init__(self, id, name, date, time, price, amount, total_price, status):
        self.id = int(id)
        self.name = str(name)
        self.date = str(date)
        self.time = str(time)
        self.__price = float(price)
        self.__amount = int(amount)
        self.__total_price = float(total_price)
        self.__status = str(status)

    def get_price(self):       return self.__price

    def get_amount(self):      return self.__amount

    def get_total_price(self): return self.__total_price

    def get_status(self):      return self.__status


#===================================================
# FILE LOAD / SAVE   
#===================================================
def LOAD_BOOKINGS():
    existed_payment.clear()
    if not os.path.exists(BOOKINGS_FILE):
        return
    with open(BOOKINGS_FILE, "r") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            data = [x.strip() for x in line.split(",")]

            if len(data) == 7:              # 旧记录没有 status
                data.append("CONFIRMED")

            existed_payment.append(BookingShow(
                int(data[0]), data[1], data[2], data[3],
                float(data[4]), int(data[5]), float(data[6]), data[7]))



def SAVE_BOOKINGS():
    with open(BOOKINGS_FILE, "w") as file:
        for cust in existed_payment:
            file.write(f"{cust.id},{cust.name},{cust.date},{cust.time},{cust.get_price()},"
                       f"{cust.get_amount()},{cust.get_total_price()},{cust.get_status()}\n")


def SAVE_SHOW():
    with open(SHOWS_FILE, "w") as file:
        for cust in exist_show:
            file.write(f"{cust.id},{cust.name},{cust.date},{cust.time},{cust.get_price()},{cust.get_seat()}\n")


def LOAD_SHOWS():
    exist_show.clear()
    if not os.path.exists(SHOWS_FILE):
        return ["shows.txt not found."]

    with open(SHOWS_FILE, "r") as file:
        for line in file:
            if line.strip():
                data = line.strip().split(",")
                exist_show.append(StageShow(int(data[0]), data[1], data[2], data[3], float(data[4]), int(data[5])))


#===================================================
# VALIDATION   【改】全部回传 (True, 值) 或 (False, 错误讯息)
#===================================================
class ValidationStaff:

    def check_admin_id(text):
        if not text.strip().isdigit():
            return False
        if int(text) != admin_id:
            return False
        return True

    def check_name(name):
        name = name.strip()
        if not name:
            return False, "Show name cannot be empty."
        if "," in name:
            return False, "Show name cannot contain ','."
        return True, name

    def check_date(day, month, year, current_show=False):
        try:
            d, m, y = int(day), int(month), int(year)
            input_date = datetime(y, m, d).date()
        except ValueError:
            return False, "Please enter a valid date (numbers only)."
        if input_date < datetime.now().date():
            return False, "Please put a date after today."
        show_date = f"{d:02d}/{m:02d}/{y}"          # 补 0，跟文件格式一致
        for s in exist_show:
            if s is not current_show and s.date == show_date:
                return False, "The date had been exist. Please change date."
        return True, show_date

    def check_time(start, hours):
        if len(start) != 4 or not start.isdigit():
            return False, "Please enter 4 digit start time (Exp: 0930)."
        if int(start) >= 2400 or int(start) % 100 >= 60:
            return False, "Invalid time set."
        try:
            hours = int(hours)
        except ValueError:
            return False, "Hours must be a number."
        if not 1 <= hours <= 6:
            return False, "Time must be 1 - 6 hours."
        end = (int(start) + hours * 100) % 2400
        return True, f"{start}-{end:04d}"

    def check_price(text):
        try:
            price = float(text)
        except ValueError:
            return False, "Ticket price must be a number."
        if price <= 0:
            return False, "Ticket price must be positive."
        return True, price

    def check_seat(text):
        try:
            seat = int(text)
        except ValueError:
            return False, "Seat must be a whole number."
        if seat <= 0:
            return False, "Seat must be positive."
        return True, seat

    def has_booking(show):
        # 如果取消的订单不应该锁住 show，可以加上: and b.get_status() != "CANCELLED"
        return any(b.name == show.name and b.date == show.date and b.time == show.time and b.get_status() != "CANCELLED"
                   for b in existed_payment)


#===================================================
# GUI
#===================================================
class StageShowApp:
    def __init__(self, show):
        self.show = show
        self.show.title("Stage Show Management System")
        self.show.geometry("700x540")
        self.screen_register()

    def clear_window(self):
        for w in self.show.winfo_children():
            w.destroy()

    def title(self, text):
        tk.Label(self.show, text=text, font=("Arial", 18, "bold")).pack(pady=20)

    # ---------- Register() ----------
    def screen_register(self):
        self.clear_window()
        self.title("Stage Show Ticketing System")
        tk.Label(self.show, text="Select your role:", font=("Arial", 12)).pack(pady=5)
        tk.Button(self.show, text="1. Customer", width=22, height=2,
                  command=self.screen_customer).pack(pady=8)
        tk.Button(self.show, text="2. Admin", width=22, height=2,
                  command=self.screen_check_admin).pack(pady=8)
        tk.Button(self.show, text="Exit", width=10,
                  command=self.show.destroy).pack(pady=15)

    def screen_customer(self):
        self.clear_window()
        self.title("Customer")
        # TODO: 接到 combine20.py 的 TicketBookingApp
        tk.Label(self.show, text="(Customer booking module)").pack(pady=10)
        tk.Button(self.show, text="Back", width=14, command=self.screen_register).pack(pady=10)

    # ---------- CHECK_ADMIN() ----------
    def screen_check_admin(self):
        self.clear_window()
        self.title("Admin Login")
        tk.Label(self.show, text="Enter The ADMIN WORKER ID number:").pack(pady=5)
        entry = tk.Entry(self.show, show="*", font=("Arial", 14))
        entry.pack(pady=10)

        #check admin id
        def verify():
            ok = ValidationStaff.check_admin_id(entry.get())
            if not ok:
                messagebox.showerror("Error", "Wrong Admin ID. Please try again.")
                return
            self.screen_admin_menu()

        tk.Button(self.show, text="Login", width=16, command=verify).pack(pady=8)
        tk.Button(self.show, text="Back", width=16, command=self.screen_register).pack()

    # ---------- ADMIN_MENU() ----------
    def screen_admin_menu(self):
        self.clear_window()
        self.title("Admin Menu")
        tk.Button(self.show, text="1. Admin Show Menu", width=26, height=2, command=self.screen_show_menu).pack(pady=8)
        tk.Button(self.show, text="2. Cancel Customer Ticket", width=26, height=2, command=lambda: messagebox.showinfo("Info", "TODO: 接 booking_cancellation"))\
            .pack(pady=8)
        tk.Button(self.show, text="3. Logout", width=26, height=2, command=self.screen_register).pack(pady=8)      # 取代 EXIT()

    # ---------- ADMIN_SHOW_MENU() + VIEW_SHOW() ----------
    def screen_show_menu(self):
        self.clear_window()
        self.title("Admin Show Menu")

        top_frame = tk.Frame(self.show)
        top_frame.pack(fill=tk.BOTH, padx=20, pady=(20, 10))

        btn_frame = tk.Frame(top_frame)
        btn_frame.pack(side=tk.LEFT, fill=tk.Y)

        list_frame = tk.Frame(top_frame)
        list_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        listbox = tk.Listbox(list_frame, width=60, height=12, font=("Consolas", 10))
        listbox.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        header = f"{'ID':<6} {'Show':<20} {'Date':<12} {'Time':<10} {'Price':>8} {'Seat':>6}"
        listbox.insert(tk.END, header)
        listbox.insert(tk.END, "-" * len(header))
        for s in exist_show:
            listbox.insert(tk.END, f"{s.id:<6} {s.name:<20.20} {s.date:<12} {s.time:<10} "
                                   f"{s.get_price():>8.2f} {s.get_seat():>6}")
        if not exist_show:
            listbox.insert(tk.END, "Now don't have any show. Please create a new show.")

        row = tk.Frame(self.show)
        row.pack(pady=8)
        tk.Label(row, text="Target Show ID:", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        entry_id = tk.Entry(row, width=12)
        entry_id.pack(side=tk.LEFT)

        def find_target():
            raw = entry_id.get().strip()
            if not raw.isdigit():
                messagebox.showerror("Error", "Please enter a valid Show ID.")
                return False
            for s in exist_show:
                if s.id == int(raw):
                    if ValidationStaff.has_booking(s):
                        messagebox.showerror("Rejected", "The customer have book this show already.")
                        return False
                    return s
            messagebox.showerror("Error", "SHOW ID NOT FOUND.")
            return False

        def validation_create():
            if len(exist_show) >= max_num_show:
                messagebox.showerror("Error", "The Stage Show is FULL.")
                return
            self.screen_show_form()

        def validation_modify():
            show = find_target()
            if show:
                self.screen_show_form(show)

        def validation_delete():
            show = find_target()
            if show:
                self.delete_show(show)

        tk.Button(btn_frame, text="Create Show", width=14,height=5, command=validation_create).pack(fill=tk.X)
        tk.Button(btn_frame, text="Modify Show", width=14,height=5, command=validation_modify).pack(fill=tk.X)
        tk.Button(btn_frame, text="Delete Show", width=14, height=5, command=validation_delete).pack(fill=tk.X)
        tk.Button(btn_frame, text="Back", width=14, height=5, command=self.screen_admin_menu).pack(fill=tk.X)

    # ---------- CREATE_SHOW() / MODIFY_SHOW() 共用 ----------
    def screen_show_form(self, show=False):
        self.clear_window()
        self.title("Create Show" if show is False else f"Modify Show {show.id}")

        form = tk.Frame(self.show)
        form.pack(pady=5)
        labels = ["Show Name", "Day (DD)", "Month (MM)", "Year (YYYY)",
                  "Start Time (0000)", "Perform Hours (1-6)", "Ticket Price", "Seats"]
        entries = {}
        for i, text in enumerate(labels):
            tk.Label(form, text=text + ":", anchor="e", width=18).grid(row=i, column=0, pady=4)
            e = tk.Entry(form, width=25)
            e.grid(row=i, column=1, pady=4)
            entries[text] = e

         # MODIFY: 先把旧资料填进去
        if show is not False:
            day, month, year = show.date.split("/")
            start, end = show.time.split("-")
            hours = ((int(end) - int(start)) % 2400) // 100
            for key, value in zip(labels, [show.name, day, month, year, start, hours,
                                           show.get_price(), show.get_seat()]):
                entries[key].insert(0, str(value))

        def submit():
            checks = [
                ValidationStaff.check_name(entries["Show Name"].get()),
                ValidationStaff.check_date(entries["Day (DD)"].get(), entries["Month (MM)"].get(), entries["Year (YYYY)"].get(), current_show=show),
                ValidationStaff.check_time(entries["Start Time (0000)"].get().strip(),
                                           entries["Perform Hours (1-6)"].get()),
                ValidationStaff.check_price(entries["Ticket Price"].get()),
                ValidationStaff.check_seat(entries["Seats"].get()),
            ]
            for item in checks: 
                if not item[0]:
                    messagebox.showerror("Error", "Invalid input. Please check your entries.")
                    return
            name  = checks[0][1]
            date  = checks[1][1]
            time  = checks[2][1]
            price = checks[3][1]
            seat  = checks[4][1]

            if show is False:
                new_id = 1001 if not exist_show else max(show.id for show in exist_show) + 1
                exist_show.append(StageShow(new_id, name, date, time, price, seat))  # 【修】不再 int(price)
            else:
                show.name, show.date, show.time = name, date, time
                show.set_price(price)
                show.set_seat(seat)

            SAVE_SHOW()
            messagebox.showinfo("Success","Show saved successfully.")
            self.screen_show_menu()

        tk.Button(self.show, text="Save", width=14, command=submit).pack(pady=8)
        tk.Button(self.show, text="Cancel", width=14, command=self.screen_show_menu).pack()

    # ---------- DELETE_SHOW() ----------
    def delete_show(self, show):
        if not messagebox.askyesno("Delete", f"Delete show {show.id} - {show.name}?"):
            return
        if not messagebox.askyesno("Double Confirm", "Please double confirm. This cannot be undone."):
            return
        exist_show.remove(show)
        SAVE_SHOW()
        messagebox.showinfo("Success", "Show Deleted")
        self.screen_show_menu()


if __name__ == "__main__":
    LOAD_SHOWS()
    LOAD_BOOKINGS()
    window = tk.Tk()
    app = StageShowApp(window)
    window.mainloop()
