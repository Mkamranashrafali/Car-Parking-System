from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
from parking_system import ParkingManager
from admin_manager import AdminManager, RevenueAnalytics, ReservationManager
from history_manager import ParkingHistory
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'
CORS(app, supports_credentials=True, resources={r"/api/*": {"origins": "*"}})

# Initialize parking system and admin modules
parking_manager = ParkingManager(total_slots=50)
admin_manager = AdminManager()
revenue_analytics = RevenueAnalytics(parking_manager.db)
reservation_manager = ReservationManager(parking_manager.db)
parking_history = ParkingHistory(history_file="parking_history.json", max_records=1000)

@app.route('/')
def index():
    return render_template('index_new.html')

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    """Get dashboard statistics"""
    try:
        status = parking_manager.get_status()
        
        # Calculate total revenue from parking history (all completed sessions)
        total_revenue = 0
        history = parking_history.get_all_history()
        for record in history:
            if record.get('status') == 'completed' and record.get('fee'):
                total_revenue += record.get('fee', 0)
        
        return jsonify({
            'success': True,
            'data': {
                'total_slots': status['capacity'],
                'occupied_slots': status['occupied'],
                'available_slots': status['available'],
                'utilization': round(status['utilization'], 2),
                'total_vehicles': status['total_cars'],
                'total_revenue': total_revenue,
                'is_full': status['is_full']
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/parking-slots', methods=['GET'])
def get_parking_slots():
    """Get all parking slots with their status"""
    try:
        status = parking_manager.get_status()
        occupied_slots = parking_manager.lot.get_used_slots()
        vehicles = parking_manager.list_all_vehicles()
        
        # Create a mapping of slot number to vehicle info
        slot_vehicle_map = {}
        for vehicle in vehicles:
            slot_vehicle_map[vehicle.spot] = {
                'plate': vehicle.registration,
                'owner': vehicle.owner,
                'phone': vehicle.phone,
                'check_in': vehicle.check_in.strftime("%Y-%m-%d %H:%M:%S")
            }
        
        # Generate slot data
        slots = []
        for i in range(1, status['capacity'] + 1):
            slot_data = {
                'slot_number': i,
                'slot_id': f'PN{str(i).zfill(3)}',
                'is_occupied': i in occupied_slots,
                'vehicle_info': slot_vehicle_map.get(i, None)
            }
            slots.append(slot_data)
        
        return jsonify({
            'success': True,
            'data': slots
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/vehicles', methods=['GET'])
def get_all_vehicles():
    """Get all parked vehicles"""
    try:
        vehicles = parking_manager.list_all_vehicles()
        vehicle_list = []
        
        for vehicle in vehicles:
            vehicle_list.append({
                'registration': vehicle.registration,
                'owner': vehicle.owner,
                'phone': vehicle.phone,
                'slot': vehicle.spot,
                'slot_id': f'PN{str(vehicle.spot).zfill(3)}',
                'check_in': vehicle.check_in.strftime("%Y-%m-%d %H:%M:%S"),
                'duration': parking_manager.time_helper.pretty_duration(vehicle)
            })
        
        return jsonify({
            'success': True,
            'data': vehicle_list
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/park-vehicle', methods=['POST'])
def park_vehicle():
    """Park a new vehicle"""
    try:
        data = request.get_json()
        plate = data.get('plate', '').strip().upper()
        owner = data.get('owner', '').strip()
        phone = data.get('phone', '').strip()
        car_type = data.get('car_type', 'sedan')
        
        if not plate or not owner or not phone:
            return jsonify({
                'success': False,
                'error': 'All fields are required'
            }), 400
        
        # Check if vehicle already parked
        existing = parking_manager.find_car(plate)
        if existing:
            return jsonify({
                'success': False,
                'error': 'Vehicle already parked'
            }), 400
        
        # Check for reservation
        reservation = reservation_manager.find_reservation_by_plate(plate)
        
        # Park the vehicle
        success = parking_manager.park_car(plate, owner, phone, car_type)
        
        if success:
            # Complete reservation if exists
            if reservation:
                reservation_manager.complete_reservation(reservation['id'])
            
            # Find the parked vehicle to get slot info
            vehicle = parking_manager.find_car(plate)
            
            # Add entry to parking history (entry time)
            parking_history.add_record({
                'registration': plate,
                'owner': owner,
                'phone': phone,
                'car_type': car_type,
                'slot': vehicle.spot,
                'check_in': vehicle.check_in.strftime("%Y-%m-%d %H:%M:%S"),
                'check_out': None,
                'duration': None,
                'fee': None,
                'status': 'parked'
            })
            
            return jsonify({
                'success': True,
                'message': 'Vehicle parked successfully',
                'data': {
                    'slot': vehicle.spot,
                    'slot_id': f'PN{str(vehicle.spot).zfill(3)}',
                    'car_type': car_type
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': 'No available slots or parking failed'
            }), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/remove-vehicle', methods=['POST'])
def remove_vehicle():
    """Remove a vehicle and calculate fee"""
    try:
        data = request.get_json()
        plate = data.get('plate', '').strip().upper()
        
        if not plate:
            return jsonify({
                'success': False,
                'error': 'Plate number is required'
            }), 400
        
        # Find the vehicle first
        vehicle = parking_manager.find_car(plate)
        if not vehicle:
            return jsonify({
                'success': False,
                'error': 'Vehicle not found'
            }), 404
        
        # Calculate fee before removing
        fee_info = parking_manager.fee_calc.get_breakdown(vehicle)
        slot_id = f'PN{str(vehicle.spot).zfill(3)}'
        duration = parking_manager.time_helper.pretty_duration(vehicle)
        
        # Store vehicle info before removal
        vehicle_info = {
            'registration': vehicle.registration,
            'owner': vehicle.owner,
            'phone': vehicle.phone,
            'car_type': getattr(vehicle, 'car_type', 'sedan'),
            'slot': vehicle.spot,
            'check_in': vehicle.check_in.strftime("%Y-%m-%d %H:%M:%S"),
            'check_out': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'duration': duration,
            'fee': fee_info['total_cost'],
            'status': 'completed'
        }
        
        # Remove the vehicle
        success = parking_manager.remove_car(plate)
        
        if success:
            # Add completed session to history
            parking_history.add_record(vehicle_info)
            
            return jsonify({
                'success': True,
                'message': 'Vehicle removed successfully',
                'data': {
                    'slot_id': slot_id,
                    'fee_info': fee_info,
                    'duration': duration,
                    'vehicle_info': vehicle_info
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to remove vehicle'
            }), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/search-vehicle', methods=['GET'])
def search_vehicle():
    """Search for a vehicle by plate number"""
    try:
        plate = request.args.get('plate', '').strip().upper()
        
        if not plate:
            return jsonify({
                'success': False,
                'error': 'Plate number is required'
            }), 400
        
        vehicle = parking_manager.find_car(plate)
        
        if vehicle:
            fee_info = parking_manager.fee_calc.get_breakdown(vehicle)
            return jsonify({
                'success': True,
                'data': {
                    'registration': vehicle.registration,
                    'owner': vehicle.owner,
                    'phone': vehicle.phone,
                    'slot': vehicle.spot,
                    'slot_id': f'PN{str(vehicle.spot).zfill(3)}',
                    'check_in': vehicle.check_in.strftime("%Y-%m-%d %H:%M:%S"),
                    'duration': parking_manager.time_helper.pretty_duration(vehicle),
                    'fee_info': fee_info
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Vehicle not found'
            }), 404
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/calculate-fee', methods=['GET'])
def calculate_fee():
    """Calculate parking fee for a vehicle"""
    try:
        plate = request.args.get('plate', '').strip().upper()
        
        if not plate:
            return jsonify({
                'success': False,
                'error': 'Plate number is required'
            }), 400
        
        vehicle = parking_manager.find_car(plate)
        
        if not vehicle:
            return jsonify({
                'success': False,
                'error': 'Vehicle not found'
            }), 404
        
        fee_info = parking_manager.fee_calc.get_breakdown(vehicle)
        
        return jsonify({
            'success': True,
            'data': {
                'plate': vehicle.registration,
                'fee_info': fee_info,
                'duration': parking_manager.time_helper.pretty_duration(vehicle)
            }
        })
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ADMIN ENDPOINTS ====================

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """Admin authentication"""
    try:
        data = request.get_json()
        username = data.get('username', '')
        password = data.get('password', '')
        
        print(f"Login attempt - Username: {username}, Password: {password}")
        print(f"Expected - Username: {admin_manager.config['admin_credentials']['username']}, Password: {admin_manager.config['admin_credentials']['password']}")
        
        if admin_manager.verify_admin(username, password):
            session['admin_logged_in'] = True
            session['admin_username'] = username
            print("Login successful!")
            return jsonify({
                'success': True,
                'message': 'Login successful'
            })
        else:
            print("Login failed - Invalid credentials")
            return jsonify({
                'success': False,
                'error': 'Invalid credentials'
            }), 401
            
    except Exception as e:
        print(f"Login error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    """Admin logout"""
    session.pop('admin_logged_in', None)
    session.pop('admin_username', None)
    return jsonify({'success': True, 'message': 'Logged out'})

@app.route('/api/admin/rates', methods=['GET'])
def get_rates():
    """Get current parking rates"""
    try:
        rates = admin_manager.get_rate_info()
        return jsonify({'success': True, 'data': rates})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/rates', methods=['POST'])
def update_rates():
    """Update parking rates"""
    try:
        data = request.get_json()
        
        success = admin_manager.update_rates(
            hourly_rate=data.get('hourly_rate'),
            daily_rate=data.get('daily_rate'),
            minimum_charge=data.get('minimum_charge')
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Rates updated successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to update rates'
            }), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/multipliers', methods=['POST'])
def update_multipliers():
    """Update car type multipliers"""
    try:
        data = request.get_json()
        
        if 'motorcycle' in data:
            admin_manager.update_car_type_multiplier('motorcycle', float(data['motorcycle']))
        if 'sedan' in data:
            admin_manager.update_car_type_multiplier('sedan', float(data['sedan']))
        if 'suv' in data:
            admin_manager.update_car_type_multiplier('suv', float(data['suv']))
        if 'truck' in data:
            admin_manager.update_car_type_multiplier('truck', float(data['truck']))
        
        return jsonify({
            'success': True,
            'message': 'Multipliers updated successfully'
        })
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/change-password', methods=['POST'])
def change_password():
    """Change admin password"""
    try:
        data = request.get_json()
        current_password = data.get('current_password', '')
        new_username = data.get('new_username', '').strip()
        new_password = data.get('new_password', '')
        
        # Verify current password
        current_username = admin_manager.config['admin_credentials']['username']
        if not admin_manager.verify_admin(current_username, current_password):
            return jsonify({
                'success': False,
                'error': 'Current password is incorrect'
            }), 401
        
        # Update credentials
        username_to_save = new_username if new_username else current_username
        success = admin_manager.update_admin_credentials(username_to_save, new_password)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Credentials updated successfully. Please login again.'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to update credentials'
            }), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/slots/update', methods=['POST'])
def update_slot_capacity():
    """Update total slot capacity"""
    try:
        data = request.get_json()
        new_capacity = data.get('capacity')
        
        if new_capacity and new_capacity > 0:
            admin_manager.config['total_slots'] = new_capacity
            admin_manager.save_config()
            
            return jsonify({
                'success': True,
                'message': f'Capacity updated to {new_capacity}'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Invalid capacity'
            }), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== REVENUE & ANALYTICS ENDPOINTS ====================

@app.route('/api/revenue/summary', methods=['GET'])
def get_revenue_summary():
    """Get revenue summary (daily/weekly/monthly)"""
    try:
        summary = revenue_analytics.get_revenue_summary(parking_manager.fee_calc)
        return jsonify({'success': True, 'data': summary})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/revenue/trend', methods=['GET'])
def get_revenue_trend():
    """Get revenue trend for charts"""
    try:
        days = int(request.args.get('days', 7))
        trend = revenue_analytics.get_revenue_trend(days, parking_manager.fee_calc)
        return jsonify({'success': True, 'data': trend})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/analytics/vehicle-types', methods=['GET'])
def get_vehicle_type_stats():
    """Get statistics by vehicle type"""
    try:
        stats = revenue_analytics.get_vehicle_type_stats()
        return jsonify({'success': True, 'data': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/analytics/peak-hours', methods=['GET'])
def get_peak_hours():
    """Get peak parking hours"""
    try:
        peak_hours = revenue_analytics.get_peak_hours()
        return jsonify({'success': True, 'data': peak_hours})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/reports/export', methods=['GET'])
def export_report():
    """Export revenue report as CSV"""
    try:
        period = request.args.get('period', 'monthly')
        filename = f'revenue_report_{period}_{datetime.now().strftime("%Y%m%d")}.csv'
        
        success = revenue_analytics.export_revenue_report(period, filename)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Report exported to {filename}'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Export failed'
            }), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== RESERVATION ENDPOINTS ====================

@app.route('/api/reservations', methods=['POST'])
def create_reservation():
    """Create a new parking reservation"""
    try:
        data = request.get_json()
        
        plate = data.get('plate', '').strip().upper()
        owner = data.get('owner', '').strip()
        phone = data.get('phone', '').strip()
        car_type = data.get('car_type', 'sedan')
        reservation_datetime_str = data.get('reservation_datetime')
        
        if not all([plate, owner, phone, reservation_datetime_str]):
            return jsonify({
                'success': False,
                'error': 'All fields are required'
            }), 400
        
        reservation_datetime = datetime.strptime(reservation_datetime_str, '%Y-%m-%dT%H:%M')
        
        success, result = reservation_manager.create_reservation(
            plate, owner, phone, car_type, reservation_datetime
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Reservation created successfully',
                'reservation_id': result
            })
        else:
            return jsonify({
                'success': False,
                'error': result
            }), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/reservations', methods=['GET'])
def get_reservations():
    """Get all active reservations"""
    try:
        reservations = reservation_manager.get_active_reservations()
        return jsonify({'success': True, 'data': reservations})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/reservations/<reservation_id>/cancel', methods=['POST'])
def cancel_reservation(reservation_id):
    """Cancel a reservation"""
    try:
        success = reservation_manager.cancel_reservation(reservation_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Reservation cancelled'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Reservation not found'
            }), 404
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_parking_history():
    """Get complete parking history from parking_history.json (max 1000 records, FIFO)"""
    try:
        # Get all history from parking_history.json
        history = parking_history.get_all_history()
        
        # Filter only completed sessions
        completed_history = [h for h in history if h.get('status') == 'completed']
        
        return jsonify({
            'success': True,
            'data': completed_history,
            'total_records': len(completed_history),
            'max_capacity': 1000
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/receipt/<plate>', methods=['GET'])
def get_receipt(plate):
    """Generate receipt for a completed parking session"""
    try:
        plate = plate.strip().upper()
        
        # Search in history for the most recent completed session
        history = parking_history.get_all_history()
        
        # Find most recent completed session for this plate
        receipt_data = None
        for record in history:
            if (record.get('registration', '').upper() == plate and 
                record.get('status') == 'completed' and 
                record.get('fee') is not None):
                receipt_data = record
                break  # Since history is sorted newest first
        
        if not receipt_data:
            return jsonify({
                'success': False,
                'error': f'No completed parking session found for vehicle {plate}'
            }), 404
        
        # Get current rates for receipt details
        rate_info = admin_manager.get_rate_info()
        
        # Create receipt number from timestamp or current time
        timestamp_str = receipt_data.get('timestamp', receipt_data.get('check_out', datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        receipt_number = timestamp_str.replace(' ', '-').replace(':', '').replace('-', '')
        
        # Generate detailed receipt
        receipt = {
            'receipt_number': f"RCP-{receipt_number}",
            'date': receipt_data.get('check_out', datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            'vehicle': {
                'registration': receipt_data.get('registration'),
                'owner': receipt_data.get('owner'),
                'phone': receipt_data.get('phone'),
                'type': receipt_data.get('car_type', 'sedan')
            },
            'parking': {
                'slot': f"PN{str(receipt_data.get('slot', 0)).zfill(3)}",
                'check_in': receipt_data.get('check_in'),
                'check_out': receipt_data.get('check_out'),
                'duration': receipt_data.get('duration')
            },
            'charges': {
                'base_rate': rate_info['hourly_rate'],
                'vehicle_multiplier': rate_info['car_type_multipliers'].get(receipt_data.get('car_type', 'sedan'), 1.0),
                'total_fee': receipt_data.get('fee', 0)
            },
            'status': 'PAID'
        }
        
        return jsonify({
            'success': True,
            'data': receipt
        })
        
    except Exception as e:
        print(f"Receipt generation error: {str(e)}")  # Debug log
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
