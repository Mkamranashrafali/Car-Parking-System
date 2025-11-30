import os
from datetime import datetime
from utilities import *
from input_validator import InputChecker
from time_fee import TimeUtils

class UserInterface:
    def __init__(self, manager):
        self.manager = manager

    def display_main_menu(self):
        clear_screen()
        section_header("PARKING LOT SYSTEM")
        print("\n1. Park a Car")
        print("2. Remove a Car")
        print("3. Look Up Vehicle")
        print("4. View All Vehicles")
        print("5. Show Lot Status")
        print("6. Calculate Fee")
        print("7. View All Records")
        print("8. Settings")
        print("9. Exit Program")
        horizontal_line()
        choice = input("Enter your choice (1-9): ").strip()
        return choice

    def park_vehicle(self):
        section_header("PARK A VEHICLE")
        try:
            plate_num = InputChecker.ask_for_input(
                "License Plate (e.g., ABC-1234): ",
                InputChecker.validate_plate
            )
            if not plate_num:
                return False
            
            plate_num = plate_num.upper()
            
            existing = self.manager.find_car(plate_num)
            if existing:
                error_msg("This car is already parked!")
                return False
            
            owner_name = InputChecker.ask_for_input(
                "Owner Name: ",
                InputChecker.validate_owner_name
            )
            if not owner_name:
                return False
            
            phone_number = InputChecker.ask_for_input(
                "Phone Number: ",
                InputChecker.validate_phone
            )
            if not phone_number:
                return False
            
            if self.manager.park_car(plate_num, owner_name, phone_number):
                parked_car = self.manager.find_car(plate_num)
                success_msg(f"Car parked successfully! Assigned to Spot: {parked_car.spot}")
                print(f"Entry Time: {parked_car.check_in.strftime('%Y-%m-%d %H:%M:%S')}")
                return True
            else:
                error_msg("Parking failed! Lot may be full!")
                return False
        except Exception as e:
            error_msg(f"Error: {str(e)}")
            return False
        finally:
            pause_for_user()

    def remove_vehicle(self):
        section_header("REMOVE A VEHICLE")
        try:
            plate_num = input("License Plate: ").strip().upper()
            car_data = self.manager.find_car(plate_num)
            
            if not car_data:
                error_msg("Vehicle not found!")
                pause_for_user()
                return False
            
            print("\nVehicle Details:")
            print(f"  Plate    : {car_data.registration}")
            print(f"  Owner    : {car_data.owner}")
            print(f"  Spot     : {car_data.spot}")
            
            fee_breakdown = self.manager.fee_calc.get_breakdown(car_data)
            print(f"  Duration : {fee_breakdown['hours']} hours")
            print(f"  Fee      : ${fee_breakdown['total_cost']}")
            
            if ask_yes_no("\nRemove this vehicle?"):
                if self.manager.remove_car(plate_num):
                    success_msg("Vehicle removed successfully!")
                    return True
                else:
                    error_msg("Failed to remove vehicle!")
                    return False
            else:
                info_msg("Cancelled - vehicle remains parked")
                return False
        except Exception as e:
            error_msg(f"Error: {str(e)}")
            return False
        finally:
            pause_for_user()

    def lookup_vehicle(self):
        section_header("LOOK UP VEHICLE")
        try:
            plate_num = input("License Plate: ").strip().upper()
            car_data = self.manager.find_car(plate_num)
            
            if car_data:
                success_msg("Vehicle found!")
                display_vehicle_details(car_data)
                duration_text = TimeUtils.pretty_duration(car_data)
                print(f"Current Status   : PARKED")
                print(f"Duration         : {duration_text}")
            else:
                error_msg("Vehicle not found in system!")
        except Exception as e:
            error_msg(f"Error: {str(e)}")
        finally:
            pause_for_user()

    def show_all_vehicles(self):
        section_header("ALL VEHICLES PARKED")
        try:
            all_cars = self.manager.list_all_vehicles()
            
            if not all_cars:
                info_msg("No vehicles currently parked")
                pause_for_user()
                return
            
            table_header_line()
            for car in all_cars:
                duration_str = TimeUtils.pretty_duration(car)
                table_data_row(car, duration_str, "PARKED")
            
            print("-" * 130)
            print(f"\nTotal Vehicles: {len(all_cars)}")
        except Exception as e:
            error_msg(f"Error: {str(e)}")
        finally:
            pause_for_user()

    def show_lot_status(self):
        section_header("PARKING LOT STATUS")
        try:
            status = self.manager.get_status()
            all_vehicles = self.manager.list_all_vehicles()
            
            print(f"Total Capacity   : {status['capacity']} spots")
            print(f"Occupied         : {status['occupied']} spots")
            print(f"Available        : {status['available']} spots")
            print(f"Utilization      : {status['utilization']:.1f}%")
            horizontal_line()
            print(f"Vehicles Parked  : {len(all_vehicles)}")
            
            if status['utilization'] >= 90:
                warning_msg("Lot is almost full!")
            elif status['utilization'] >= 75:
                warning_msg("Lot is getting full")
        except Exception as e:
            error_msg(f"Error: {str(e)}")
        finally:
            pause_for_user()

    def calculate_parking_fee(self):
        section_header("CALCULATE PARKING FEE")
        try:
            plate_num = input("License Plate: ").strip().upper()
            car_data = self.manager.find_car(plate_num)
            
            if not car_data:
                error_msg("Vehicle not found!")
                pause_for_user()
                return
            
            fee_info = self.manager.fee_calc.get_breakdown(car_data)
            
            horizontal_line()
            print(f"Plate           : {car_data.registration}")
            print(f"Owner           : {car_data.owner}")
            print(f"Parked Since    : {car_data.check_in.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"Current Time    : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            horizontal_line()
            print(f"Total Minutes   : {fee_info['minutes']}")
            print(f"Total Hours     : {fee_info['hours']}")
            print(f"Rate Per Hour   : ${fee_info['rate_per_hour']}")
            print(f"Total Fee       : ${fee_info['total_cost']}")
            horizontal_line()
        except Exception as e:
            error_msg(f"Error: {str(e)}")
        finally:
            pause_for_user()

    def show_all_history(self):
        section_header("PARKING HISTORY & RECORDS")
        try:
            all_history = self.manager.db.load()
            
            if not all_history:
                info_msg("No records found")
                pause_for_user()
                return
            
            print(f"Total Records: {len(all_history)}\n")
            table_header_line()
            
            for vehicle in all_history:
                duration_str = TimeUtils.pretty_duration(vehicle)
                status = "DEPARTED" if vehicle.check_out else "PARKED"
                table_data_row(vehicle, duration_str, status)
            
            print("-" * 130)
        except Exception as e:
            error_msg(f"Error: {str(e)}")
        finally:
            pause_for_user()

    def settings_menu(self):
        while True:
            clear_screen()
            section_header("SETTINGS")
            print("\n1. Change Hourly Rate")
            print("2. Change Minimum Fee")
            print("3. Create Backup")
            print("4. Return to Main Menu")
            horizontal_line()
            choice = input("Choose option (1-4): ").strip()
            
            if choice == "1":
                self.update_hourly_rate()
            elif choice == "2":
                self.update_minimum_fee()
            elif choice == "3":
                self.backup_data()
            elif choice == "4":
                break
            else:
                error_msg("Invalid choice! Try again.")
                pause_for_user()

    def update_hourly_rate(self):
        section_header("UPDATE HOURLY RATE")
        print(f"Current Rate: ${self.manager.fee_calc.rate_per_hour}\n")
        try:
            new_rate = ask_for_number("New Hourly Rate ($): ")
            if new_rate:
                self.manager.fee_calc.update_rate(new_rate)
                success_msg(f"Rate updated to: ${new_rate}")
            else:
                error_msg("Invalid rate entered")
        except Exception as e:
            error_msg(f"Error: {str(e)}")
        finally:
            pause_for_user()

    def update_minimum_fee(self):
        section_header("UPDATE MINIMUM FEE")
        print(f"Current Minimum: ${self.manager.fee_calc.minimum_charge}\n")
        try:
            new_minimum = ask_for_number("New Minimum Fee ($): ")
            if new_minimum:
                self.manager.fee_calc.update_minimum(new_minimum)
                success_msg(f"Minimum fee updated to: ${new_minimum}")
            else:
                error_msg("Invalid amount entered")
        except Exception as e:
            error_msg(f"Error: {str(e)}")
        finally:
            pause_for_user()

    def backup_data(self):
        section_header("CREATE DATA BACKUP")
        try:
            backup_file = self.manager.db.create_backup()
            if backup_file:
                success_msg(f"Backup created: {backup_file}")
                backup_size = os.path.getsize(backup_file)
                print(f"Backup Size: {backup_size} bytes")
            else:
                warning_msg("No data to backup")
        except Exception as e:
            error_msg(f"Error: {str(e)}")
        finally:
            pause_for_user()

