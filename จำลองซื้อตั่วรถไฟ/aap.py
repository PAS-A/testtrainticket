import tkinter as tk
from tkinter import messagebox
import os

class Ticket:
    def __init__(self, start_station, end_station, distance, price):
        self.start_station = start_station
        self.end_station = end_station
        self.distance = distance
        self.price = price

class TicketSystem:
    def __init__(self):
        self.tickets = []
        self.revenue = []
        self.change = []
        self.station_stats = []
        self.load_data()

    def add_ticket(self, ticket):
        self.tickets.append(ticket)
        self.revenue.append(ticket.price)
        self.station_stats.append((ticket.start_station, ticket.end_station))

    def calculate_change(self, payment, price):
        return payment - price

    def save_data(self):
      with open('ticket_data.txt', 'w', encoding='utf-8') as f:
        f.write(f"Station Stats: {self.station_stats}\n")
        f.write(f"Revenue: {self.revenue}\n")
        f.write(f"Change: {self.change}\n")
        f.write("Tickets:\n")
        for ticket in self.tickets:
            f.write(f"{ticket.start_station} -> {ticket.end_station}: {ticket.distance} km, {ticket.price} บาท\n")


    def load_data(self):
        try:
            with open('ticket_data.txt', 'r') as f:
                lines = f.readlines()
                for line in lines:
                    if line.startswith("Revenue"):
                        self.revenue = eval(line.split(": ")[1])
                    elif line.startswith("Change"):
                        self.change = eval(line.split(": ")[1])
                    elif line.startswith("Station Stats"):
                        self.station_stats = eval(line.split(": ")[1])
                    elif line.startswith("Tickets:"):
                        ticket_lines = lines[lines.index(line) + 1:]
                        for ticket_line in ticket_lines:
                            if ticket_line.strip():
                                start_station, end_station, distance, price = ticket_line.split(":")[0].strip().split(" -> ")[0], ticket_line.split(":")[0].strip().split(" -> ")[1], int(ticket_line.split(":")[1].strip().split(" ")[0]), int(ticket_line.split(":")[1].strip().split(" ")[1])
                                ticket = Ticket(start_station, end_station, distance, price)
                                self.tickets.append(ticket)
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"Error loading data: {e}")


class TicketApp:
    def __init__(self, root):
        self.system = TicketSystem()
        
        self.stations = ["สถานี ALEPH", "สถานี BET", "สถานี GIMEL", "สถานี DALET"
                         , "สถานี HAY", "สถานี VAV", "สถานี ZAYIN", "สถานี KHET"
                         , "สถานี TET", "สถานี YUD"]
        
        tk.Label(root, text="สถานีต้นทาง").grid(row=0)
        tk.Label(root, text="สถานีปลายทาง").grid(row=1)
        tk.Label(root, text="จำนวนเงินที่จ่าย").grid(row=4)

        self.start_station_var = tk.StringVar(root)
        self.end_station_var = tk.StringVar(root)

        start_station_menu = tk.OptionMenu(root, self.start_station_var, *self.stations)
        end_station_menu = tk.OptionMenu(root, self.end_station_var, *self.stations)

        start_station_menu.config(font=("Arial", 12))
        end_station_menu.config(font=("Arial", 12))

        start_station_menu.grid(row=0, column=1)
        end_station_menu.grid(row=1, column=1)

        self.warning_label = tk.Label(root, text="", fg="red")
        self.warning_label.grid(row=2, columnspan=2)

        vcmd = (root.register(self.validate_amount), '%P')

        self.payment_entry = tk.Entry(root, validate='key', validatecommand=vcmd)
        self.payment_entry.grid(row=4, column=1)

        self.price_label = tk.Label(root, text="ราคาตั๋ว: - บาท")
        self.price_label.grid(row=3, columnspan=2)

        button_frame = tk.Frame(root)
        button_frame.grid(row=5, columnspan=2)
        tk.Button(button_frame, text="เพิ่ม 1 บาท", command=lambda: self.add_money(1)).grid(row=0, column=0)
        tk.Button(button_frame, text="เพิ่ม 2 บาท", command=lambda: self.add_money(2)).grid(row=0, column=1)
        tk.Button(button_frame, text="เพิ่ม 5 บาท", command=lambda: self.add_money(5)).grid(row=0, column=2)
        tk.Button(button_frame, text="เพิ่ม 10 บาท", command=lambda: self.add_money(10)).grid(row=0, column=3)
        tk.Button(button_frame, text="เพิ่ม 20 บาท", command=lambda: self.add_money(20)).grid(row=1, column=0)
        tk.Button(button_frame, text="เพิ่ม 50 บาท", command=lambda: self.add_money(50)).grid(row=1, column=1)
        tk.Button(button_frame, text="เพิ่ม 100 บาท", command=lambda: self.add_money(100)).grid(row=1, column=2)
        tk.Button(button_frame, text="เพิ่ม 500 บาท", command=lambda: self.add_money(500)).grid(row=2, column=0)
        tk.Button(button_frame, text="เพิ่ม 1000 บาท", command=lambda: self.add_money(1000)).grid(row=2, column=1)
        
        tk.Button(root, text="รีเซ็ตจำนวนเงิน", command=self.reset_payment).grid(row=6, column=0)

        tk.Button(root, text="ซื้อตั๋ว", command=self.buy_ticket).grid(row=6, column=1)

        self.start_station_var.trace('w', self.update_price)
        self.end_station_var.trace('w', self.update_price)

    def calculate_price(self, distance):
        return distance * 4  # สมมติว่าราคาต่อกิโลเมตรคือ 5 บาท

    def calculate_distance(self, start_station, end_station):
        station_index = {station: index for index, station in enumerate(self.stations)}
        return abs(station_index[start_station] - station_index[end_station]) * 4  # สมมติว่าระยะทางระหว่างสถานีคือ 10 กม.

    def update_price(self, *args):
        start_station = self.start_station_var.get()
        end_station = self.end_station_var.get()
        if start_station and end_station:
            if start_station == end_station:
                self.warning_label.config(text="สถานีต้นทางและสถานีปลายทางต้องไม่เป็นสถานีเดียวกัน")
                self.price_label.config(text="ราคาตั๋ว: - บาท", fg="black")
            else:
                distance = self.calculate_distance(start_station, end_station)
                price = self.calculate_price(distance)
                self.warning_label.config(text="")
                self.price_label.config(text=f"ราคาตั๋ว: {price} บาท", fg="black")
        else:
            if not start_station or not end_station:
                self.warning_label.config(text="กรุณาเลือกสถานีต้นทางและสถานีปลายทาง")
            else:
                self.warning_label.config(text="")
            self.price_label.config(text="ราคาตั๋ว: - บาท", fg="black")

    def validate_amount(self, new_value):
        # Check if the new value is empty or a valid integer
        if new_value == "" or new_value.isdigit():
            return True
        else:
            return False

    def add_money(self, amount):
        current_payment = self.payment_entry.get()
        if current_payment == "":
            current_payment = "0"
        new_payment = int(current_payment) + amount
        self.payment_entry.delete(0, tk.END)
        self.payment_entry.insert(0, str(new_payment))
        
    def reset_payment(self):
        """รีเซ็ตจำนวนเงินในช่องกรอกจำนวนเงิน"""
        self.payment_entry.delete(0, tk.END)

    def buy_ticket(self):
        start_station = self.start_station_var.get()
        end_station = self.end_station_var.get()

        if not start_station or not end_station:
            messagebox.showerror("Error", "กรุณาเลือกสถานีต้นทางและสถานีปลายทาง")
            return

        if start_station == end_station:
            messagebox.showerror("Error", "สถานีต้นทางและสถานีปลายทางต้องไม่เป็นสถานีเดียวกัน")
            return

        distance = self.calculate_distance(start_station, end_station)
        price = self.calculate_price(distance)

        if not self.payment_entry.get():
            messagebox.showerror("Error", "กรุณาใส่จำนวนเงินที่จ่าย")
            return

        payment = int(self.payment_entry.get())
        change = self.system.calculate_change(payment, price)

        if change < 0:
            messagebox.showerror("Error", "เงินไม่พอ")
        else:
            ticket = Ticket(start_station, end_station, distance, price)
            self.system.add_ticket(ticket)
            self.system.change.append(change)
            messagebox.showinfo("Success", f"ซื้อตั๋วสำเร็จ! เงินทอน: {change} บาท")
            self.system.save_data()
            # Reset values to default
            self.start_station_var.set("")
            self.end_station_var.set("")
            self.payment_entry.delete(0, tk.END)
            self.price_label.config(text="ราคาตั๋ว: - บาท", fg="black")

root = tk.Tk()
root.title("ระบบขายตั๋วรถไฟ")
root.option_add("*Font","20")
app = TicketApp(root)

root.mainloop()
