from avl_tree import AVLTree
from car_record import Vehicle
from parking_slots import ParkingLot
from time_fee import FeeCalculator, TimeUtils
from file_manager import Storage

class ParkingManager:
    def __init__(self, total_slots=50):
        self.vehicle_tree = AVLTree()
        self.lot = ParkingLot(total_slots)
        self.fee_calc = FeeCalculator(hourly_rate=50, min_fee=50)
        self.time_helper = TimeUtils()
        self.db = Storage()
        self._load_previous()

    def _load_previous(self):
        try:
            records = self.db.load()
            for vehicle in records:
                if not vehicle.check_out:
                    self.vehicle_tree.add(vehicle)
                    self.lot.occupied.add(vehicle.spot)
        except Exception as e:
            print(f"Failed to load previous data: {e}")

    def park_car(self, plate, owner, phone, car_type="sedan", is_reservation=False, reservation_time=None):
        try:
            slot_num = self.lot.reserve_slot()
            if slot_num is None:
                return False
            
            car = Vehicle(plate, owner, phone, slot_num, car_type=car_type, 
                         is_reservation=is_reservation, reservation_time=reservation_time)
            success = self.vehicle_tree.add(car)
            if not success:
                self.lot.release_slot(slot_num)
                return False
            
            self.save()
            return True
        except Exception as e:
            print(f"Error parking vehicle: {e}")
            return False

    def remove_car(self, plate):
        try:
            car = self.vehicle_tree.find(plate)
            if car is None:
                return False
            
            car.exit_car()
            self.lot.release_slot(car.spot)
            result = self.vehicle_tree.remove(plate)
            if result is None:
                return False
            
            self.save()
            return True
        except Exception as e:
            print(f"Error removing vehicle: {e}")
            return False

    def find_car(self, plate):
        try:
            return self.vehicle_tree.find(plate)
        except Exception as e:
            print(f"Error finding vehicle: {e}")
            return None

    def list_all_vehicles(self):
        try:
            return self.vehicle_tree.get_all()
        except Exception as e:
            print(f"Error listing vehicles: {e}")
            return []

    def total_vehicles(self):
        try:
            return self.vehicle_tree.size()
        except Exception as e:
            print(f"Error counting vehicles: {e}")
            return 0

    def get_status(self):
        used_count = self.lot.count_used()
        total = self.lot.capacity
        return {
            'capacity': total,
            'occupied': used_count,
            'available': self.lot.count_available(),
            'utilization': (used_count / total) * 100,
            'is_full': self.lot.is_full(),
            'total_cars': self.total_vehicles()
        }

    def calculate_fee(self, plate):
        try:
            car = self.find_car(plate)
            if car is None:
                return None
            return self.fee_calc.compute_cost(car)
        except Exception as e:
            print(f"Error calculating fee: {e}")
            return None

    def save(self):
        try:
            current_vehicles = self.vehicle_tree.get_all()
            historical = self.db.load()
            all_data = []
            
            for v in historical:
                if v.check_out:
                    all_data.append(v)
            
            for v in current_vehicles:
                all_data.append(v)
            
            return self.db.save(all_data)
        except Exception as e:
            print(f"Error saving data: {e}")
            return False

    def export_to_file(self, filename="parking_report.csv"):
        try:
            all_records = self.db.load()
            return self.db.export_csv(all_records, filename)
        except Exception as e:
            print(f"Error exporting data: {e}")
            return False
