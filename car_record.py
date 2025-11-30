from datetime import datetime

class Vehicle:
    def __init__(self, plate, owner_name, phone_num, slot, check_in=None, car_type="sedan", is_reservation=False, reservation_time=None):
        self.registration = plate
        self.owner = owner_name
        self.phone = phone_num
        self.spot = slot
        self.check_in = check_in or datetime.now()
        self.check_out = None
        self.car_type = car_type  # sedan, suv, truck, motorcycle
        self.is_reservation = is_reservation
        self.reservation_time = reservation_time

    def exit_car(self, time_exit=None):
        self.check_out = time_exit or datetime.now()

    def get_duration_secs(self):
        exit_time = self.check_out or datetime.now()
        duration = exit_time - self.check_in
        return duration.total_seconds()

    def get_duration_mins(self):
        total_secs = self.get_duration_secs()
        mins = int(total_secs // 60)
        remainder = total_secs % 60
        if remainder > 0:
            mins += 1
        return max(mins, 1)

    def get_duration_hours(self):
        total_mins = self.get_duration_mins()
        hours = total_mins // 60
        remainder = total_mins % 60
        if remainder > 0:
            hours += 1
        return max(hours, 1)

    def display_info(self):
        entry_str = self.check_in.strftime("%Y-%m-%d %H:%M:%S")
        exit_str = self.check_out.strftime("%Y-%m-%d %H:%M:%S") if self.check_out else "STILL PARKED"
        return f"Plate: {self.registration} | Owner: {self.owner} | Phone: {self.phone} | Spot: {self.spot} | In: {entry_str} | Out: {exit_str}"

    def to_json_format(self):
        exit_formatted = self.check_out.strftime("%Y-%m-%d %H:%M:%S") if self.check_out else None
        reservation_formatted = self.reservation_time.strftime("%Y-%m-%d %H:%M:%S") if self.reservation_time else None
        return {
            'registration': self.registration,
            'owner': self.owner,
            'phone': self.phone,
            'spot': self.spot,
            'check_in': self.check_in.strftime("%Y-%m-%d %H:%M:%S"),
            'check_out': exit_formatted,
            'car_type': getattr(self, 'car_type', 'sedan'),
            'is_reservation': getattr(self, 'is_reservation', False),
            'reservation_time': reservation_formatted
        }

    @staticmethod
    def from_json(json_data):
        car = Vehicle(
            plate=json_data['registration'],
            owner_name=json_data['owner'],
            phone_num=json_data['phone'],
            slot=json_data['spot'],
            check_in=datetime.strptime(json_data['check_in'], "%Y-%m-%d %H:%M:%S"),
            car_type=json_data.get('car_type', 'sedan'),
            is_reservation=json_data.get('is_reservation', False)
        )
        if json_data['check_out']:
            car.check_out = datetime.strptime(json_data['check_out'], "%Y-%m-%d %H:%M:%S")
        if json_data.get('reservation_time'):
            car.reservation_time = datetime.strptime(json_data['reservation_time'], "%Y-%m-%d %H:%M:%S")
        return car
