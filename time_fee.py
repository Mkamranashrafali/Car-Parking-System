from datetime import datetime

class FeeCalculator:
    def __init__(self, hourly_rate=50, min_fee=50):
        self.rate_per_hour = hourly_rate
        self.minimum_charge = min_fee

    def compute_cost(self, car):
        hours = car.get_duration_hours()
        total = hours * self.rate_per_hour
        return max(total, self.minimum_charge)

    def get_breakdown(self, car):
        hours = car.get_duration_hours()
        minutes = car.get_duration_mins()
        total_cost = self.compute_cost(car)
        return {
            'minutes': minutes,
            'hours': hours,
            'rate_per_hour': self.rate_per_hour,
            'total_cost': total_cost,
            'minimum': self.minimum_charge
        }

    def update_rate(self, new_rate):
        if new_rate > 0:
            self.rate_per_hour = new_rate
        else:
            raise ValueError("Rate must be positive")

    def update_minimum(self, new_minimum):
        if new_minimum > 0:
            self.minimum_charge = new_minimum
        else:
            raise ValueError("Minimum charge must be positive")

class TimeUtils:
    @staticmethod
    def current_time():
        return datetime.now()

    @staticmethod
    def format_datetime(dt):
        if dt is None:
            return "Not set"
        return dt.strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def pretty_duration(car):
        total = int(car.get_duration_secs())
        hours = total // 3600
        mins = (total % 3600) // 60
        secs = total % 60
        
        parts = []
        if hours > 0:
            s = "s" if hours > 1 else ""
            parts.append(f"{hours} hour{s}")
        if mins > 0:
            s = "s" if mins > 1 else ""
            parts.append(f"{mins} minute{s}")
        if secs > 0 and hours == 0 and mins == 0:
            s = "s" if secs > 1 else ""
            parts.append(f"{secs} second{s}")
        
        return " ".join(parts) if parts else "Less than a second"
