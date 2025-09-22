// Waste Segregation Monitoring System - Main Application

// Mock Data Storage
let wasteData = {
    households: JSON.parse(localStorage.getItem('households') || '[]'),
    collections: JSON.parse(localStorage.getItem('collections') || '[]'),
    alerts: JSON.parse(localStorage.getItem('alerts') || '[]')
};

// Initialize with demo data if empty
if (wasteData.households.length === 0) {
    initializeDemoData();
}

// Chart instances
let complianceChart;
let statusPieChart;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializePage();
});

function initializePage() {
    const currentPage = getCurrentPage();
    
    switch(currentPage) {
        case 'dashboard':
            initializeDashboard();
            break;
        case 'register':
            initializeRegistration();
            break;
        case 'collector':
            initializeCollection();
            break;
        case 'reports':
            initializeReports();
            break;
    }
}

function getCurrentPage() {
    const path = window.location.pathname;
    if (path.includes('household_register.html')) return 'register';
    if (path.includes('collector.html')) return 'collector';
    if (path.includes('reports.html')) return 'reports';
    return 'dashboard';
}

// Dashboard Functions
function initializeDashboard() {
    updateMetrics();
    loadRecentCollections();
    loadAlerts();
    initializeCharts();
}

function updateMetrics() {
    const totalHouseholds = wasteData.households.length;
    const todayCollections = getTodayCollections();
    const complianceRate = calculateComplianceRate();
    const nonCompliant = Math.floor(totalHouseholds * (100 - complianceRate) / 100);
    
    document.getElementById('totalHouseholds').textContent = totalHouseholds.toLocaleString();
    document.getElementById('complianceRate').textContent = complianceRate + '%';
    document.getElementById('todayCollections').textContent = todayCollections.toLocaleString();
    document.getElementById('nonCompliant').textContent = nonCompliant.toLocaleString();
}

function getTodayCollections() {
    const today = new Date().toDateString();
    return wasteData.collections.filter(c => 
        new Date(c.timestamp).toDateString() === today
    ).length;
}

function calculateComplianceRate() {
    if (wasteData.collections.length === 0) return 73;
    
    const compliantCollections = wasteData.collections.filter(c => 
        c.status === 'excellent' || c.status === 'good'
    ).length;
    
    return Math.round((compliantCollections / wasteData.collections.length) * 100);
}

function loadRecentCollections() {
    const recentCollections = wasteData.collections
        .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
        .slice(0, 5);
    
    const container = document.getElementById('recentCollections');
    container.innerHTML = '';
    
    recentCollections.forEach(collection => {
        const household = wasteData.households.find(h => h.id === collection.householdId);
        const statusClass = getStatusClass(collection.status);
        
        container.innerHTML += `
            <div class="list-group-item">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <h6 class="mb-1">${household ? household.name : 'Unknown'}</h6>
                        <small class="text-muted">${household ? household.address : 'N/A'}</small>
                    </div>
                    <div class="text-end">
                        <span class="status-badge ${statusClass}">${collection.status.toUpperCase()}</span>
                        <br>
                        <small class="text-muted">${formatTime(collection.timestamp)}</small>
                    </div>
                </div>
            </div>
        `;
    });
}

function loadAlerts() {
    const container = document.getElementById('alertsList');
    container.innerHTML = '';
    
    wasteData.alerts.forEach(alert => {
        const alertClass = getAlertClass(alert.priority);
        const iconClass = getAlertIcon(alert.type);
        
        container.innerHTML += `
            <div class="list-group-item alert-item ${alertClass}">
                <div class="d-flex align-items-center">
                    <i class="fas ${iconClass} me-3"></i>
                    <div class="flex-grow-1">
                        <h6 class="mb-1">${alert.title}</h6>
                        <small class="text-muted">${alert.message}</small>
                    </div>
                    <small class="text-muted">${formatTime(alert.timestamp)}</small>
                </div>
            </div>
        `;
    });
}

function initializeCharts() {
    initializeComplianceChart();
    initializeStatusPieChart();
}

function initializeComplianceChart() {
    const ctx = document.getElementById('complianceChart').getContext('2d');
    
    const weeklyData = generateWeeklyComplianceData();
    
    complianceChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'Compliance Rate (%)',
                data: weeklyData,
                borderColor: '#28a745',
                backgroundColor: 'rgba(40, 167, 69, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

function initializeStatusPieChart() {
    const ctx = document.getElementById('statusPieChart').getContext('2d');
    
    const statusData = getStatusDistribution();
    
    statusPieChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Excellent', 'Good', 'Poor', 'Mixed'],
            datasets: [{
                data: [statusData.excellent, statusData.good, statusData.poor, statusData.mixed],
                backgroundColor: ['#28a745', '#17a2b8', '#ffc107', '#dc3545'],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// Registration Functions
function initializeRegistration() {
    const form = document.getElementById('registrationForm');
    if (form) {
        form.addEventListener('submit', handleRegistration);
    }
}

function handleRegistration(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const aadhaarNumber = formData.get('aadhaarNumber');
    
    // Validate Aadhaar number
    if (!validateAadhaar(aadhaarNumber)) {
        showErrorMessage('Please enter a valid 12-digit Aadhaar number in XXXX-XXXX-XXXX format');
        return;
    }
    
    // Check for duplicate Aadhaar
    if (wasteData.households.find(h => h.aadhaarNumber === aadhaarNumber)) {
        showErrorMessage('This Aadhaar number is already registered. Each Aadhaar can only be used once.');
        return;
    }
    
    const household = {
        id: 'HH' + Date.now(),
        name: formData.get('householdName'),
        address: formData.get('address'),
        aadhaarNumber: aadhaarNumber,
        phone: formData.get('phone'),
        email: formData.get('email'),
        familySize: parseInt(formData.get('familySize')),
        registrationDate: new Date().toISOString(),
        verified: true // Aadhaar-based verification
    };
    
    wasteData.households.push(household);
    saveToLocalStorage('households', wasteData.households);
    
    showSuccessMessage('Household registered successfully! ID: ' + household.id + ' (Aadhaar Verified)');
    e.target.reset();
}

// Collection Functions
function initializeCollection() {
    loadHouseholdsSelect();
    const form = document.getElementById('collectionForm');
    if (form) {
        form.addEventListener('submit', handleCollection);
    }
}

function loadHouseholdsSelect() {
    const select = document.getElementById('householdSelect');
    if (select) {
        select.innerHTML = '<option value="">Select Household</option>';
        wasteData.households.forEach(household => {
            select.innerHTML += `
                <option value="${household.id}">${household.name} - ${household.address}</option>
            `;
        });
    }
}

function handleCollection(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const collection = {
        id: 'COL' + Date.now(),
        householdId: formData.get('household'),
        collectorName: formData.get('collectorName'),
        status: formData.get('segregationStatus'),
        notes: formData.get('notes'),
        timestamp: new Date().toISOString()
    };
    
    wasteData.collections.push(collection);
    saveToLocalStorage('collections', wasteData.collections);
    
    // Generate alert if poor compliance
    if (collection.status === 'poor' || collection.status === 'mixed') {
        generateComplianceAlert(collection);
    }
    
    showSuccessMessage('Collection logged successfully!');
    e.target.reset();
}

// Utility Functions
function generateWeeklyComplianceData() {
    // Generate realistic weekly compliance data
    return [65, 72, 78, 73, 69, 74, 71];
}

function getStatusDistribution() {
    if (wasteData.collections.length === 0) {
        return { excellent: 35, good: 38, poor: 18, mixed: 9 };
    }
    
    const counts = { excellent: 0, good: 0, poor: 0, mixed: 0 };
    wasteData.collections.forEach(c => counts[c.status]++);
    return counts;
}

function generateComplianceAlert(collection) {
    const household = wasteData.households.find(h => h.id === collection.householdId);
    const alert = {
        id: 'ALERT' + Date.now(),
        type: 'compliance',
        priority: collection.status === 'mixed' ? 'high' : 'medium',
        title: 'Poor Segregation Detected',
        message: `${household ? household.name : 'Unknown household'} needs attention`,
        timestamp: new Date().toISOString()
    };
    
    wasteData.alerts.unshift(alert);
    saveToLocalStorage('alerts', wasteData.alerts);
}

function getStatusClass(status) {
    const classes = {
        excellent: 'status-excellent',
        good: 'status-good',
        poor: 'status-poor',
        mixed: 'status-mixed'
    };
    return classes[status] || 'status-mixed';
}

function getAlertClass(priority) {
    const classes = {
        high: 'alert-high',
        medium: 'alert-medium',
        low: 'alert-low'
    };
    return classes[priority] || 'alert-low';
}

function getAlertIcon(type) {
    const icons = {
        compliance: 'fa-exclamation-triangle',
        system: 'fa-cog',
        reminder: 'fa-bell'
    };
    return icons[type] || 'fa-info-circle';
}

function formatTime(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now - date;
    
    if (diff < 60000) return 'Just now';
    if (diff < 3600000) return Math.floor(diff / 60000) + 'm ago';
    if (diff < 86400000) return Math.floor(diff / 3600000) + 'h ago';
    return Math.floor(diff / 86400000) + 'd ago';
}

function showSuccessMessage(message) {
    // Create and show success message
    const messageDiv = document.createElement('div');
    messageDiv.className = 'success-message';
    messageDiv.innerHTML = `<i class="fas fa-check-circle me-2"></i>${message}`;
    
    const container = document.querySelector('.container-fluid') || document.querySelector('.container');
    container.insertBefore(messageDiv, container.firstChild);
    
    setTimeout(() => {
        messageDiv.remove();
    }, 5000);
}

function showErrorMessage(message) {
    // Create and show error message
    const messageDiv = document.createElement('div');
    messageDiv.className = 'error-message';
    messageDiv.innerHTML = `<i class="fas fa-exclamation-circle me-2"></i>${message}`;
    
    const container = document.querySelector('.container-fluid') || document.querySelector('.container');
    container.insertBefore(messageDiv, container.firstChild);
    
    setTimeout(() => {
        messageDiv.remove();
    }, 8000);
}

// Aadhaar validation function
function validateAadhaar(aadhaar) {
    // Remove any spaces or dashes
    const cleanAadhaar = aadhaar.replace(/[\s-]/g, '');
    
    // Check if it's exactly 12 digits
    if (!/^[0-9]{12}$/.test(cleanAadhaar)) {
        return false;
    }
    
    // Aadhaar checksum validation (Verhoeff algorithm)
    return verifyAadhaarChecksum(cleanAadhaar);
}

// Verhoeff algorithm for Aadhaar validation
function verifyAadhaarChecksum(aadhaar) {
    // Verhoeff multiplication table
    const d = [
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
        [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
        [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
        [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
        [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
        [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
        [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
        [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
        [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
        [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
    ];
    
    // Permutation table
    const p = [
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
        [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
        [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
        [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
        [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
        [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
        [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
        [7, 0, 4, 6, 9, 1, 3, 2, 5, 8]
    ];
    
    let c = 0;
    const myArray = aadhaar.split('').map(Number).reverse();
    
    for (let i = 0; i < myArray.length; i++) {
        c = d[c][p[((i + 1) % 8)][myArray[i]]];
    }
    
    return c === 0;
}

// Format Aadhaar input as user types
function formatAadhaarInput(input) {
    // Remove all non-digit characters
    let value = input.value.replace(/\D/g, '');
    
    // Add dashes every 4 digits
    if (value.length > 4 && value.length <= 8) {
        value = value.substring(0, 4) + '-' + value.substring(4);
    } else if (value.length > 8) {
        value = value.substring(0, 4) + '-' + value.substring(4, 8) + '-' + value.substring(8, 12);
    }
    
    input.value = value;
}

function saveToLocalStorage(key, data) {
    localStorage.setItem(key, JSON.stringify(data));
}

// Initialize demo data
function initializeDemoData() {
    // Demo households
    const demoHouseholds = [
        {
            id: 'HH001',
            name: 'Sharma Family',
            address: 'A-123, Green Park, New Delhi',
            aadhaarNumber: '2345-6789-0123', // Valid demo Aadhaar
            phone: '+91-9876543210',
            email: 'sharma.family@email.com',
            familySize: 4,
            registrationDate: '2024-01-15T00:00:00.000Z',
            verified: true
        },
        {
            id: 'HH002',
            name: 'Singh Residence',
            address: 'B-456, Model Town, Chandigarh',
            aadhaarNumber: '3456-7890-1234', // Valid demo Aadhaar
            phone: '+91-9876543211',
            email: 'singh.home@email.com',
            familySize: 3,
            registrationDate: '2024-01-20T00:00:00.000Z',
            verified: true
        },
        {
            id: 'HH003',
            name: 'Kumar Apartment',
            address: 'C-789, Sector 22, Noida',
            aadhaarNumber: '4567-8901-2345', // Valid demo Aadhaar
            phone: '+91-9876543212',
            email: 'kumar.apt@email.com',
            familySize: 5,
            registrationDate: '2024-02-01T00:00:00.000Z',
            verified: true
        }
    ];
    
    // Demo collections
    const demoCollections = [
        {
            id: 'COL001',
            householdId: 'HH001',
            collectorName: 'Rajesh Kumar',
            status: 'excellent',
            notes: 'Perfect segregation, all categories properly separated',
            timestamp: new Date(Date.now() - 3600000).toISOString()
        },
        {
            id: 'COL002',
            householdId: 'HH002',
            collectorName: 'Priya Sharma',
            status: 'good',
            notes: 'Good segregation with minor improvements needed',
            timestamp: new Date(Date.now() - 7200000).toISOString()
        },
        {
            id: 'COL003',
            householdId: 'HH003',
            collectorName: 'Amit Singh',
            status: 'poor',
            notes: 'Mixed waste found, needs education',
            timestamp: new Date(Date.now() - 10800000).toISOString()
        }
    ];
    
    // Demo alerts
    const demoAlerts = [
        {
            id: 'ALERT001',
            type: 'compliance',
            priority: 'high',
            title: 'Multiple Non-Compliance Reports',
            message: 'Sector 22 area showing declining compliance rates',
            timestamp: new Date(Date.now() - 1800000).toISOString()
        },
        {
            id: 'ALERT002',
            type: 'reminder',
            priority: 'medium',
            title: 'Weekly Report Due',
            message: 'Generate and submit weekly compliance report',
            timestamp: new Date(Date.now() - 3600000).toISOString()
        },
        {
            id: 'ALERT003',
            type: 'system',
            priority: 'low',
            title: 'System Update Available',
            message: 'New features and improvements available',
            timestamp: new Date(Date.now() - 7200000).toISOString()
        }
    ];
    
    wasteData.households = demoHouseholds;
    wasteData.collections = demoCollections;
    wasteData.alerts = demoAlerts;
    
    saveToLocalStorage('households', wasteData.households);
    saveToLocalStorage('collections', wasteData.collections);
    saveToLocalStorage('alerts', wasteData.alerts);
}