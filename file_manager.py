import json
import os
from car_record import Vehicle
from datetime import datetime

class Storage:
    def __init__(self, database_file="parking_data.json"):
        self.db_file = database_file

    def save(self, vehicle_list):
        try:
            data_to_write = [v.to_json_format() for v in vehicle_list]
            
            with open(self.db_file, 'w') as f:
                json.dump(data_to_write, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Failed to save: {str(e)}")
            return False

    def load(self):
        try:
            if not os.path.exists(self.db_file):
                return []
            
            with open(self.db_file, 'r') as f:
                data = json.load(f)
            
            vehicles = [Vehicle.from_json(d) for d in data]
            return vehicles
        except Exception as e:
            print(f"Failed to load: {str(e)}")
            return []

    def clear_all(self):
        try:
            with open(self.db_file, 'w') as f:
                json.dump([], f)
            return True
        except Exception as e:
            print(f"Failed to clear: {str(e)}")
            return False

    def is_file_present(self):
        return os.path.exists(self.db_file)

    def get_file_size(self):
        try:
            if self.is_file_present():
                return os.path.getsize(self.db_file)
            return 0
        except Exception as e:
            print(f"Error getting size: {str(e)}")
            return 0

    def export_csv(self, vehicle_list, output_file="parking_report.csv"):
        try:
            with open(output_file, 'w') as f:
                f.write("Plate,Owner,Phone,Spot,CheckIn,CheckOut\n")
                
                for vehicle in vehicle_list:
                    info = vehicle.to_json_format()
                    checkout_val = info['check_out'] if info['check_out'] else "ACTIVE"
                    
                    line = f"{info['registration']},{info['owner']},{info['phone']},{info['spot']},{info['check_in']},{checkout_val}\n"
                    f.write(line)
            
            return True
        except Exception as e:
            print(f"CSV export failed: {str(e)}")
            return False

    def create_backup(self):
        try:
            if not self.is_file_present():
                return None
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = f"parking_backup_{timestamp}.json"
            
            with open(self.db_file, 'r') as src:
                content = src.read()
            
            with open(backup_file, 'w') as dest:
                dest.write(content)
            
            return backup_file
        except Exception as e:
            print(f"Backup failed: {str(e)}")
            return None
