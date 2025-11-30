import json
import os
from datetime import datetime
from car_record import Vehicle

class ParkingHistory:
    """
    Manages parking history with a 1000-record limit.
    Automatically removes oldest records when limit is exceeded (FIFO).
    """
    
    def __init__(self, history_file="parking_history.json", max_records=1000):
        self.history_file = history_file
        self.max_records = max_records
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Create the history file if it doesn't exist"""
        if not os.path.exists(self.history_file):
            with open(self.history_file, 'w') as f:
                json.dump([], f)
    
    def add_record(self, vehicle_data):
        """
        Add a new parking record to history.
        vehicle_data should be a dictionary with parking details.
        Automatically maintains 1000-record limit using FIFO.
        """
        try:
            # Load existing history
            history = self._load_history()
            
            # Add timestamp if not present
            if 'timestamp' not in vehicle_data:
                vehicle_data['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Add new record at the beginning (most recent first)
            history.insert(0, vehicle_data)
            
            # Enforce 1000-record limit (FIFO - remove oldest)
            if len(history) > self.max_records:
                history = history[:self.max_records]  # Keep only newest 1000
            
            # Save updated history
            self._save_history(history)
            return True
            
        except Exception as e:
            print(f"Error adding history record: {str(e)}")
            return False
    
    def get_all_history(self):
        """Get all parking history records"""
        return self._load_history()
    
    def get_recent_history(self, limit=100):
        """Get most recent N history records"""
        history = self._load_history()
        return history[:limit]
    
    def search_history(self, plate=None, owner=None, date=None):
        """
        Search history by plate number, owner name, or date.
        Returns matching records.
        """
        history = self._load_history()
        results = history
        
        if plate:
            plate = plate.upper()
            results = [r for r in results if r.get('registration', '').upper() == plate]
        
        if owner:
            owner = owner.lower()
            results = [r for r in results if owner in r.get('owner', '').lower()]
        
        if date:
            # Date format: YYYY-MM-DD
            results = [r for r in results if r.get('check_in', '').startswith(date) or 
                      r.get('check_out', '').startswith(date)]
        
        return results
    
    def get_history_count(self):
        """Get total number of history records"""
        history = self._load_history()
        return len(history)
    
    def get_statistics(self):
        """Get statistics about parking history"""
        history = self._load_history()
        
        if not history:
            return {
                'total_records': 0,
                'total_revenue': 0,
                'most_frequent_customer': None,
                'average_fee': 0
            }
        
        total_revenue = sum(r.get('fee', 0) for r in history)
        
        # Find most frequent customer
        owner_counts = {}
        for record in history:
            owner = record.get('owner', 'Unknown')
            owner_counts[owner] = owner_counts.get(owner, 0) + 1
        
        most_frequent = max(owner_counts.items(), key=lambda x: x[1]) if owner_counts else (None, 0)
        
        return {
            'total_records': len(history),
            'total_revenue': total_revenue,
            'most_frequent_customer': most_frequent[0] if most_frequent[0] else None,
            'most_frequent_visits': most_frequent[1] if most_frequent[0] else 0,
            'average_fee': round(total_revenue / len(history), 2) if history else 0
        }
    
    def clear_history(self):
        """
        Clear all history records.
        WARNING: This is a destructive operation and should be restricted to admins.
        """
        try:
            self._save_history([])
            return True
        except Exception as e:
            print(f"Error clearing history: {str(e)}")
            return False
    
    def export_history_csv(self, output_file="parking_history_export.csv"):
        """Export history to CSV file"""
        try:
            history = self._load_history()
            
            with open(output_file, 'w', encoding='utf-8') as f:
                # Write header
                f.write("Registration,Owner,Phone,Car Type,Slot,Check In,Check Out,Duration,Fee,Timestamp\n")
                
                # Write records
                for record in history:
                    line = f"{record.get('registration', '')},{record.get('owner', '')}," \
                           f"{record.get('phone', '')},{record.get('car_type', 'sedan')}," \
                           f"{record.get('slot', '')},{record.get('check_in', '')}," \
                           f"{record.get('check_out', '')},{record.get('duration', '')}," \
                           f"{record.get('fee', 0)},{record.get('timestamp', '')}\n"
                    f.write(line)
            
            return output_file
        except Exception as e:
            print(f"Error exporting history: {str(e)}")
            return None
    
    def _load_history(self):
        """Internal method to load history from file"""
        try:
            with open(self.history_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading history: {str(e)}")
            return []
    
    def _save_history(self, history_list):
        """Internal method to save history to file"""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(history_list, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving history: {str(e)}")
            return False
