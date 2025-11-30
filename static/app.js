// API Base URL
const API_URL = 'http://localhost:5000/api';

// Global state
let currentMode = 'user';
let isAdminLoggedIn = false;
let revenueTrendChart = null;
let vehicleTypeChart = null;
let peakHoursChart = null;

// Mode Switching
function switchMode(mode) {
    if (mode === 'admin' && !isAdminLoggedIn) {
        document.getElementById('adminLoginModal').classList.add('active');
        return;
    }

    // Auto-logout when leaving admin mode
    if (currentMode === 'admin' && mode === 'user' && isAdminLoggedIn) {
        adminLogout();
        return;
    }

    currentMode = mode;
    document.querySelectorAll('.mode-btn').forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');

    // Update sidebar header
    document.getElementById('modeLabel').textContent = mode === 'user' ? 'User Mode' : 'Admin Mode';
    document.getElementById('profileIcon').textContent = mode === 'user' ? 'U' : 'A';

    // Show/hide appropriate menu
    if (mode === 'user') {
        document.getElementById('userMenu').style.display = 'block';
        document.getElementById('adminMenu').style.display = 'none';
        navigateTo('dashboard');
    } else {
        document.getElementById('userMenu').style.display = 'none';
        document.getElementById('adminMenu').style.display = 'block';
        navigateTo('admin-dashboard');
    }
}

// Admin Login
document.addEventListener('DOMContentLoaded', function() {
    const adminLoginForm = document.getElementById('adminLoginForm');
    if (adminLoginForm) {
        adminLoginForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const username = document.getElementById('adminUsername').value;
            const password = document.getElementById('adminPassword').value;
            
            try {
                const response = await fetch(`${API_URL}/admin/login`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    credentials: 'include',
                    body: JSON.stringify({ username, password })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    isAdminLoggedIn = true;
                    closeAdminModal();
                    showAlert('Login successful!', 'success');
                    
                    // Switch to admin mode
                    currentMode = 'admin';
                    document.getElementById('modeLabel').textContent = 'Admin Mode';
                    document.getElementById('profileIcon').textContent = 'A';
                    document.getElementById('userMenu').style.display = 'none';
                    document.getElementById('adminMenu').style.display = 'block';
                    
                    // Update mode buttons
                    document.querySelectorAll('.mode-btn').forEach(btn => btn.classList.remove('active'));
                    document.querySelectorAll('.mode-btn')[1].classList.add('active');
                    
                    navigateTo('admin-dashboard');
                } else {
                    showAlert(result.error || 'Login failed', 'error');
                }
            } catch (error) {
                console.error('Login error:', error);
                showAlert('Login failed', 'error');
            }
        });
    }
});

function closeAdminModal() {
    document.getElementById('adminLoginModal').classList.remove('active');
}

// Admin Logout
function adminLogout() {
    if (confirm('Are you sure you want to logout from admin mode?')) {
        // Clear admin session
        isAdminLoggedIn = false;
        
        // Call backend logout endpoint
        fetch(`${API_URL}/admin/logout`, {
            method: 'POST',
            credentials: 'include'
        }).catch(err => console.error('Logout error:', err));
        
        // Switch to user mode
        currentMode = 'user';
        document.getElementById('modeLabel').textContent = 'User Mode';
        document.getElementById('profileIcon').textContent = 'U';
        document.getElementById('userMenu').style.display = 'block';
        document.getElementById('adminMenu').style.display = 'none';
        
        // Update mode buttons
        document.querySelectorAll('.mode-btn').forEach(btn => btn.classList.remove('active'));
        document.querySelectorAll('.mode-btn')[0].classList.add('active');
        
        // Navigate to user dashboard
        navigateTo('dashboard');
        
        showAlert('Logged out successfully', 'success');
    }
}

// Navigation
document.addEventListener('DOMContentLoaded', function() {
    // Setup navigation for both menus
    setupNavigation('userMenu');
    setupNavigation('adminMenu');
});

function setupNavigation(menuId) {
    const menu = document.getElementById(menuId);
    if (!menu) return;
    
    menu.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function() {
            const page = this.getAttribute('data-page');
            navigateTo(page, menuId);
        });
    });
}

function navigateTo(page, menuId = null) {
    // Update active nav in current menu
    const activeMenu = menuId || (currentMode === 'user' ? 'userMenu' : 'adminMenu');
    document.querySelectorAll(`#${activeMenu} .nav-link`).forEach(l => l.classList.remove('active'));
    const activeLink = document.querySelector(`#${activeMenu} .nav-link[data-page="${page}"]`);
    if (activeLink) activeLink.classList.add('active');
    
    // Show page
    document.querySelectorAll('.page-section').forEach(p => p.classList.remove('active'));
    const pageElement = document.getElementById(page);
    if (pageElement) pageElement.classList.add('active');
    
    // Load page data
    loadPageData(page);
}

function loadPageData(page) {
    switch(page) {
        case 'dashboard':
            loadDashboard();
            break;
        case 'parking-slots':
            loadParkingSlots();
            break;
        case 'my-history':
            loadHistory();
            break;
        case 'reservations':
            loadReservations();
            break;
        case 'admin-dashboard':
            loadAdminDashboard();
            break;
        case 'manage-vehicles':
            loadVehicles();
            break;
        case 'manage-rates':
            loadRates();
            break;
        case 'revenue':
            loadRevenueSummary();
            break;
    }
}

// Search functionality
document.getElementById('searchInput').addEventListener('input', function(e) {
    const query = e.target.value.toLowerCase();
    if (query.length > 2) {
        searchVehicle(query);
    }
});

// Show Alert
function showAlert(message, type = 'success') {
    const alertContainer = document.getElementById('alertContainer');
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} show`;
    alert.textContent = message;
    alertContainer.innerHTML = '';
    alertContainer.appendChild(alert);
    
    setTimeout(() => {
        alert.classList.remove('show');
        setTimeout(() => alert.remove(), 300);
    }, 5000);
}

// Load Dashboard
async function loadDashboard() {
    try {
        const response = await fetch(`${API_URL}/dashboard`);
        const result = await response.json();
        
        if (result.success) {
            const data = result.data;
            document.getElementById('totalSlots').textContent = data.total_slots;
            document.getElementById('occupiedSlots').textContent = data.occupied_slots;
            document.getElementById('availableSlots').textContent = data.available_slots;
            
            // Display total revenue from dashboard (includes all completed sessions)
            document.getElementById('todayRevenue').textContent = '₹' + data.total_revenue;
        }
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// Load Parking Slots
async function loadParkingSlots() {
    const grid = document.getElementById('parkingGrid');
    const loading = document.getElementById('slotsLoading');
    
    loading.classList.add('show');
    grid.innerHTML = '';
    
    try {
        const response = await fetch(`${API_URL}/parking-slots`);
        const result = await response.json();
        
        if (result.success) {
            result.data.forEach(slot => {
                const slotCard = createSlotCard(slot);
                grid.appendChild(slotCard);
            });
        }
    } catch (error) {
        console.error('Error loading slots:', error);
        showAlert('Failed to load parking slots', 'error');
    } finally {
        loading.classList.remove('show');
    }
}

// Create Slot Card
function createSlotCard(slot) {
    const div = document.createElement('div');
    div.className = `parking-slot ${slot.is_occupied ? 'occupied' : 'available'}`;
    div.setAttribute('data-status', slot.is_occupied ? 'occupied' : 'available');
    
    div.innerHTML = `
        <div class="slot-status ${slot.is_occupied ? 'occupied' : 'available'}"></div>
        <div class="slot-number">${slot.slot_id}</div>
        <div class="slot-label">${slot.is_occupied ? 'Occupied' : 'Available'}</div>
        ${slot.vehicle_info ? `
            <div class="slot-info">
                ${slot.vehicle_info.plate}<br>
                ${slot.vehicle_info.owner}
            </div>
        ` : ''}
    `;
    
    if (slot.vehicle_info) {
        div.style.cursor = 'pointer';
        div.addEventListener('click', () => showVehicleDetails(slot.vehicle_info.plate));
    }
    
    return div;
}

// Filter Slots
document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', function() {
        document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
        this.classList.add('active');
        
        const filter = this.getAttribute('data-filter');
        document.querySelectorAll('.parking-slot').forEach(slot => {
            if (filter === 'all') {
                slot.style.display = 'block';
            } else {
                const status = slot.getAttribute('data-status');
                slot.style.display = status === filter ? 'block' : 'none';
            }
        });
    });
});

// Add Vehicle Form
document.getElementById('addVehicleForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const plate = document.getElementById('vehiclePlate').value.trim().toUpperCase();
    const owner = document.getElementById('ownerName').value.trim();
    const phone = document.getElementById('ownerPhone').value.trim();
    const car_type = document.getElementById('carType').value;
    
    try {
        const response = await fetch(`${API_URL}/park-vehicle`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ plate, owner, phone, car_type })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(`Vehicle parked successfully in slot ${result.data.slot_id}`, 'success');
            this.reset();
            loadDashboard();
        } else {
            showAlert(result.error || 'Failed to park vehicle', 'error');
        }
    } catch (error) {
        console.error('Error parking vehicle:', error);
        showAlert('Failed to park vehicle', 'error');
    }
});

// Reservation Form
document.getElementById('reservationForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const plate = document.getElementById('resPlate').value.trim().toUpperCase();
    const owner = document.getElementById('resOwner').value.trim();
    const phone = document.getElementById('resPhone').value.trim();
    const car_type = document.getElementById('resCarType').value;
    const reservation_datetime = document.getElementById('resDateTime').value;
    
    try {
        const response = await fetch(`${API_URL}/reservations`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ plate, owner, phone, car_type, reservation_datetime })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(`Reservation created: ${result.reservation_id}`, 'success');
            this.reset();
            loadReservations();
        } else {
            showAlert(result.error || 'Failed to create reservation', 'error');
        }
    } catch (error) {
        console.error('Error creating reservation:', error);
        showAlert('Failed to create reservation', 'error');
    }
});

// Load Reservations
async function loadReservations() {
    const container = document.getElementById('reservationsList');
    container.innerHTML = '<div class="loading show"><div class="spinner"></div><p>Loading...</p></div>';
    
    try {
        const response = await fetch(`${API_URL}/reservations`);
        const result = await response.json();
        
        if (result.success) {
            container.innerHTML = '';
            
            if (result.data.length === 0) {
                container.innerHTML = '<p style="text-align: center; padding: 20px; color: #95a5a6;">No active reservations</p>';
            } else {
                result.data.forEach(res => {
                    const card = document.createElement('div');
                    card.className = 'reservation-card';
                    card.innerHTML = `
                        <h4>Reservation ID: ${res.id}</h4>
                        <p><strong>Plate:</strong> ${res.plate}</p>
                        <p><strong>Owner:</strong> ${res.owner}</p>
                        <p><strong>Phone:</strong> ${res.phone}</p>
                        <p><strong>Car Type:</strong> ${res.car_type}</p>
                        <p><strong>Reserved For:</strong> ${new Date(res.reservation_time).toLocaleString()}</p>
                        <button class="btn btn-danger" onclick="cancelReservation('${res.id}')">Cancel</button>
                    `;
                    container.appendChild(card);
                });
            }
        }
    } catch (error) {
        console.error('Error loading reservations:', error);
        container.innerHTML = '<p style="text-align: center; padding: 20px; color: #e74c3c;">Failed to load reservations</p>';
    }
}

async function cancelReservation(resId) {
    if (!confirm('Are you sure you want to cancel this reservation?')) return;
    
    try {
        const response = await fetch(`${API_URL}/reservations/${resId}/cancel`, {
            method: 'POST'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert('Reservation cancelled', 'success');
            loadReservations();
        } else {
            showAlert(result.error || 'Failed to cancel reservation', 'error');
        }
    } catch (error) {
        console.error('Error cancelling reservation:', error);
        showAlert('Failed to cancel reservation', 'error');
    }
}

// Load History
async function loadHistory() {
    const loading = document.getElementById('historyLoading');
    const tbody = document.getElementById('historyTableBody');
    
    loading.classList.add('show');
    tbody.innerHTML = '';
    
    try {
        const response = await fetch(`${API_URL}/history`);
        const result = await response.json();
        
        if (result.success) {
            if (result.data.length === 0) {
                tbody.innerHTML = '<tr><td colspan="8" style="text-align: center;">No parking history</td></tr>';
            } else {
                result.data.forEach(record => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${record.registration}</td>
                        <td>${record.owner}</td>
                        <td>${record.car_type}</td>
                        <td>PN${String(record.slot).padStart(3, '0')}</td>
                        <td>${new Date(record.check_in).toLocaleString()}</td>
                        <td>${new Date(record.check_out).toLocaleString()}</td>
                        <td>${record.duration}</td>
                        <td>₹${record.fee}</td>
                    `;
                    tbody.appendChild(row);
                });
            }
        }
    } catch (error) {
        console.error('Error loading history:', error);
        tbody.innerHTML = '<tr><td colspan="8" style="text-align: center; color: #e74c3c;">Failed to load history</td></tr>';
    } finally {
        loading.classList.remove('show');
    }
}

// Load Vehicles
async function loadVehicles() {
    const list = document.getElementById('vehicleList');
    const loading = document.getElementById('vehiclesLoading');
    
    loading.classList.add('show');
    list.innerHTML = '';
    
    try {
        const response = await fetch(`${API_URL}/vehicles`);
        const result = await response.json();
        
        if (result.success) {
            if (result.data.length === 0) {
                list.innerHTML = '<div style="text-align: center; padding: 40px; color: #95a5a6;">No vehicles currently parked</div>';
            } else {
                result.data.forEach(vehicle => {
                    const item = createVehicleItem(vehicle);
                    list.appendChild(item);
                });
            }
        }
    } catch (error) {
        console.error('Error loading vehicles:', error);
        showAlert('Failed to load vehicles', 'error');
    } finally {
        loading.classList.remove('show');
    }
}

// Create Vehicle Item
function createVehicleItem(vehicle) {
    const div = document.createElement('div');
    div.className = 'vehicle-item';
    
    div.innerHTML = `
        <div class="vehicle-details">
            <h4>${vehicle.registration}</h4>
            <p>Owner: ${vehicle.owner} | Phone: ${vehicle.phone}</p>
            <p>Type: ${vehicle.car_type || 'sedan'} | Slot: ${vehicle.slot_id} | Duration: ${vehicle.duration}</p>
        </div>
        <div class="vehicle-actions">
            <button class="btn btn-primary action-btn" onclick="showVehicleDetails('${vehicle.registration}')">Details</button>
            <button class="btn btn-danger action-btn" onclick="removeVehicle('${vehicle.registration}')">Remove</button>
        </div>
    `;
    
    return div;
}

// Show Vehicle Details
async function showVehicleDetails(plate) {
    try {
        const response = await fetch(`${API_URL}/search-vehicle?plate=${plate}`);
        const result = await response.json();
        
        if (result.success) {
            const vehicle = result.data;
            const content = document.getElementById('vehicleModalContent');
            
            content.innerHTML = `
                <div class="form-group">
                    <strong>Registration:</strong> ${vehicle.registration}
                </div>
                <div class="form-group">
                    <strong>Owner:</strong> ${vehicle.owner}
                </div>
                <div class="form-group">
                    <strong>Phone:</strong> ${vehicle.phone}
                </div>
                <div class="form-group">
                    <strong>Car Type:</strong> ${vehicle.car_type || 'sedan'}
                </div>
                <div class="form-group">
                    <strong>Slot:</strong> ${vehicle.slot_id}
                </div>
                <div class="form-group">
                    <strong>Check-in:</strong> ${vehicle.check_in}
                </div>
                <div class="form-group">
                    <strong>Duration:</strong> ${vehicle.duration}
                </div>
                <div class="form-group">
                    <strong>Parking Fee:</strong> ₹${vehicle.fee_info.total_cost} (${vehicle.fee_info.hours} hours @ ₹${vehicle.fee_info.rate_per_hour}/hour)
                </div>
                <button class="btn btn-danger btn-block" onclick="removeVehicle('${vehicle.registration}')">Remove Vehicle</button>
            `;
            
            document.getElementById('vehicleModal').classList.add('active');
        }
    } catch (error) {
        console.error('Error fetching vehicle details:', error);
        showAlert('Failed to load vehicle details', 'error');
    }
}

// Remove Vehicle
async function removeVehicle(plate) {
    if (!confirm(`Are you sure you want to remove vehicle ${plate}?`)) return;
    
    try {
        const response = await fetch(`${API_URL}/remove-vehicle`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ plate })
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Fetch and display receipt
            await showReceipt(plate);
            
            // Update UI
            closeModal();
            loadDashboard();
            loadVehicles();
            loadParkingSlots();
            
            // Auto-download receipt after 1 second
            setTimeout(() => {
                downloadReceipt();
            }, 1000);
        } else {
            showAlert(result.error || 'Failed to remove vehicle', 'error');
        }
    } catch (error) {
        console.error('Error removing vehicle:', error);
        showAlert('Failed to remove vehicle', 'error');
    }
}

// Search Vehicle
async function searchVehicle(query) {
    try {
        const response = await fetch(`${API_URL}/search-vehicle?plate=${query}`);
        const result = await response.json();
        
        if (result.success) {
            showVehicleDetails(query);
        }
    } catch (error) {
        console.log('Vehicle not found or search failed');
    }
}

// Close Modal
function closeModal() {
    document.getElementById('vehicleModal').classList.remove('active');
}

// Receipt Modal Functions
let currentReceiptData = null;

async function showReceipt(plate) {
    try {
        const response = await fetch(`${API_URL}/receipt/${plate}`);
        const result = await response.json();
        
        if (result.success) {
            currentReceiptData = result.data;
            displayReceipt(currentReceiptData);
            document.getElementById('receiptModal').classList.add('active');
        } else {
            showAlert('Failed to generate receipt', 'error');
        }
    } catch (error) {
        console.error('Error fetching receipt:', error);
        showAlert('Failed to generate receipt', 'error');
    }
}

function displayReceipt(receipt) {
    const content = document.getElementById('receiptContent');
    
    content.innerHTML = `
        <div class="receipt-header">
            <h2>🅿️ PARKING RECEIPT</h2>
            <p>Receipt #: ${receipt.receipt_number}</p>
            <p>Date: ${new Date(receipt.date).toLocaleString()}</p>
        </div>
        
        <div class="receipt-section">
            <h3>VEHICLE INFORMATION</h3>
            <div class="receipt-row">
                <span class="label">Registration:</span>
                <span class="value">${receipt.vehicle.registration}</span>
            </div>
            <div class="receipt-row">
                <span class="label">Owner:</span>
                <span class="value">${receipt.vehicle.owner}</span>
            </div>
            <div class="receipt-row">
                <span class="label">Phone:</span>
                <span class="value">${receipt.vehicle.phone}</span>
            </div>
            <div class="receipt-row">
                <span class="label">Vehicle Type:</span>
                <span class="value">${receipt.vehicle.type.toUpperCase()}</span>
            </div>
        </div>
        
        <div class="receipt-section">
            <h3>PARKING DETAILS</h3>
            <div class="receipt-row">
                <span class="label">Slot:</span>
                <span class="value">${receipt.parking.slot}</span>
            </div>
            <div class="receipt-row">
                <span class="label">Check-In:</span>
                <span class="value">${new Date(receipt.parking.check_in).toLocaleString()}</span>
            </div>
            <div class="receipt-row">
                <span class="label">Check-Out:</span>
                <span class="value">${new Date(receipt.parking.check_out).toLocaleString()}</span>
            </div>
            <div class="receipt-row">
                <span class="label">Duration:</span>
                <span class="value">${receipt.parking.duration}</span>
            </div>
        </div>
        
        <div class="receipt-section">
            <h3>CHARGES</h3>
            <div class="receipt-row">
                <span class="label">Base Rate:</span>
                <span class="value">₹${receipt.charges.base_rate}/hour</span>
            </div>
            <div class="receipt-row">
                <span class="label">Vehicle Multiplier:</span>
                <span class="value">${receipt.charges.vehicle_multiplier}x</span>
            </div>
        </div>
        
        <div class="receipt-total">
            <div class="receipt-row">
                <span class="label">TOTAL AMOUNT:</span>
                <span class="value">₹${receipt.charges.total_fee}</span>
            </div>
            <div class="receipt-row">
                <span class="label">Status:</span>
                <span class="value" style="color: #27ae60;">${receipt.status}</span>
            </div>
        </div>
        
        <div class="receipt-footer">
            <p>Thank you for using our parking facility!</p>
            <p>This is a computer-generated receipt.</p>
        </div>
    `;
}

function closeReceiptModal() {
    document.getElementById('receiptModal').classList.remove('active');
    currentReceiptData = null;
}

function printReceipt() {
    window.print();
}

function downloadReceipt() {
    if (!currentReceiptData) return;
    
    // Create text content
    const receipt = currentReceiptData;
    const textContent = `
========================================
      🅿️ PARKING RECEIPT
========================================
Receipt #: ${receipt.receipt_number}
Date: ${new Date(receipt.date).toLocaleString()}

--- VEHICLE INFORMATION ---
Registration: ${receipt.vehicle.registration}
Owner: ${receipt.vehicle.owner}
Phone: ${receipt.vehicle.phone}
Vehicle Type: ${receipt.vehicle.type.toUpperCase()}

--- PARKING DETAILS ---
Slot: ${receipt.parking.slot}
Check-In: ${new Date(receipt.parking.check_in).toLocaleString()}
Check-Out: ${new Date(receipt.parking.check_out).toLocaleString()}
Duration: ${receipt.parking.duration}

--- CHARGES ---
Base Rate: ₹${receipt.charges.base_rate}/hour
Vehicle Multiplier: ${receipt.charges.vehicle_multiplier}x

========================================
TOTAL AMOUNT: ₹${receipt.charges.total_fee}
Status: ${receipt.status}
========================================

Thank you for using our parking facility!
This is a computer-generated receipt.
    `;
    
    // Create and download file
    const blob = new Blob([textContent], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `parking_receipt_${receipt.vehicle.registration}_${Date.now()}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    
    showAlert('Receipt downloaded successfully!', 'success');
}

// Close modal on outside click
document.getElementById('vehicleModal').addEventListener('click', function(e) {
    if (e.target === this) closeModal();
});

document.getElementById('adminLoginModal').addEventListener('click', function(e) {
    if (e.target === this) closeAdminModal();
});

document.getElementById('receiptModal').addEventListener('click', function(e) {
    if (e.target === this) closeReceiptModal();
});

// ADMIN FUNCTIONS

// Load Admin Dashboard
async function loadAdminDashboard() {
    try {
        // Load revenue summary
        const revenueRes = await fetch(`${API_URL}/revenue/summary`);
        const revenueData = await revenueRes.json();
        
        if (revenueData.success) {
            const data = revenueData.data;
            
            document.getElementById('adminDailyRevenue').textContent = '₹' + data.daily.revenue;
            document.getElementById('adminDailyVehicles').textContent = data.daily.vehicles + ' vehicles';
            
            document.getElementById('adminWeeklyRevenue').textContent = '₹' + data.weekly.revenue;
            document.getElementById('adminWeeklyVehicles').textContent = data.weekly.vehicles + ' vehicles';
            
            document.getElementById('adminMonthlyRevenue').textContent = '₹' + data.monthly.revenue;
            document.getElementById('adminMonthlyVehicles').textContent = data.monthly.vehicles + ' vehicles';
        }
        
        // Load occupancy
        const dashRes = await fetch(`${API_URL}/dashboard`);
        const dashData = await dashRes.json();
        if (dashData.success) {
            document.getElementById('adminOccupancy').textContent = Math.round(dashData.data.utilization) + '%';
        }
        
        // Load charts
        loadRevenueTrendChart();
        loadVehicleTypeChart();
        loadPeakHoursChart();
        
    } catch (error) {
        console.error('Error loading admin dashboard:', error);
    }
}

// Revenue Trend Chart
async function loadRevenueTrendChart() {
    try {
        const response = await fetch(`${API_URL}/revenue/trend?days=7`);
        const result = await response.json();
        
        if (result.success) {
            const ctx = document.getElementById('revenueTrendChart').getContext('2d');
            
            if (revenueTrendChart) {
                revenueTrendChart.destroy();
            }
            
            revenueTrendChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: result.data.map(d => new Date(d.date).toLocaleDateString()),
                    datasets: [{
                        label: 'Revenue (₹)',
                        data: result.data.map(d => d.revenue),
                        borderColor: '#3498db',
                        backgroundColor: 'rgba(52, 152, 219, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: {
                            display: true
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        }
    } catch (error) {
        console.error('Error loading revenue trend chart:', error);
    }
}

// Vehicle Type Chart
async function loadVehicleTypeChart() {
    try {
        const response = await fetch(`${API_URL}/analytics/vehicle-types`);
        const result = await response.json();
        
        if (result.success) {
            const data = result.data;
            const types = Object.keys(data);
            const counts = types.map(t => data[t].count);
            
            const ctx = document.getElementById('vehicleTypeChart').getContext('2d');
            
            if (vehicleTypeChart) {
                vehicleTypeChart.destroy();
            }
            
            vehicleTypeChart = new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: types.map(t => t.charAt(0).toUpperCase() + t.slice(1)),
                    datasets: [{
                        data: counts,
                        backgroundColor: [
                            '#3498db',
                            '#2ecc71',
                            '#f39c12',
                            '#e74c3c'
                        ]
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    }
                }
            });
        }
    } catch (error) {
        console.error('Error loading vehicle type chart:', error);
    }
}

// Peak Hours Chart
async function loadPeakHoursChart() {
    try {
        const response = await fetch(`${API_URL}/analytics/peak-hours`);
        const result = await response.json();
        
        if (result.success) {
            const data = result.data;
            const hours = Object.keys(data).map(h => h + ':00');
            const counts = Object.values(data);
            
            const ctx = document.getElementById('peakHoursChart').getContext('2d');
            
            if (peakHoursChart) {
                peakHoursChart.destroy();
            }
            
            peakHoursChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: hours,
                    datasets: [{
                        label: 'Vehicles',
                        data: counts,
                        backgroundColor: '#27ae60'
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        }
    } catch (error) {
        console.error('Error loading peak hours chart:', error);
    }
}

// Load Rates
async function loadRates() {
    try {
        const response = await fetch(`${API_URL}/admin/rates`);
        const result = await response.json();
        
        if (result.success) {
            document.getElementById('hourlyRate').value = result.data.hourly_rate;
            document.getElementById('dailyRate').value = result.data.daily_rate;
            document.getElementById('minimumCharge').value = result.data.minimum_charge;
            
            // Load multipliers
            const multipliers = result.data.car_type_multipliers;
            document.getElementById('motorcycleMultiplier').value = multipliers.motorcycle || 0.5;
            document.getElementById('sedanMultiplier').value = multipliers.sedan || 1.0;
            document.getElementById('suvMultiplier').value = multipliers.suv || 1.5;
            document.getElementById('truckMultiplier').value = multipliers.truck || 2.0;
        }
    } catch (error) {
        console.error('Error loading rates:', error);
    }
}

// Update Rates Form
document.getElementById('ratesForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const hourly_rate = parseInt(document.getElementById('hourlyRate').value);
    const daily_rate = parseInt(document.getElementById('dailyRate').value);
    const minimum_charge = parseInt(document.getElementById('minimumCharge').value);
    
    try {
        const response = await fetch(`${API_URL}/admin/rates`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify({ hourly_rate, daily_rate, minimum_charge })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert('Rates updated successfully', 'success');
        } else {
            showAlert(result.error || 'Failed to update rates', 'error');
        }
    } catch (error) {
        console.error('Error updating rates:', error);
        showAlert('Failed to update rates', 'error');
    }
});

// Update Multipliers Form
document.getElementById('multipliersForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const motorcycle = parseFloat(document.getElementById('motorcycleMultiplier').value);
    const sedan = parseFloat(document.getElementById('sedanMultiplier').value);
    const suv = parseFloat(document.getElementById('suvMultiplier').value);
    const truck = parseFloat(document.getElementById('truckMultiplier').value);
    
    try {
        const response = await fetch(`${API_URL}/admin/multipliers`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify({ motorcycle, sedan, suv, truck })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert('Multipliers updated successfully', 'success');
        } else {
            showAlert(result.error || 'Failed to update multipliers', 'error');
        }
    } catch (error) {
        console.error('Error updating multipliers:', error);
        showAlert('Failed to update multipliers', 'error');
    }
});

// Change Password Form
document.getElementById('changePasswordForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const current_password = document.getElementById('currentPassword').value;
    const new_username = document.getElementById('newUsername').value;
    const new_password = document.getElementById('newPassword').value;
    const confirm_password = document.getElementById('confirmPassword').value;
    
    // Validate passwords match
    if (new_password !== confirm_password) {
        showAlert('New passwords do not match', 'error');
        return;
    }
    
    if (new_password.length < 6) {
        showAlert('Password must be at least 6 characters', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/admin/change-password`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify({ current_password, new_username, new_password })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert(result.message, 'success');
            this.reset();
            
            // Logout after 2 seconds
            setTimeout(() => {
                isAdminLoggedIn = false;
                switchMode('user');
            }, 2000);
        } else {
            showAlert(result.error || 'Failed to update credentials', 'error');
        }
    } catch (error) {
        console.error('Error changing password:', error);
        showAlert('Failed to update credentials', 'error');
    }
});

// Load Revenue Summary
async function loadRevenueSummary() {
    const container = document.getElementById('revenueSummaryContainer');
    container.innerHTML = '<div class="loading show"><div class="spinner"></div></div>';
    
    try {
        const response = await fetch(`${API_URL}/revenue/summary`);
        const result = await response.json();
        
        if (result.success) {
            const data = result.data;
            
            container.innerHTML = `
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-header">
                            <span class="stat-title">Daily Revenue</span>
                            <div class="stat-icon" style="background: #e3f2fd; color: #2196f3;">💰</div>
                        </div>
                        <div class="stat-value">₹${data.daily.revenue}</div>
                        <div class="stat-label">${data.daily.vehicles} vehicles today</div>
                    </div>
                    
                    <div class="stat-card">
                        <div class="stat-header">
                            <span class="stat-title">Weekly Revenue</span>
                            <div class="stat-icon" style="background: #e8f5e9; color: #4caf50;">💰</div>
                        </div>
                        <div class="stat-value">₹${data.weekly.revenue}</div>
                        <div class="stat-label">${data.weekly.vehicles} vehicles this week</div>
                    </div>
                    
                    <div class="stat-card">
                        <div class="stat-header">
                            <span class="stat-title">Monthly Revenue</span>
                            <div class="stat-icon" style="background: #fff3e0; color: #ff9800;">💰</div>
                        </div>
                        <div class="stat-value">₹${data.monthly.revenue}</div>
                        <div class="stat-label">${data.monthly.vehicles} vehicles this month</div>
                    </div>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error loading revenue summary:', error);
        container.innerHTML = '<p style="text-align: center; color: #e74c3c;">Failed to load revenue data</p>';
    }
}

// Export Report
async function exportReport(period) {
    try {
        const response = await fetch(`${API_URL}/reports/export?period=${period}`);
        const result = await response.json();
        
        if (result.success) {
            showAlert(result.message, 'success');
        } else {
            showAlert(result.error || 'Export failed', 'error');
        }
    } catch (error) {
        console.error('Error exporting report:', error);
        showAlert('Export failed', 'error');
    }
}

// Initialize dashboard on load
loadDashboard();
