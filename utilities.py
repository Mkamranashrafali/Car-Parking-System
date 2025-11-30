import os
from time_fee import TimeUtils

def section_header(title_text):
    print("\n" + "=" * 60)
    centered = title_text.center(58)
    print(f" {centered}")
    print("=" * 60)

def horizontal_line(length=60):
    print("-" * length)

def success_msg(message):
    print(f"✓ OK: {message}")

def error_msg(message):
    print(f"✗ FAIL: {message}")

def info_msg(message):
    print(f"ℹ INFO: {message}")

def warning_msg(message):
    print(f"⚠ WARN: {message}")

def format_money(amount):
    return f"${amount:,.2f}"

def clear_screen():
    cmd = 'cls' if os.name == 'nt' else 'clear'
    os.system(cmd)

def pause_for_user():
    input("\nPress ENTER to continue...")

def table_header_line():
    print("\n" + "-" * 130)
    cols = f"{'Plate':<15} {'Owner':<20} {'Phone':<15} {'Spot':<8} {'Entry':<20} {'Exit':<20} {'Duration':<15} {'Status':<10}"
    print(cols)
    print("-" * 130)

def table_data_row(vehicle_obj, duration_str="", status_str=""):
    entry_time = TimeUtils.format_datetime(vehicle_obj.check_in)
    exit_time = TimeUtils.format_datetime(vehicle_obj.check_out)
    
    row = f"{vehicle_obj.registration:<15} {vehicle_obj.owner:<20} {vehicle_obj.phone:<15} {vehicle_obj.spot:<8} {entry_time:<20} {exit_time:<20} {duration_str:<15} {status_str:<10}"
    print(row)

def ask_yes_no(question_text):
    while True:
        response = input(f"{question_text} (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            return True
        elif response in ['n', 'no']:
            return False
        print("Please enter yes or no")

def ask_for_number(question_text):
    attempts = 0
    while attempts < 3:
        try:
            num_val = float(input(question_text))
            if num_val <= 0:
                print("Enter a positive number")
                attempts += 1
                continue
            return num_val
        except ValueError:
            print("Thats not a valid number")
            attempts += 1
    return None

def display_vehicle_details(vehicle_obj, fee_info=None):
    horizontal_line()
    print(f"Plate        : {vehicle_obj.registration}")
    print(f"Owner        : {vehicle_obj.owner}")
    print(f"Phone        : {vehicle_obj.phone}")
    print(f"Spot Number  : {vehicle_obj.spot}")
    print(f"Check In     : {TimeUtils.format_datetime(vehicle_obj.check_in)}")
    print(f"Check Out    : {TimeUtils.format_datetime(vehicle_obj.check_out)}")
    print(f"Duration     : {TimeUtils.pretty_duration(vehicle_obj)}")
    
    if fee_info:
        horizontal_line()
        print(f"Minutes      : {fee_info['minutes']}")
        print(f"Hours        : {fee_info['hours']}")
        print(f"Hourly Rate  : ${fee_info['rate_per_hour']}")
        print(f"Total Cost   : ${fee_info['total_cost']}")
    
    horizontal_line()
