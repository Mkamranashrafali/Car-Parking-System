from datetime import datetime, timedelta
import json
import os

class AdminManager:
    """Handles admin operations like rate management and analytics"""
    
    def __init__(self, config_file="admin_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self):
        """Load admin configuration"""
        default_config = {
            'hourly_rate': 50,
            'daily_rate': 500,
            'minimum_charge': 50,
            'car_type_multipliers': {
                'motorcycle': 0.5,
                'sedan': 1.0,
                'suv': 1.5,
                'truck': 2.0
            },
            'admin_credentials': {
                'username': 'admin',
                'password': 'admin123'
            },
            'total_slots': 50
        }
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            else:
                self.save_config(default_config)
                return default_config
        except Exception as e:
            print(f"Error loading config: {e}")
            return default_config
    
    def save_config(self, config=None):
        """Save admin configuration"""
        try:
            config_to_save = config or self.config
            with open(self.config_file, 'w') as f:
                json.dump(config_to_save, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def update_rates(self, hourly_rate=None, daily_rate=None, minimum_charge=None):
        """Update parking rates"""
        if hourly_rate is not None:
            self.config['hourly_rate'] = hourly_rate
        if daily_rate is not None:
            self.config['daily_rate'] = daily_rate
        if minimum_charge is not None:
            self.config['minimum_charge'] = minimum_charge
        return self.save_config()
    
    def update_car_type_multiplier(self, car_type, multiplier):
        """Update pricing multiplier for specific car type"""
        self.config['car_type_multipliers'][car_type] = multiplier
        return self.save_config()
    
    def verify_admin(self, username, password):
        """Verify admin credentials"""
        creds = self.config.get('admin_credentials', {})
        return creds.get('username') == username and creds.get('password') == password
    
    def update_admin_credentials(self, username, password):
        """Update admin credentials"""
        self.config['admin_credentials'] = {
            'username': username,
            'password': password
        }
        return self.save_config()
    
    def get_rate_info(self):
        """Get current rate information"""
        return {
            'hourly_rate': self.config.get('hourly_rate', 50),
            'daily_rate': self.config.get('daily_rate', 500),
            'minimum_charge': self.config.get('minimum_charge', 50),
            'car_type_multipliers': self.config.get('car_type_multipliers', {})
        }
    
    def calculate_fee_with_type(self, vehicle, hourly_rate):
        """Calculate fee considering car type"""
        base_hours = vehicle.get_duration_hours()
        base_fee = base_hours * hourly_rate
        
        car_type = getattr(vehicle, 'car_type', 'sedan')
        multiplier = self.config['car_type_multipliers'].get(car_type, 1.0)
        
        total_fee = base_fee * multiplier
        minimum = self.config['minimum_charge'] * multiplier
        
        return max(total_fee, minimum)


class RevenueAnalytics:
    """Handles revenue tracking and analytics"""
    
    def __init__(self, storage):
        self.storage = storage
    
    def get_revenue_by_period(self, period='daily', date=None):
        """Get revenue for specific period (daily/weekly/monthly)"""
        all_records = self.storage.load()
        
        if date is None:
            date = datetime.now()
        
        filtered_records = []
        
        for vehicle in all_records:
            if not vehicle.check_out:
                continue
            
            if period == 'daily':
                if vehicle.check_out.date() == date.date():
                    filtered_records.append(vehicle)
            
            elif period == 'weekly':
                week_start = date - timedelta(days=date.weekday())
                week_end = week_start + timedelta(days=6)
                if week_start.date() <= vehicle.check_out.date() <= week_end.date():
                    filtered_records.append(vehicle)
            
            elif period == 'monthly':
                if (vehicle.check_out.year == date.year and 
                    vehicle.check_out.month == date.month):
                    filtered_records.append(vehicle)
        
        return filtered_records
    
    def calculate_total_revenue(self, records, fee_calculator):
        """Calculate total revenue from records"""
        total = 0
        for vehicle in records:
            fee_info = fee_calculator.get_breakdown(vehicle)
            total += fee_info['total_cost']
        return total
    
    def get_revenue_summary(self, fee_calculator):
        """Get comprehensive revenue summary"""
        today = datetime.now()
        
        daily_records = self.get_revenue_by_period('daily', today)
        weekly_records = self.get_revenue_by_period('weekly', today)
        monthly_records = self.get_revenue_by_period('monthly', today)
        
        return {
            'daily': {
                'revenue': self.calculate_total_revenue(daily_records, fee_calculator),
                'vehicles': len(daily_records)
            },
            'weekly': {
                'revenue': self.calculate_total_revenue(weekly_records, fee_calculator),
                'vehicles': len(weekly_records)
            },
            'monthly': {
                'revenue': self.calculate_total_revenue(monthly_records, fee_calculator),
                'vehicles': len(monthly_records)
            }
        }
    
    def get_revenue_trend(self, days=7, fee_calculator=None):
        """Get revenue trend for last N days"""
        trend_data = []
        today = datetime.now()
        
        for i in range(days):
            date = today - timedelta(days=i)
            records = self.get_revenue_by_period('daily', date)
            
            revenue = 0
            if fee_calculator:
                revenue = self.calculate_total_revenue(records, fee_calculator)
            
            trend_data.append({
                'date': date.strftime('%Y-%m-%d'),
                'revenue': revenue,
                'vehicles': len(records)
            })
        
        return list(reversed(trend_data))
    
    def get_vehicle_type_stats(self):
        """Get statistics by vehicle type"""
        all_records = self.storage.load()
        
        type_stats = {}
        for vehicle in all_records:
            car_type = getattr(vehicle, 'car_type', 'sedan')
            if car_type not in type_stats:
                type_stats[car_type] = {'count': 0, 'active': 0}
            
            type_stats[car_type]['count'] += 1
            if not vehicle.check_out:
                type_stats[car_type]['active'] += 1
        
        return type_stats
    
    def get_peak_hours(self):
        """Analyze peak parking hours"""
        all_records = self.storage.load()
        hour_stats = {i: 0 for i in range(24)}
        
        for vehicle in all_records:
            hour = vehicle.check_in.hour
            hour_stats[hour] += 1
        
        return hour_stats
    
    def export_revenue_report(self, period='monthly', output_file='revenue_report.csv'):
        """Export detailed revenue report"""
        try:
            records = self.get_revenue_by_period(period)
            
            with open(output_file, 'w') as f:
                f.write("Date,Plate,Owner,CarType,Duration(hrs),Fee,CheckIn,CheckOut\n")
                
                for vehicle in records:
                    duration = vehicle.get_duration_hours()
                    car_type = getattr(vehicle, 'car_type', 'sedan')
                    
                    # Calculate fee (simplified)
                    fee = duration * 50  # Base rate
                    
                    line = f"{vehicle.check_out.strftime('%Y-%m-%d')},{vehicle.registration},{vehicle.owner},{car_type},{duration},{fee},{vehicle.check_in.strftime('%Y-%m-%d %H:%M')},{vehicle.check_out.strftime('%Y-%m-%d %H:%M')}\n"
                    f.write(line)
            
            return True
        except Exception as e:
            print(f"Export failed: {e}")
            return False


class ReservationManager:
    """Handles parking reservations"""
    
    def __init__(self, storage):
        self.storage = storage
        self.reservations_file = "reservations.json"
    
    def create_reservation(self, plate, owner, phone, car_type, reservation_datetime):
        """Create a new reservation"""
        reservations = self.load_reservations()
        
        # Check if plate already has active reservation
        for res in reservations:
            if res['plate'] == plate and res['status'] == 'active':
                return False, "Vehicle already has an active reservation"
        
        reservation = {
            'id': f"RES{len(reservations) + 1:04d}",
            'plate': plate,
            'owner': owner,
            'phone': phone,
            'car_type': car_type,
            'reservation_time': reservation_datetime.strftime('%Y-%m-%d %H:%M:%S'),
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'active'  # active, completed, cancelled
        }
        
        reservations.append(reservation)
        self.save_reservations(reservations)
        
        return True, reservation['id']
    
    def load_reservations(self):
        """Load all reservations"""
        try:
            if os.path.exists(self.reservations_file):
                with open(self.reservations_file, 'r') as f:
                    return json.load(f)
            return []
        except Exception as e:
            print(f"Error loading reservations: {e}")
            return []
    
    def save_reservations(self, reservations):
        """Save reservations to file"""
        try:
            with open(self.reservations_file, 'w') as f:
                json.dump(reservations, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving reservations: {e}")
            return False
    
    def get_active_reservations(self):
        """Get all active reservations"""
        reservations = self.load_reservations()
        return [r for r in reservations if r['status'] == 'active']
    
    def cancel_reservation(self, reservation_id):
        """Cancel a reservation"""
        reservations = self.load_reservations()
        
        for res in reservations:
            if res['id'] == reservation_id:
                res['status'] = 'cancelled'
                self.save_reservations(reservations)
                return True
        
        return False
    
    def complete_reservation(self, reservation_id):
        """Mark reservation as completed"""
        reservations = self.load_reservations()
        
        for res in reservations:
            if res['id'] == reservation_id:
                res['status'] = 'completed'
                self.save_reservations(reservations)
                return True
        
        return False
    
    def find_reservation_by_plate(self, plate):
        """Find active reservation by plate number"""
        reservations = self.get_active_reservations()
        
        for res in reservations:
            if res['plate'] == plate:
                return res
        
        return None
