def REPORT():
    print("----------------------------------")
    print("SUMMARY AND REPORT FOR BOOKINGS")
    print("----------------------------------\n")

    #total bookings
    total_bookings = 0
    for b in existed_payment:
        total_bookings = len(existed_payment)
    print("Total Bookings:", total_bookings)

    #confirmed and cancelled bookings
    confirmed = 0
    cancelled = 0
    for b in existed_payment:
        if b[7] == "CONFIRMED":
            confirmed += 1
        else:
            cancelled += 1
    print("Confirmed:", confirmed)
    print("Cancelled:", cancelled)

#ticket sold
    tickets_sold = 0
    for b in existed_payment:
        if b[7] == "CONFIRMED":
            tickets_sold += b[5]
    print("Tickets Sold:", tickets_sold)

#ticket remaining
    tickets_remaining = 0
    for s in exist_show:
        tickets_remaining += s[5]
    print("Tickets Remaining:", tickets_remaining)

#revenue
    revenue = 0
    for b in existed_payment:
        if b[7] == "CONFIRMED":
            revenue += b[6]
    print(f"Total Revenue: ${revenue:.2f}")





