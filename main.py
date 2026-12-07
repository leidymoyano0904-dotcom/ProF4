import logging
import tkinter as tk
from tkinter import messagebox, ttk
from abc import ABC, abstractmethod


# Guarda los eventos y errores en software_fj.log
logging.basicConfig(
    filename="software_fj.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8"
)


# Excepciones personalizadas
class SoftwareFJError(Exception):
    pass


class ValidationError(SoftwareFJError):
    pass


class ServiceUnavailableError(SoftwareFJError):
    pass


class ReservationError(SoftwareFJError):
    pass


# Clase abstracta
class Entity(ABC):
    def __init__(self, entity_id):
        self._id = entity_id

    @property
    def id(self):
        return self._id

    @abstractmethod
    def describe(self):
        pass


# Cliente
class Customer(Entity):
    def __init__(self, customer_id, name, email, phone):
        super().__init__(customer_id)
        self.name = name
        self.email = email
        self.phone = phone

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        if not value or len(value.strip()) < 2:
            raise ValidationError("Name must contain at least 2 characters.")
        self._name = value.strip()

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        value = value.strip()
        if "@" not in value or "." not in value:
            raise ValidationError("Please enter a valid email address.")
        self._email = value

    @property
    def phone(self):
        return self._phone

    @phone.setter
    def phone(self, value):
        value = value.strip()
        if not value or not value.replace("+", "").isdigit():
            raise ValidationError("Phone must contain digits only.")
        self._phone = value

    def describe(self):
        return f"Customer #{self.id}: {self.name} | {self.email} | {self.phone}"


# Servicios
class Service(Entity, ABC):
    def __init__(self, service_id, name, hourly_rate, available=True):
        super().__init__(service_id)

        if hourly_rate <= 0:
            raise ValidationError("Hourly rate must be greater than zero.")

        self.name = name
        self.hourly_rate = hourly_rate
        self.available = available

    def validate(self, duration):
        if not self.available:
            raise ServiceUnavailableError(f"{self.name} is not available.")
        if duration <= 0:
            raise ValidationError("Duration must be greater than zero.")

    def calculate_cost(self, duration, discount=0, tax=0.19):
        self.validate(duration)

        if not 0 <= discount <= 1:
            raise ValidationError("Discount must be between 0 and 1.")

        return self.hourly_rate * duration * (1 - discount) * (1 + tax)

    @abstractmethod
    def describe(self):
        pass


class RoomReservation(Service):
    def __init__(self, service_id, name, hourly_rate, capacity, available=True):
        super().__init__(service_id, name, hourly_rate, available)

        if capacity < 1:
            raise ValidationError("Room capacity must be at least 1.")

        self.capacity = capacity

    def describe(self):
        return f"{self.name} (Room, capacity: {self.capacity})"


class EquipmentRental(Service):
    def __init__(self, service_id, name, hourly_rate, equipment_type, available=True):
        super().__init__(service_id, name, hourly_rate, available)
        self.equipment_type = equipment_type

    def describe(self):
        return f"{self.name} (Equipment: {self.equipment_type})"


class ExpertConsultation(Service):
    def __init__(self, service_id, name, hourly_rate, specialty, available=True):
        super().__init__(service_id, name, hourly_rate, available)
        self.specialty = specialty

    def describe(self):
        return f"{self.name} (Consultation: {self.specialty})"


# Reserva
class Reservation(Entity):
    def __init__(self, reservation_id, customer, service, duration):
        super().__init__(reservation_id)

        if not isinstance(customer, Customer):
            raise ValidationError("A valid customer is required.")
        if not isinstance(service, Service):
            raise ValidationError("A valid service is required.")

        service.validate(duration)
        self.customer = customer
        self.service = service
        self.duration = duration
        self.status = "Pending"

    def confirm(self):
        if self.status != "Pending":
            raise ReservationError("Only pending reservations can be confirmed.")

        self.status = "Confirmed"
        logging.info("Reservation %s confirmed.", self.id)

    def process(self):
        self.service.validate(self.duration)
        self.confirm()

    def describe(self):
        return (
            f"Reservation #{self.id} | {self.customer.name} | "
            f"{self.service.name} | {self.duration:g} hour(s) | {self.status}"
        )


# Aplicación e interfaz
class SoftwareFJApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Software FJ - Management System")
        self.root.geometry("900x620")

        self.customers = []
        self.reservations = []
        self.next_customer_id = 1
        self.next_reservation_id = 1

        self.services = [
            RoomReservation(1, "Meeting Room", 50000, 12),
            EquipmentRental(2, "Projector", 20000, "Audio-visual"),
            ExpertConsultation(3, "Business Advice", 80000, "Business"),
            RoomReservation(4, "Unavailable Room", 40000, 8, available=False),
        ]

        self.build_interface()
        logging.info("Application started.")

    def build_interface(self):
        ttk.Label(
            self.root,
            text="Software FJ Management System",
            font=("Arial", 18, "bold")
        ).pack(pady=10)

        form = ttk.Frame(self.root, padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="Customer name:").grid(row=0, column=0, sticky="w")
        self.name_entry = ttk.Entry(form, width=28)
        self.name_entry.grid(row=0, column=1, padx=5, pady=4)

        ttk.Label(form, text="Email:").grid(row=1, column=0, sticky="w")
        self.email_entry = ttk.Entry(form, width=28)
        self.email_entry.grid(row=1, column=1, padx=5, pady=4)

        ttk.Label(form, text="Phone:").grid(row=2, column=0, sticky="w")
        self.phone_entry = ttk.Entry(form, width=28)
        self.phone_entry.grid(row=2, column=1, padx=5, pady=4)

        ttk.Label(form, text="Service:").grid(row=0, column=2, sticky="w")
        self.service_box = ttk.Combobox(
            form,
            state="readonly",
            width=36,
            values=[service.describe() for service in self.services]
        )
        self.service_box.grid(row=0, column=3, padx=5, pady=4)
        self.service_box.current(0)

        ttk.Label(form, text="Duration (hours):").grid(row=1, column=2, sticky="w")
        self.duration_entry = ttk.Entry(form, width=12)
        self.duration_entry.insert(0, "1")
        self.duration_entry.grid(row=1, column=3, sticky="w", padx=5, pady=4)

        ttk.Button(
            form, text="Add Customer", command=self.add_customer
        ).grid(row=2, column=2, padx=5, pady=5)

        ttk.Button(
            form, text="Create Reservation", command=self.create_reservation
        ).grid(row=2, column=3, padx=5, pady=5)

        ttk.Button(
            self.root,
            text="Run 10 Test Simulations",
            command=self.run_simulations
        ).pack(pady=5)

        self.output = tk.Text(self.root, height=20, width=105)
        self.output.pack(padx=10, pady=10, fill="both", expand=True)

        self.show_data()

    def safe_action(self, action):
        try:
            action()
        except (SoftwareFJError, ValueError, TypeError) as error:
            logging.exception("Operation error: %s", error)
            messagebox.showerror("Operation Error", str(error))
        except Exception as error:
            logging.exception("Unexpected error: %s", error)
            messagebox.showerror(
                "Unexpected Error",
                "The operation failed. Check software_fj.log."
            )

    def add_customer(self):
        def action():
            customer = Customer(
                self.next_customer_id,
                self.name_entry.get(),
                self.email_entry.get(),
                self.phone_entry.get()
            )

            self.customers.append(customer)
            self.next_customer_id += 1
            logging.info("Customer added: %s", customer.name)

            self.name_entry.delete(0, tk.END)
            self.email_entry.delete(0, tk.END)
            self.phone_entry.delete(0, tk.END)

            messagebox.showinfo("Success", "Customer added successfully.")
            self.show_data()

        self.safe_action(action)

    def create_reservation(self):
        def action():
            if not self.customers:
                raise ReservationError("Add a customer before creating a reservation.")

            service_index = self.service_box.current()
            if service_index < 0:
                raise ValidationError("Select a service.")

            duration = float(self.duration_entry.get())
            service = self.services[service_index]

            reservation = Reservation(
                self.next_reservation_id,
                self.customers[-1],
                service,
                duration
            )

            reservation.process()
            self.reservations.append(reservation)
            self.next_reservation_id += 1

            cost = service.calculate_cost(duration)
            logging.info("Reservation created: %s", reservation.id)

            messagebox.showinfo(
                "Success",
                f"Reservation confirmed.\nTotal cost: ${cost:,.0f}"
            )
            self.show_data()

        self.safe_action(action)

    def run_simulations(self):
        for number in range(1, 11):
            try:
                if number % 2 == 0:
                    raise ValidationError(
                        f"Simulation {number}: intentional invalid-data test."
                    )

                logging.info("Simulation %s completed successfully.", number)

            except SoftwareFJError as error:
                logging.exception("Simulation error: %s", error)

            finally:
                logging.info("Simulation %s finished.", number)

        messagebox.showinfo(
            "Simulations",
            "10 test simulations completed. Check software_fj.log."
        )

    def show_data(self):
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, "=== CUSTOMERS ===\n")
        if self.customers:
            for customer in self.customers:
                self.output.insert(tk.END, customer.describe() + "\n")
        else:
            self.output.insert(tk.END, "No customers registered.\n")

        self.output.insert(tk.END, "\n=== SERVICES ===\n")
        for service in self.services:
            availability = "Available" if service.available else "Unavailable"
            self.output.insert(
                tk.END,
                f"{service.describe()} | ${service.hourly_rate:,.0f}/hour "
                f"| {availability}\n"
            )

        self.output.insert(tk.END, "\n=== RESERVATIONS ===\n")
        if self.reservations:
            for reservation in self.reservations:
                self.output.insert(tk.END, reservation.describe() + "\n")
        else:
            self.output.insert(tk.END, "No reservations registered.\n")


if __name__ == "__main__":
    root = tk.Tk()
    app = SoftwareFJApp(root)
    root.mainloop()
