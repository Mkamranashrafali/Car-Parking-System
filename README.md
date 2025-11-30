# 🚗 Advanced Car Parking Management System

A comprehensive parking management system with **AVL Tree** data structure, featuring separate User and Admin interfaces with real-time analytics and revenue tracking.

## 🎯 Features Overview

### **User Side Features** ✅

#### 1. **Home / Dashboard**
- Real-time available slots count
- Current occupancy statistics
- Today's revenue display
- Quick access to all features

#### 2. **Parking Slot Booking / Reservation**
- View all 50 parking slots in grid format
- Color-coded status indicators (🟢 Available / 🔴 Occupied)
- Filter slots by status (All/Available/Occupied)
- Click on occupied slots to see vehicle details
- Slot IDs: PN001, PN002, ... PN050

#### 3. **Vehicle Entry Form**
- Registration Plate Number
- Owner Name
- Phone Number
- **Car Type Selection** (Sedan, SUV, Truck, Motorcycle)
- Automatic slot assignment
- Instant confirmation with assigned slot

#### 4. **Advance Reservations**
- Book parking slots for future date/time
- Reservation ID generation
- View all active reservations
- Cancel reservations
- Auto-complete reservation when vehicle arrives

#### 5. **Vehicle Exit & Fee Calculation**
- Search vehicle by plate number
- View parking duration
- **Dynamic fee calculation based on:**
  - Hourly rate
  - Car type multiplier
  - Minimum charge
- Automatic slot release

#### 6. **Parking History View**
- Complete history table with:
  - Plate number, Owner, Car type
  - Slot number, Check-in/out times
  - Duration and fees paid
- Sortable and searchable

---

### **Admin Side Features** 🔐

#### 1. **Admin Dashboard**
- **Revenue Cards:**
  - Daily revenue & vehicle count
  - Weekly revenue & vehicle count
  - Monthly revenue & vehicle count
  - Current occupancy percentage

#### 2. **Analytics & Charts** 📊
- **Revenue Trend Chart** (Last 7 days line chart)
- **Vehicle Type Distribution** (Doughnut chart)
- **Peak Hours Analysis** (Bar chart showing busiest hours)

#### 3. **Manage Slots**
- View total slot capacity
- Monitor occupied/free slots in real-time
- Slot utilization percentage
- (Capacity adjustable through admin config)

#### 4. **Manage Parking Rates**
- Update hourly rate (₹/hour)
- Update daily rate (₹/day)
- Set minimum charge
- **Car Type Pricing Multipliers:**
  - Motorcycle: 0.5x
  - Sedan: 1.0x
  - SUV: 1.5x
  - Truck: 2.0x

#### 5. **Track Vehicles (Entry/Exit Logs)**
- Real-time list of all parked vehicles
- View complete vehicle details
- Force remove vehicles
- Search by plate number

#### 6. **Revenue History**
- Daily/Weekly/Monthly breakdowns
- Vehicle type statistics
- Revenue summaries
- Historical trends

#### 7. **Reports Export** 📋
- **Export to CSV:**
  - Daily reports
  - Weekly reports
  - Monthly reports
- Includes: Plate, Owner, Type, Duration, Fee, Timestamps

---

### **Extra Features** 🌟

#### 1. **Search Functionality**
- Search vehicles by plate number
- Real-time search in top bar
- Quick access to vehicle details

#### 2. **Charts & Graphs**
- Revenue trend visualization (Chart.js)
- Vehicle type distribution
- Peak hour analysis
- Interactive and responsive charts

#### 3. **Responsive & Mobile-Friendly UI**
- Works on desktop, tablet, and mobile
- Adaptive grid layouts
- Touch-friendly buttons
- Collapsible sidebar on mobile
- Modern, clean design

#### 4. **Additional Features**
- **Mode Toggle:** Switch between User and Admin modes
- **Admin Authentication:** Secure login (default: admin/admin123)
- **Session Management:** Persistent admin sessions
- **Real-time Updates:** Auto-refresh data
- **Alert Notifications:** Success/error messages
- **Modal Popups:** Detailed vehicle information
- **Loading Indicators:** Smooth user experience
- **Data Persistence:** JSON file storage

---

## 🛠️ Technical Stack

### Backend
- **Python 3.x**
- **Flask** - Web framework
- **Flask-CORS** - Cross-origin support
- **AVL Tree** - Self-balancing BST for vehicle management
- **Min-Heap** - Slot allocation optimization

### Frontend
- **HTML5 & CSS3**
- **Vanilla JavaScript** (No frameworks)
- **Chart.js** - Data visualization
- **Responsive Grid Layout**
- **CSS Animations & Transitions**

### Data Structures
- **AVL Tree:** O(log n) vehicle search, insertion, deletion
- **Min-Heap:** O(log n) optimal slot assignment
- **Hash Set:** O(1) occupied slot tracking

---

## 📁 Project Structure

```
CarParkingSystem/
├── app.py                      # Flask application & API routes
├── parking_system.py           # Core parking management logic
├── admin_manager.py            # Admin features & analytics
├── car_record.py               # Vehicle class with car_type
├── avl_tree.py                 # AVL Tree implementation
├── parking_slots.py            # Slot management with heap
├── time_fee.py                 # Fee calculation
├── file_manager.py             # JSON storage
├── input_validator.py          # Input validation
├── utilities.py                # Helper functions
├── cli_menu.py                 # CLI interface (legacy)
├── main.py                     # CLI entry point (legacy)
├── templates/
│   ├── index_new.html          # Main web interface
│   └── index.html              # Original interface
├── static/
│   └── app.js                  # Frontend JavaScript
├── parking_data.json           # Vehicle records
├── reservations.json           # Reservation data
└── admin_config.json           # Admin settings & rates
```

---

## 🚀 How to Run

### 1. Install Dependencies
```bash
pip install flask flask-cors
```

### 2. Start the Server
```bash
python app.py
```

### 3. Access the Application
- **URL:** http://localhost:5000
- **User Mode:** Default view
- **Admin Mode:** Click "Admin" → Login with `admin/admin123`

---

## 💡 API Endpoints

### Public Endpoints
- `GET /api/dashboard` - Dashboard statistics
- `GET /api/parking-slots` - All slots with status
- `POST /api/park-vehicle` - Park a new vehicle
- `POST /api/remove-vehicle` - Remove vehicle & calculate fee
- `GET /api/search-vehicle` - Search by plate
- `GET /api/vehicles` - List all parked vehicles
- `GET /api/history` - Parking history
- `POST /api/reservations` - Create reservation
- `GET /api/reservations` - Get active reservations
- `POST /api/reservations/:id/cancel` - Cancel reservation

### Admin Endpoints (Requires Authentication)
- `POST /api/admin/login` - Admin login
- `POST /api/admin/logout` - Admin logout
- `GET /api/admin/rates` - Get current rates
- `POST /api/admin/rates` - Update rates
- `POST /api/admin/slots/update` - Update capacity
- `GET /api/revenue/summary` - Revenue breakdown
- `GET /api/revenue/trend` - Revenue trend data
- `GET /api/analytics/vehicle-types` - Type statistics
- `GET /api/analytics/peak-hours` - Peak hour data
- `GET /api/reports/export` - Export CSV report

---

## 🎨 UI Features

### Color Scheme
- **Primary:** #3498db (Blue)
- **Success:** #27ae60 (Green)
- **Danger:** #e74c3c (Red)
- **Warning:** #f39c12 (Orange)
- **Dark:** #2c3e50 (Sidebar)
- **Light:** #f5f6fa (Background)

### Responsive Breakpoints
- **Desktop:** > 768px
- **Tablet/Mobile:** ≤ 768px

### Animations
- Smooth page transitions
- Hover effects on cards
- Slide-in modals
- Loading spinners
- Alert notifications

---

## 📊 Pricing Logic

### Base Calculation
```
Fee = Duration (hours) × Hourly Rate × Car Type Multiplier
Final Fee = max(Calculated Fee, Minimum Charge × Multiplier)
```

### Example
- **Car Type:** SUV (1.5x multiplier)
- **Duration:** 3 hours
- **Hourly Rate:** ₹50
- **Calculation:** 3 × 50 × 1.5 = ₹225

---

## 🔒 Security Features

- Admin authentication required for sensitive operations
- Session-based access control
- Input validation on all forms
- SQL injection prevention (JSON storage)
- XSS protection

---

## 📈 Future Enhancements

- [ ] Payment gateway integration
- [ ] Email/SMS notifications
- [ ] Parking ticket generation (PDF)
- [ ] Multi-level parking support
- [ ] Camera integration for plate recognition
- [ ] Mobile app (React Native)
- [ ] Database migration (SQLite/PostgreSQL)

---

## 👨‍💻 Developer Information

**Default Admin Credentials:**
- Username: `admin`
- Password: `admin123`

**Change in:** `admin_config.json`

---

## 📝 License

This project is created for educational purposes as part of DSA Lab coursework.

---

## 🎓 Data Structures Used

1. **AVL Tree** - Balanced BST for vehicle records
2. **Min-Heap** - Optimal slot allocation
3. **Hash Set** - Fast occupied slot lookup
4. **Arrays** - Slot capacity management
5. **JSON** - Persistent storage

---

## ✅ All Requirements Implemented

### User Side ✓
- [x] Home/Dashboard with available slots
- [x] Parking slot booking/reservation
- [x] Vehicle entry form (Plate, Type)
- [x] Vehicle exit & fee calculation
- [x] Booking/Parking history view

### Admin Side ✓
- [x] Admin dashboard (slots, revenue)
- [x] Manage slots
- [x] Manage parking rates
- [x] Track vehicles (logs)
- [x] Revenue history (D/W/M)
- [x] Reports export (CSV)

### Extra Features ✓
- [x] Search vehicles by plate
- [x] Charts/Graphs (revenue trends)
- [x] Responsive/Mobile-friendly UI
- [x] Real-time analytics
- [x] Advanced reservations
- [x] Car type-based pricing

---

**Status:** ✅ All features fully implemented and tested!
