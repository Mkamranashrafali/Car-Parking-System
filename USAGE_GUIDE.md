# 🚀 Quick Start Guide - Car Parking Management System

## 📌 How to Use the System

### **For Users (Customers)**

#### 1️⃣ **Park a Vehicle**
1. Click **"Park Vehicle"** in sidebar
2. Fill in the form:
   - Vehicle plate number (e.g., ABC-1234)
   - Owner name
   - Phone number
   - Select car type (Sedan/SUV/Truck/Motorcycle)
3. Click **"Park Vehicle"**
4. You'll receive a slot assignment (e.g., PN001)

#### 2️⃣ **Make a Reservation**
1. Click **"Reservations"** in sidebar
2. Fill in the reservation form:
   - Vehicle details
   - Car type
   - Date & time for parking
3. Click **"Create Reservation"**
4. You'll get a Reservation ID (e.g., RES0001)
5. View/Cancel active reservations below

#### 3️⃣ **View Available Slots**
1. Click **"Parking Slots"**
2. See all 50 slots in grid
   - 🟢 Green = Available
   - 🔴 Red = Occupied
3. Click on occupied slot to see vehicle details
4. Use filters: All / Available / Occupied

#### 4️⃣ **Search for a Vehicle**
1. Use the green search box at top
2. Type plate number (minimum 3 characters)
3. See details including parking duration and fee

#### 5️⃣ **View Parking History**
1. Click **"My History"**
2. See complete table of all past parking sessions
3. View durations and fees paid

---

### **For Admins**

#### 🔐 **Login to Admin Mode**
1. Click **"Admin"** button in sidebar
2. Enter credentials:
   - Username: `admin`
   - Password: `admin123`
3. You're now in Admin Mode!

#### 📊 **View Analytics**
1. Admin Dashboard shows:
   - Daily, Weekly, Monthly revenue
   - Current occupancy percentage
   - Revenue trend chart (last 7 days)
   - Vehicle type distribution
   - Peak hours analysis

#### 💰 **Manage Parking Rates**
1. Click **"Manage Rates"**
2. Update:
   - Hourly rate (₹/hour)
   - Daily rate (₹/day)
   - Minimum charge
3. Click **"Update Rates"**
4. Car type multipliers are pre-configured

#### 🚗 **Manage Vehicles**
1. Click **"Manage Vehicles"**
2. See all currently parked vehicles
3. Click **"Details"** to view full info
4. Click **"Remove"** to check out a vehicle
   - Fee will be automatically calculated
   - Slot will be freed

#### 📋 **Export Reports**
1. Click **"Reports"**
2. Choose report type:
   - **Daily** - Today's data
   - **Weekly** - This week's data
   - **Monthly** - This month's data
3. Click **"Export CSV"**
4. File will be saved in project folder

#### 💵 **Revenue Analytics**
1. Click **"Revenue Analytics"**
2. View detailed breakdowns:
   - Daily revenue & vehicle count
   - Weekly revenue & vehicle count
   - Monthly revenue & vehicle count

---

## 🎯 Key Features

### **Pricing System**
The system automatically calculates fees based on:
- **Duration** (rounded up to nearest hour)
- **Car Type Multiplier:**
  - Motorcycle: 0.5x (half price)
  - Sedan: 1.0x (standard)
  - SUV: 1.5x (1.5 times)
  - Truck: 2.0x (double)
- **Minimum Charge** applies

**Example:**
- SUV parked for 3 hours
- Hourly rate: ₹50
- Fee = 3 × 50 × 1.5 = ₹225

### **Slot Assignment**
- Automatic allocation using Min-Heap
- Always assigns the lowest available slot number
- Efficient O(log n) operation

### **Real-time Updates**
- Dashboard refreshes automatically
- Slot status updates instantly
- Charts update with new data

---

## 🔍 Search & Filter

### **Search Bar** (Top of page)
- Type vehicle plate number
- Works in both User and Admin modes
- Shows complete vehicle details

### **Slot Filters**
- **All:** Show all 50 slots
- **Available:** Only green slots
- **Occupied:** Only red slots

---

## 📱 Mobile Usage

The interface is fully responsive:
- Sidebar collapses on mobile
- Grid adapts to screen size
- Touch-friendly buttons
- Optimized for all devices

---

## ⚙️ Configuration

### **Change Admin Password**
Edit `admin_config.json`:
```json
{
  "admin_credentials": {
    "username": "newadmin",
    "password": "newpassword"
  }
}
```

### **Adjust Parking Rates**
Use the **Manage Rates** page in Admin mode, or edit `admin_config.json`

### **Change Slot Capacity**
Edit `admin_config.json`:
```json
{
  "total_slots": 100
}
```
Then restart the server.

---

## 🐛 Troubleshooting

### **Problem:** Can't park vehicle
- **Solution:** Check if parking lot is full
- **Solution:** Verify plate number not already parked

### **Problem:** Charts not showing
- **Solution:** Ensure you're in Admin mode
- **Solution:** Check if there's data for the period

### **Problem:** Admin login fails
- **Solution:** Use default credentials: admin/admin123
- **Solution:** Check `admin_config.json` for credentials

### **Problem:** Export not working
- **Solution:** Ensure you have write permissions
- **Solution:** Files save in project root directory

---

## 💡 Tips & Tricks

1. **Bulk Operations:**
   - Use the history view to see all transactions
   - Export reports for external analysis

2. **Quick Checkout:**
   - Search vehicle in search bar
   - Click "Remove Vehicle" in details modal

3. **Monitor Performance:**
   - Check peak hours chart
   - Optimize staffing based on busy times

4. **Revenue Tracking:**
   - Compare daily/weekly/monthly trends
   - Identify growth patterns

5. **Reservation Management:**
   - Create reservations for VIP customers
   - Cancel no-shows to free up capacity

---

## 📞 Support

For issues or questions:
1. Check the README.md file
2. Review API endpoints documentation
3. Check browser console for errors
4. Verify Flask server is running

---

## ✅ Checklist for Testing

### User Features:
- [ ] Park a vehicle
- [ ] Create a reservation
- [ ] View parking slots
- [ ] Search for vehicle
- [ ] View history

### Admin Features:
- [ ] Login to admin
- [ ] View analytics dashboard
- [ ] Update parking rates
- [ ] Remove vehicles
- [ ] Export reports

### Charts:
- [ ] Revenue trend displays
- [ ] Vehicle type chart shows data
- [ ] Peak hours chart visible

---

**Enjoy using the Advanced Car Parking Management System! 🚗💨**
