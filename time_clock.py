"""
Time Clock Program with Hourly Wage Tracking
Tracks employee clock in/out times and calculates wages
"""

from datetime import datetime
from typing import Optional

from time_clock_gui import TimeClockData


class TimeClock(TimeClockData):
    
    def add_employee(self, employee_id: str, name: str, hourly_rate: float):
        """Add a new employee to the system"""
        if employee_id in self.data["employees"]:
            print(f"Employee {employee_id} already exists!")
            return False
        
        self.data["employees"][employee_id] = {
            "name": name,
            "hourly_rate": hourly_rate,
            "clocked_in": False,
            "current_entry": None
        }
        self.save_data()
        print(f"Employee {name} added successfully with hourly rate: ${hourly_rate:.2f}")
        return True
    
    def update_hourly_rate(self, employee_id: str, new_rate: float):
        """Update an employee's hourly rate"""
        if employee_id not in self.data["employees"]:
            print(f"Employee {employee_id} not found!")
            return False
        
        old_rate = self.data["employees"][employee_id]["hourly_rate"]
        self.data["employees"][employee_id]["hourly_rate"] = new_rate
        self.save_data()
        print(f"Hourly rate updated from ${old_rate:.2f} to ${new_rate:.2f}")
        return True
    
    def clock_in(self, employee_id: str):
        """Clock in an employee"""
        success, message = super().clock_in(employee_id)
        print(message)
        return success
    
    def clock_out(self, employee_id: str):
        """Clock out an employee and calculate wages"""
        success, message = super().clock_out(employee_id)
        print(message)
        return success
    
    def view_employee_status(self, employee_id: str):
        """View current status of an employee"""
        if employee_id not in self.data["employees"]:
            print(f"Employee {employee_id} not found!")
            return
        
        employee = self.data["employees"][employee_id]
        print(f"\n--- Employee Status ---")
        print(f"Name: {employee['name']}")
        print(f"ID: {employee_id}")
        print(f"Hourly Rate: ${employee['hourly_rate']:.2f}")
        print(f"Status: {'CLOCKED IN' if employee['clocked_in'] else 'CLOCKED OUT'}")
        
        if employee['clocked_in']:
            entry = self.data["time_entries"][employee["current_entry"]]
            clock_in_dt = datetime.fromisoformat(entry["clock_in"])
            print(f"Clocked in at: {clock_in_dt.strftime('%Y-%m-%d %I:%M:%S %p')}")
        print()
    
    def list_employees(self):
        """List all employees"""
        if not self.data["employees"]:
            print("No employees in the system.")
            return
        
        print("\n--- All Employees ---")
        for emp_id, emp in self.data["employees"].items():
            status = "CLOCKED IN" if emp["clocked_in"] else "CLOCKED OUT"
            print(f"{emp_id}: {emp['name']} - ${emp['hourly_rate']:.2f}/hr - {status}")
        print()
    
    def view_time_entries(self, employee_id: Optional[str] = None):
        """View time entries, optionally filtered by employee"""
        entries = self.data["time_entries"]
        
        if employee_id:
            entries = [e for e in entries if e["employee_id"] == employee_id]
            if not entries:
                print(f"No time entries found for employee {employee_id}")
                return
        
        if not entries:
            print("No time entries found.")
            return
        
        print("\n--- Time Entries ---")
        for i, entry in enumerate(entries, 1):
            print(f"\nEntry #{i}")
            print(f"Employee: {entry['name']} ({entry['employee_id']})")
            
            clock_in_dt = datetime.fromisoformat(entry["clock_in"])
            print(f"Clock In: {clock_in_dt.strftime('%Y-%m-%d %I:%M:%S %p')}")
            
            if entry["clock_out"]:
                clock_out_dt = datetime.fromisoformat(entry["clock_out"])
                print(f"Clock Out: {clock_out_dt.strftime('%Y-%m-%d %I:%M:%S %p')}")
                print(f"Hours Worked: {entry['hours_worked']:.2f}")
                print(f"Hourly Rate: ${entry['hourly_rate']:.2f}")
                print(f"Wages Earned: ${entry['wages']:.2f}")
            else:
                print(f"Clock Out: Still clocked in")
        print()
    
    def calculate_total_wages(self, employee_id: Optional[str] = None):
        """Calculate total wages, optionally for a specific employee"""
        total_hours, total_wages, count = super().calculate_total_wages(employee_id)
        if not count:
            print("No completed time entries found.")
            return
        
        print("\n--- Wage Summary ---")
        if employee_id:
            employee_name = self.data["employees"].get(employee_id, {}).get("name", "Unknown")
            print(f"Employee: {employee_name} ({employee_id})")
        else:
            print("All Employees")
        print(f"Total Hours Worked: {total_hours:.2f}")
        print(f"Total Wages: ${total_wages:.2f}\n")


def main():
    """Main program loop"""
    clock = TimeClock()
    
    while True:
        print("\n========== TIME CLOCK SYSTEM ==========")
        print("1. Add Employee")
        print("2. Update Hourly Rate")
        print("3. Clock In")
        print("4. Clock Out")
        print("5. View Employee Status")
        print("6. List All Employees")
        print("7. View Time Entries")
        print("8. Calculate Total Wages")
        print("9. Exit")
        print("=======================================")
        
        choice = input("\nEnter your choice (1-9): ").strip()
        
        if choice == "1":
            emp_id = input("Enter employee ID: ").strip()
            name = input("Enter employee name: ").strip()
            try:
                rate = float(input("Enter hourly rate: $").strip())
                clock.add_employee(emp_id, name, rate)
            except ValueError:
                print("Invalid hourly rate!")
        
        elif choice == "2":
            emp_id = input("Enter employee ID: ").strip()
            try:
                rate = float(input("Enter new hourly rate: $").strip())
                clock.update_hourly_rate(emp_id, rate)
            except ValueError:
                print("Invalid hourly rate!")
        
        elif choice == "3":
            emp_id = input("Enter employee ID: ").strip()
            clock.clock_in(emp_id)
        
        elif choice == "4":
            emp_id = input("Enter employee ID: ").strip()
            clock.clock_out(emp_id)
        
        elif choice == "5":
            emp_id = input("Enter employee ID: ").strip()
            clock.view_employee_status(emp_id)
        
        elif choice == "6":
            clock.list_employees()
        
        elif choice == "7":
            emp_id = input("Enter employee ID (or press Enter for all): ").strip()
            clock.view_time_entries(emp_id if emp_id else None)
        
        elif choice == "8":
            emp_id = input("Enter employee ID (or press Enter for all): ").strip()
            clock.calculate_total_wages(emp_id if emp_id else None)
        
        elif choice == "9":
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice! Please try again.")


if __name__ == "__main__":
    main()
