// Weather Monitoring Application
class WeatherApp {
    constructor() {
        this.socket = null;
        this.userLocation = null;
        this.map = null;
        this.isLocationEnabled = false;
        this.lastWeatherUpdate = null;
        
        this.init();
    }
    
    init() {
        this.initSocketConnection();
        this.setupEventListeners();
        this.checkLocationPermission();
        this.updateConnectionStatus('offline');
    }
    
    initSocketConnection() {
        this.socket = io();
        
        this.socket.on('connect', () => {
            console.log('Connected to weather monitoring service');
            this.updateConnectionStatus('online');
            
            // Register location if available
            if (this.userLocation) {
                this.registerLocation();
            }
        });
        
        this.socket.on('disconnect', () => {
            console.log('Disconnected from weather monitoring service');
            this.updateConnectionStatus('offline');
        });
        
        this.socket.on('weather_update', (data) => {
            this.handleWeatherUpdate(data);
        });
        
        this.socket.on('weather_alert', (alert) => {
            this.handleWeatherAlert(alert);
        });
        
        this.socket.on('location_registered', (data) => {
            if (data.success) {
                console.log('Location registered successfully');
                this.handleWeatherUpdate(data);
            }
        });
    }
    
    setupEventListeners() {
        // Location permission buttons
        document.getElementById('enableLocation').addEventListener('click', () => {
            this.requestLocation();
        });
        
        document.getElementById('denyLocation').addEventListener('click', () => {
            this.hideLocationModal();
            this.showLocationDeniedMessage();
        });
        
        // Emergency modal buttons
        document.getElementById('callEmergency').addEventListener('click', () => {
            this.callEmergencyServices();
        });
        
        document.getElementById('shareLocation').addEventListener('click', () => {
            this.shareLocationWithEmergency();
        });
        
        document.getElementById('closeEmergency').addEventListener('click', () => {
            this.hideEmergencyModal();
        });
        
        // Location controls
        document.getElementById('refreshLocation').addEventListener('click', () => {
            this.requestLocation();
        });
        
        document.getElementById('locationSelect').addEventListener('change', (e) => {
            this.handleLocationSelection(e.target.value);
        });
        
        document.getElementById('setCustomLocation').addEventListener('click', () => {
            this.setCustomLocation();
        });
        
        // Test notification buttons
        document.getElementById('testNotification').addEventListener('click', () => {
            this.testNotificationSystem();
        });
        
        document.getElementById('testSevereAlert').addEventListener('click', () => {
            this.testSevereAlert();
        });
        
        // Emergency contact buttons
        document.querySelectorAll('.contact-item').forEach(item => {
            item.addEventListener('click', () => {
                const number = item.dataset.number;
                this.callNumber(number);
            });
        });
        
        // Notify all emergency services
        document.getElementById('notifyAllEmergency').addEventListener('click', () => {
            this.notifyAllEmergencyServices();
        });
    }
    
    checkLocationPermission() {
        if ('geolocation' in navigator) {
            // Automatically request location without modal
            this.requestLocation();
        } else {
            this.showLocationUnavailableMessage();
        }
    }
    
    requestLocation() {
        if ('geolocation' in navigator) {
            const options = {
                enableHighAccuracy: true,
                timeout: 10000,
                maximumAge: 300000 // 5 minutes
            };
            
            navigator.geolocation.getCurrentPosition(
                (position) => {
                    this.handleLocationSuccess(position);
                },
                (error) => {
                    this.handleLocationError(error);
                },
                options
            );
            
            // Also watch position for continuous updates
            navigator.geolocation.watchPosition(
                (position) => {
                    this.handleLocationUpdate(position);
                },
                (error) => {
                    console.warn('Location watch error:', error);
                },
                options
            );
        }
    }
    
    handleLocationSuccess(position) {
        this.userLocation = {
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
            accuracy: position.coords.accuracy
        };
        
        this.isLocationEnabled = true;
        this.hideLocationModal();
        this.updateLocationDisplay();
        this.initMap();
        this.registerLocation();
        this.reverseGeocode();
    }
    
    handleLocationUpdate(position) {
        const newLocation = {
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
            accuracy: position.coords.accuracy
        };
        
        // Only update if location changed significantly (more than 100 meters)
        if (this.userLocation) {
            const distance = this.calculateDistance(
                this.userLocation.latitude,
                this.userLocation.longitude,
                newLocation.latitude,
                newLocation.longitude
            );
            
            if (distance > 0.1) { // 100 meters
                this.userLocation = newLocation;
                this.updateLocationDisplay();
                this.updateMapCenter();
                this.registerLocation();
                this.reverseGeocode();
            }
        }
    }
    
    handleLocationError(error) {
        console.error('Location error:', error);
        let message = 'Unable to access your location. ';
        
        switch(error.code) {
            case error.PERMISSION_DENIED:
                message += 'Location access was denied. Please enable location services.';
                break;
            case error.POSITION_UNAVAILABLE:
                message += 'Location information is unavailable.';
                break;
            case error.TIMEOUT:
                message += 'Location request timed out.';
                break;
            default:
                message += 'An unknown error occurred.';
                break;
        }
        
        this.showErrorMessage(message);
    }
    
    registerLocation() {
        if (this.socket && this.socket.connected && this.userLocation) {
            this.socket.emit('register_location', {
                latitude: this.userLocation.latitude,
                longitude: this.userLocation.longitude
            });
        }
    }
    
    updateLocationDisplay() {
        if (this.userLocation) {
            document.getElementById('latitude').textContent = this.userLocation.latitude.toFixed(6);
            document.getElementById('longitude').textContent = this.userLocation.longitude.toFixed(6);
        }
    }
    
    reverseGeocode() {
        if (this.userLocation) {
            // Using a simple reverse geocoding approach
            // In production, you might want to use Google Maps Geocoding API
            const lat = this.userLocation.latitude;
            const lon = this.userLocation.longitude;
            
            fetch(`https://api.openweathermap.org/geo/1.0/reverse?lat=${lat}&lon=${lon}&limit=1&appid=YOUR_API_KEY`)
                .then(response => response.json())
                .then(data => {
                    if (data && data.length > 0) {
                        const location = data[0];
                        const address = `${location.name}, ${location.state || ''}, ${location.country}`;
                        document.getElementById('locationAddress').textContent = address;
                    }
                })
                .catch(error => {
                    console.warn('Reverse geocoding failed:', error);
                    document.getElementById('locationAddress').textContent = 
                        `${this.userLocation.latitude.toFixed(4)}, ${this.userLocation.longitude.toFixed(4)}`;
                });
        }
    }
    
    initMap() {
        if (this.userLocation && typeof google !== 'undefined') {
            const mapOptions = {
                center: {
                    lat: this.userLocation.latitude,
                    lng: this.userLocation.longitude
                },
                zoom: 13,
                mapTypeId: google.maps.MapTypeId.ROADMAP,
                styles: [
                    {
                        featureType: 'water',
                        elementType: 'geometry',
                        stylers: [{color: '#e9e9e9'}, {lightness: 17}]
                    },
                    {
                        featureType: 'landscape',
                        elementType: 'geometry',
                        stylers: [{color: '#f5f5f5'}, {lightness: 20}]
                    }
                ]
            };
            
            this.map = new google.maps.Map(document.getElementById('map'), mapOptions);
            
            // Add user location marker
            new google.maps.Marker({
                position: {
                    lat: this.userLocation.latitude,
                    lng: this.userLocation.longitude
                },
                map: this.map,
                title: 'Your Location',
                icon: {
                    url: 'data:image/svg+xml;charset=UTF-8,' + encodeURIComponent(`
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <circle cx="12" cy="12" r="8" fill="#667eea" stroke="white" stroke-width="2"/>
                            <circle cx="12" cy="12" r="3" fill="white"/>
                        </svg>
                    `),
                    scaledSize: new google.maps.Size(24, 24)
                }
            });
        }
    }
    
    updateMapCenter() {
        if (this.map && this.userLocation) {
            const newCenter = new google.maps.LatLng(
                this.userLocation.latitude,
                this.userLocation.longitude
            );
            this.map.setCenter(newCenter);
        }
    }
    
    updateWeatherDisplay(weather) {
        // Temperature
        document.getElementById('currentTemp').textContent = Math.round(weather.main.temp);
        document.getElementById('feelsLike').textContent = Math.round(weather.main.feels_like) + '°C';
        
        // Weather condition
        const condition = weather.weather[0];
        document.getElementById('weatherDescription').textContent = condition.description;
        
        // Weather icon
        const iconMap = {
            '01d': 'fas fa-sun', '01n': 'fas fa-moon',
            '02d': 'fas fa-cloud-sun', '02n': 'fas fa-cloud-moon',
            '03d': 'fas fa-cloud', '03n': 'fas fa-cloud',
            '04d': 'fas fa-clouds', '04n': 'fas fa-clouds',
            '09d': 'fas fa-cloud-rain', '09n': 'fas fa-cloud-rain',
            '10d': 'fas fa-cloud-sun-rain', '10n': 'fas fa-cloud-moon-rain',
            '11d': 'fas fa-bolt', '11n': 'fas fa-bolt',
            '13d': 'fas fa-snowflake', '13n': 'fas fa-snowflake',
            '50d': 'fas fa-smog', '50n': 'fas fa-smog'
        };
        
        const iconClass = iconMap[condition.icon] || 'fas fa-question';
        document.getElementById('weatherIcon').className = iconClass;
        
        // Weather details
        document.getElementById('humidity').textContent = weather.main.humidity + '%';
        document.getElementById('windSpeed').textContent = Math.round(weather.wind.speed * 3.6) + ' km/h';
        document.getElementById('pressure').textContent = weather.main.pressure + ' mb';
        document.getElementById('visibility').textContent = (weather.visibility / 1000).toFixed(1) + ' km';
    }
    
    updateWeatherPrediction(prediction) {
        const weatherType = document.getElementById('weatherType');
        const confidence = document.getElementById('confidence');
        const riskTemp = document.getElementById('riskTemp');
        const riskHumidity = document.getElementById('riskHumidity');
        const riskWind = document.getElementById('riskWind');
        const riskPressure = document.getElementById('riskPressure');
        
        if (prediction && prediction.prediction) {
            const predictionType = prediction.prediction;
            const riskLevel = prediction.risk_level;
            const confidenceValue = Math.round(prediction.confidence * 100);
            
            // Update weather type display
            let displayText, iconClass, color;
            
            switch(predictionType) {
                case 'cloudburst':
                    displayText = 'CLOUDBURST DETECTED';
                    iconClass = 'fas fa-cloud-bolt';
                    color = '#dc3545';
                    break;
                case 'severe_weather':
                    displayText = 'SEVERE WEATHER';
                    iconClass = 'fas fa-cloud-rain';
                    color = '#fd7e14';
                    break;
                case 'moderate_weather':
                    displayText = 'MODERATE WEATHER';
                    iconClass = 'fas fa-cloud';
                    color = '#ffc107';
                    break;
                case 'normal_weather':
                    displayText = 'NORMAL WEATHER';
                    iconClass = 'fas fa-sun';
                    color = '#28a745';
                    break;
                default:
                    displayText = 'ANALYZING...';
                    iconClass = 'fas fa-question';
                    color = '#6c757d';
            }
            
            weatherType.innerHTML = `
                <i class="${iconClass}" style="color: ${color}"></i>
                <span style="color: ${color}">${displayText}</span>
            `;
            
            confidence.textContent = `${confidenceValue}%`;
            
            // Update weather parameters if available
            if (prediction.weather_params) {
                const params = prediction.weather_params;
                riskTemp.textContent = `${params.temperature}°C`;
                riskHumidity.textContent = `${params.humidity}%`;
                riskWind.textContent = `${params.wind_speed} m/s`;
                riskPressure.textContent = `${params.pressure} hPa`;
            }
            
            // Handle cloudburst alerts
            if (predictionType === 'cloudburst' || riskLevel === 'extreme') {
                this.showEmergencyAlert();
                this.playAlertSound();
            }
            
            // Update risk assessment card
            this.updateRiskAssessment(prediction);
        }
    }
    
    updateRiskAssessment(prediction) {
        const riskLevel = document.getElementById('riskLevel');
        
        if (prediction && prediction.risk_level) {
            const level = prediction.risk_level;
            
            // Update risk indicator
            const indicator = riskLevel.querySelector('.risk-indicator');
            if (indicator) {
                indicator.className = `risk-indicator ${level}`;
                
                const iconMap = {
                    'normal': 'fas fa-check-circle',
                    'low': 'fas fa-info-circle', 
                    'moderate': 'fas fa-exclamation-circle',
                    'severe': 'fas fa-exclamation-triangle',
                    'extreme': 'fas fa-skull-crossbones'
                };
                
                indicator.innerHTML = `
                    <i class="${iconMap[level] || 'fas fa-question'}"></i>
                    <span>${level.toUpperCase()}</span>
                `;
            }
        }
    }
    
    updateRiskFactors(prediction) {
        const factorsContainer = document.getElementById('riskFactors');
        const params = prediction.weather_params;
        
        if (!params) return;
        
        const factors = [];
        
        if (params.humidity > 80) {
            factors.push({
                icon: 'fas fa-tint',
                text: `High humidity (${params.humidity.toFixed(1)}%)`
            });
        }
        
        if (params.wind_speed > 15) {
            factors.push({
                icon: 'fas fa-wind',
                text: `Strong winds (${params.wind_speed.toFixed(1)} km/h)`
            });
        }
        
        if (params.pressure < 1015) {
            factors.push({
                icon: 'fas fa-compress-arrows-alt',
                text: `Low pressure (${params.pressure} mb)`
            });
        }
        
        if (params.visibility < 12) {
            factors.push({
                icon: 'fas fa-eye-slash',
                text: `Poor visibility (${params.visibility.toFixed(1)} km)`
            });
        }
        
        if (params.weather_condition.includes('thunderstorm')) {
            factors.push({
                icon: 'fas fa-bolt',
                text: 'Thunderstorm conditions'
            });
        }
        
        if (factors.length === 0) {
            factors.push({
                icon: 'fas fa-check',
                text: 'Weather conditions are normal'
            });
        }
        
        factorsContainer.innerHTML = factors.map(factor => `
            <div class="factor">
                <i class="${factor.icon}"></i>
                <span>${factor.text}</span>
            </div>
        `).join('');
    }
    
    updateSafetyTips(riskLevel) {
        const safetyTips = document.getElementById('safetyTips');
        
        const tipsByRisk = {
            'low': [
                { icon: 'fas fa-sun', text: 'Weather conditions are favorable for outdoor activities' },
                { icon: 'fas fa-mobile-alt', text: 'Keep monitoring weather updates regularly' },
                { icon: 'fas fa-umbrella', text: 'Carry an umbrella as a precaution' }
            ],
            'moderate': [
                { icon: 'fas fa-cloud', text: 'Monitor weather conditions closely' },
                { icon: 'fas fa-car', text: 'Drive carefully and avoid speeding' },
                { icon: 'fas fa-home', text: 'Plan indoor activities if possible' }
            ],
            'severe': [
                { icon: 'fas fa-home', text: 'Stay indoors and avoid unnecessary travel' },
                { icon: 'fas fa-car', text: 'Avoid driving through flooded areas' },
                { icon: 'fas fa-mobile-alt', text: 'Keep emergency contacts readily available' },
                { icon: 'fas fa-water', text: 'Stay away from water bodies and storm drains' }
            ],
            'extreme': [
                { icon: 'fas fa-exclamation-triangle', text: 'SEEK IMMEDIATE SHELTER - Do not go outside' },
                { icon: 'fas fa-phone', text: 'Contact emergency services if in danger' },
                { icon: 'fas fa-battery-full', text: 'Ensure devices are fully charged' },
                { icon: 'fas fa-first-aid', text: 'Keep emergency supplies ready' }
            ]
        };
        
        const tips = tipsByRisk[riskLevel] || tipsByRisk['low'];
        
        safetyTips.innerHTML = tips.map(tip => `
            <div class="tip-item">
                <i class="${tip.icon}"></i>
                <span>${tip.text}</span>
            </div>
        `).join('');
    }
    
    handleWeatherAlert(alert) {
        if (alert.risk_level === 'extreme' || alert.risk_level === 'severe') {
            this.showEmergencyModal(alert);
            this.playAlertSound();
            this.sendBrowserNotification(alert);
        }
    }
    
    showEmergencyModal(alert) {
        const modal = document.getElementById('emergencyModal');
        const title = document.getElementById('emergencyTitle');
        const message = document.getElementById('emergencyMessage');
        
        title.textContent = alert.risk_level === 'extreme' ? 
            '🚨 EXTREME WEATHER ALERT' : '⚠️ SEVERE WEATHER WARNING';
        message.textContent = alert.message;
        
        modal.style.display = 'block';
    }
    
    hideEmergencyModal() {
        document.getElementById('emergencyModal').style.display = 'none';
    }
    
    showLocationModal() {
        document.getElementById('locationModal').style.display = 'block';
    }
    
    hideLocationModal() {
        document.getElementById('locationModal').style.display = 'none';
    }
    
    playAlertSound() {
        // Create and play alert sound
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioContext.createOscillator();
        const gainNode = audioContext.createGain();
        
        oscillator.connect(gainNode);
        gainNode.connect(audioContext.destination);
        
        oscillator.frequency.setValueAtTime(800, audioContext.currentTime);
        oscillator.frequency.setValueAtTime(600, audioContext.currentTime + 0.1);
        oscillator.frequency.setValueAtTime(800, audioContext.currentTime + 0.2);
        
        gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.3);
        
        oscillator.start(audioContext.currentTime);
        oscillator.stop(audioContext.currentTime + 0.3);
    }
    
    sendBrowserNotification(alert) {
        // Force notification permission request if not granted
        if ('Notification' in window) {
            if (Notification.permission === 'default') {
                Notification.requestPermission().then(permission => {
                    if (permission === 'granted') {
                        this.createNotification(alert);
                    } else {
                        console.warn('Notification permission denied');
                        // Show in-app alert instead
                        this.showInAppAlert(alert);
                    }
                });
            } else if (Notification.permission === 'granted') {
                this.createNotification(alert);
            } else {
                // Permission denied, show in-app alert
                this.showInAppAlert(alert);
            }
        } else {
            // Browser doesn't support notifications
            this.showInAppAlert(alert);
        }
    }
    
    createNotification(alert) {
        try {
            const notification = new Notification('🚨 CloudBurst Alert', {
                body: alert.message,
                icon: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiNkYzM1NDUiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJ3aGl0ZSI+CjxwYXRoIGQ9Ik0xIDIxaDE2TDkgM3oiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJ3aGl0ZSI+Cjx0ZXh0IHg9IjEyIiB5PSIxNyIgZm9udC1zaXplPSIxNCIgZm9udC13ZWlnaHQ9ImJvbGQiIHRleHQtYW5jaG9yPSJtaWRkbGUiPiE8L3RleHQ+Cjwvc3ZnPgo8L3N2Zz4K',
                tag: 'weather-alert-' + Date.now(),
                requireInteraction: true,
                vibrate: [200, 100, 200],
                actions: [
                    {
                        action: 'emergency',
                        title: 'Call Emergency Services'
                    },
                    {
                        action: 'dismiss',
                        title: 'Dismiss'
                    }
                ]
            });
            
            notification.onclick = () => {
                window.focus();
                this.showEmergencyModal(alert);
                notification.close();
            };
            
            // Auto-close after 10 seconds if not interacted with
            setTimeout(() => {
                notification.close();
            }, 10000);
            
        } catch (error) {
            console.error('Failed to create notification:', error);
            this.showInAppAlert(alert);
        }
    }
    
    showInAppAlert(alert) {
        // Create a prominent in-app alert if browser notifications fail
        const alertDiv = document.createElement('div');
        alertDiv.className = 'in-app-alert';
        alertDiv.innerHTML = `
            <div class="alert-content">
                <div class="alert-icon">🚨</div>
                <div class="alert-text">
                    <h3>Weather Alert</h3>
                    <p>${alert.message}</p>
                </div>
                <button class="alert-close" onclick="this.parentElement.parentElement.remove()">×</button>
            </div>
        `;
        
        document.body.appendChild(alertDiv);
        
        // Auto-remove after 15 seconds
        setTimeout(() => {
            if (alertDiv.parentElement) {
                alertDiv.remove();
            }
        }, 15000);
        
        // Also show the emergency modal
        this.showEmergencyModal(alert);
    }
    
    callNumber(number) {
        if (confirm(`Call ${number}?`)) {
            window.location.href = `tel:${number}`;
        }
    }
    
    callEmergencyServices() {
        const numbers = ['102', '101', '100']; // Ambulance, Fire, Police
        const message = `Emergency! Need immediate assistance. Location: ${this.userLocation ? 
            `${this.userLocation.latitude}, ${this.userLocation.longitude}` : 'Unknown'}`;
        
        if (confirm('This will attempt to call emergency services. Continue?')) {
            // Try calling the first available number
            window.location.href = `tel:${numbers[0]}`;
        }
    }
    
    shareLocationWithEmergency() {
        if (this.userLocation && navigator.share) {
            navigator.share({
                title: 'Emergency Location Share',
                text: `I need emergency assistance at this location: https://maps.google.com/?q=${this.userLocation.latitude},${this.userLocation.longitude}`,
                url: `https://maps.google.com/?q=${this.userLocation.latitude},${this.userLocation.longitude}`
            });
        } else if (this.userLocation) {
            const locationUrl = `https://maps.google.com/?q=${this.userLocation.latitude},${this.userLocation.longitude}`;
            navigator.clipboard.writeText(locationUrl).then(() => {
                alert('Location copied to clipboard. Share this with emergency contacts.');
            });
        }
    }
    
    notifyAllEmergencyServices() {
        if (!this.userLocation) {
            alert('Location is required to notify emergency services.');
            return;
        }
        
        const data = {
            location: this.userLocation,
            risk_level: this.lastWeatherUpdate?.prediction?.risk_level || 'unknown',
            user_contact: 'user@example.com', // In production, get from user profile
            timestamp: new Date().toISOString()
        };
        
        fetch('/api/emergency/notify', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        })
        .then(response => response.json())
        .then(result => {
            if (result.success) {
                alert('Emergency services have been notified of your situation.');
            } else {
                alert('Failed to notify emergency services. Please call directly.');
            }
        })
        .catch(error => {
            console.error('Error notifying emergency services:', error);
            alert('Failed to notify emergency services. Please call directly.');
        });
    }
    
    updateConnectionStatus(status) {
        const indicator = document.getElementById('connectionIndicator');
        const statusText = indicator.querySelector('span');
        
        indicator.className = `status-indicator ${status}`;
        statusText.textContent = status === 'online' ? 'Connected' : 'Connecting...';
    }
    
    updateLastUpdatedTime() {
        if (this.lastWeatherUpdate) {
            const timeString = this.lastWeatherUpdate.toLocaleTimeString();
            document.getElementById('lastUpdated').textContent = timeString;
        }
    }
    
    calculateDistance(lat1, lon1, lat2, lon2) {
        const R = 6371; // Earth's radius in kilometers
        const dLat = (lat2 - lat1) * Math.PI / 180;
        const dLon = (lon2 - lon1) * Math.PI / 180;
        const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
                  Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
                  Math.sin(dLon/2) * Math.sin(dLon/2);
        const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
        return R * c;
    }
    
    showErrorMessage(message) {
        // Create a temporary error notification
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-notification';
        errorDiv.innerHTML = `
            <div class="error-content">
                <i class="fas fa-exclamation-circle"></i>
                <span>${message}</span>
                <button onclick="this.parentElement.parentElement.remove()">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        `;
        
        document.body.appendChild(errorDiv);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (errorDiv.parentElement) {
                errorDiv.remove();
            }
        }, 5000);
    }
    
    showLocationDeniedMessage() {
        this.showErrorMessage('Location access denied. Some features may not work properly.');
    }
    
    showLocationUnavailableMessage() {
        this.showErrorMessage('Geolocation is not supported by this browser.');
    }
    
    handleLocationSelection(value) {
        const customInput = document.getElementById('customLocationInput');
        
        if (value === 'custom') {
            customInput.style.display = 'block';
        } else {
            customInput.style.display = 'none';
            
            if (value === 'current') {
        }
    }
        document.getElementById('locationAddress').textContent = locationName;
    }
    
    getLocationName(lat, lon) {
        // Simple location name mapping for major cities
        const locations = {
            '28.6139,77.2090': 'New Delhi, India',
            '19.0760,72.8777': 'Mumbai, India',
            '13.0827,80.2707': 'Chennai, India',
            '12.9716,77.5946': 'Bangalore, India',
            '22.5726,88.3639': 'Kolkata, India',
            '40.7128,-74.0060': 'New York, USA',
            '51.5074,-0.1278': 'London, UK',
            '35.6762,139.6503': 'Tokyo, Japan',
            '-33.8688,151.2093': 'Sydney, Australia',
            '48.8566,2.3522': 'Paris, France'
        };
        
        const key = `${lat.toFixed(4)},${lon.toFixed(4)}`;
        return locations[key] || `${lat.toFixed(4)}, ${lon.toFixed(4)}`;
    }
    
    testNotificationSystem() {
        const testAlert = {
            type: 'test_alert',
            risk_level: 'moderate',
            message: 'This is a test notification. The notification system is working correctly!',
            timestamp: new Date().toISOString()
        };
        
        this.sendBrowserNotification(testAlert);
        this.playAlertSound();
        
        // Show success message
        this.showErrorMessage('Test notification sent! Check your browser notifications.');
    }
    
    // Enhanced flood risk and evacuation features
    async fetchFloodRisk() {
        if (!this.userLocation) return;
        
        try {
            const response = await fetch(`/api/flood-risk/${this.userLocation.latitude}/${this.userLocation.longitude}`);
            const data = await response.json();
            
            if (response.ok) {
                this.updateFloodRiskDisplay(data.flood_risk);
                this.updateEvacuationCenters(data.evacuation_centers);
            }
        } catch (error) {
            console.error('Error fetching flood risk:', error);
        }
    }
    
    updateFloodRiskDisplay(floodRisk) {
        const floodLevel = document.getElementById('floodLevel');
        const floodStatus = document.getElementById('floodStatus');
        const floodFactors = document.getElementById('floodFactors');
        
        if (!floodLevel || !floodRisk) return;
        
        // Update flood risk level
        const indicator = floodLevel.querySelector('.flood-indicator');
        if (indicator) {
            indicator.className = `flood-indicator ${floodRisk.level}`;
            
            const iconMap = {
                'low': 'fas fa-check-circle',
                'moderate': 'fas fa-exclamation-circle',
                'high': 'fas fa-exclamation-triangle',
                'extreme': 'fas fa-skull-crossbones'
            };
            
            const colorMap = {
                'low': '#28a745',
                'moderate': '#ffc107', 
                'high': '#fd7e14',
                'extreme': '#dc3545'
            };
            
            indicator.innerHTML = `
                <div class="flood-circle">
                    <i class="${iconMap[floodRisk.level] || 'fas fa-question'}" style="color: ${colorMap[floodRisk.level] || '#6c757d'}"></i>
                </div>
                <div class="flood-text">
                    <span class="level" style="color: ${colorMap[floodRisk.level] || '#6c757d'}">${floodRisk.level.toUpperCase()}</span>
                    <span class="area-info">${floodRisk.is_flood_prone_area ? `Flood-prone area: ${floodRisk.area_name || 'Yes'}` : 'Not in known flood-prone area'}</span>
                </div>
            `;
        }
        
        // Update flood status
        if (floodStatus) {
            const statusColor = floodRisk.level === 'high' || floodRisk.level === 'extreme' ? '#dc3545' : '#28a745';
            floodStatus.innerHTML = `
                <i class="fas fa-circle" style="color: ${statusColor}"></i>
                <span>${floodRisk.level === 'high' || floodRisk.level === 'extreme' ? 'High Risk Area' : 'Monitored'}</span>
            `;
        }
        
        // Update flood factors
        if (floodFactors && floodRisk.factors) {
            if (floodRisk.factors.length === 0) {
                floodFactors.innerHTML = `
                    <div class="factor">
                        <i class="fas fa-check" style="color: #28a745"></i>
                        <span>No significant flood risk factors detected</span>
                    </div>
                `;
            } else {
                floodFactors.innerHTML = floodRisk.factors.map(factor => `
                    <div class="factor">
                        <i class="fas fa-exclamation-triangle" style="color: #fd7e14"></i>
                        <span>${factor}</span>
                    </div>
                `).join('');
            }
        }
    }
    
    updateEvacuationCenters(evacuationCenters) {
        const evacuationCentersDiv = document.getElementById('evacuationCenters');
        const evacuationStatus = document.getElementById('evacuationStatus');
        const getDirectionsBtn = document.getElementById('getDirections');
        
        if (!evacuationCentersDiv) return;
        
        if (!evacuationCenters || evacuationCenters.length === 0) {
            evacuationCentersDiv.innerHTML = `
                <div class="evacuation-item">
                    <i class="fas fa-info-circle"></i>
                    <span>No evacuation centers found within 50km radius</span>
                </div>
            `;
            
            if (evacuationStatus) {
                evacuationStatus.innerHTML = `
                    <i class="fas fa-circle" style="color: #6c757d"></i>
                    <span>None nearby</span>
                `;
            }
            return;
        }
        
        // Update evacuation centers list
        evacuationCentersDiv.innerHTML = evacuationCenters.map((center, index) => `
            <div class="evacuation-item" data-lat="${center.coordinates.lat}" data-lon="${center.coordinates.lon}">
                <div class="evacuation-icon">
                    <i class="fas fa-map-marker-alt"></i>
                </div>
                <div class="evacuation-info">
                    <div class="evacuation-name">${center.name}</div>
                    <div class="evacuation-distance">${center.distance_km}km away • ${center.area}</div>
                </div>
                <div class="evacuation-actions">
                    <button class="btn btn-sm btn-primary" onclick="app.getDirectionsToCenter(${center.coordinates.lat}, ${center.coordinates.lon}, '${center.name}')">
                        <i class="fas fa-directions"></i>
                    </button>
                </div>
            </div>
        `).join('');
        
        // Update status
        if (evacuationStatus) {
            evacuationStatus.innerHTML = `
                <i class="fas fa-circle" style="color: #28a745"></i>
                <span>${evacuationCenters.length} centers found</span>
            `;
        }
        
        // Show get directions button for nearest center
        if (getDirectionsBtn && evacuationCenters.length > 0) {
            getDirectionsBtn.style.display = 'block';
            getDirectionsBtn.onclick = () => {
                const nearest = evacuationCenters[0];
                this.getDirectionsToCenter(nearest.coordinates.lat, nearest.coordinates.lon, nearest.name);
            };
        }
    }
    
    getDirectionsToCenter(lat, lon, name) {
        if (this.userLocation) {
            const directionsUrl = `https://www.google.com/maps/dir/${this.userLocation.latitude},${this.userLocation.longitude}/${lat},${lon}`;
            window.open(directionsUrl, '_blank');
        } else {
            const mapsUrl = `https://maps.google.com/?q=${lat},${lon}`;
            window.open(mapsUrl, '_blank');
        }
    }
    
    shareLocationWithEmergencyContacts() {
        if (!this.userLocation) {
            alert('Location not available. Please enable location access first.');
            return;
        }
        
        const locationUrl = `https://maps.google.com/?q=${this.userLocation.latitude},${this.userLocation.longitude}`;
        const message = `🚨 EMERGENCY LOCATION SHARE\n\nI need assistance at this location:\n${locationUrl}\n\nCoordinates: ${this.userLocation.latitude.toFixed(6)}, ${this.userLocation.longitude.toFixed(6)}\n\nTime: ${new Date().toLocaleString()}\n\nThis is an automated message from CloudBurst Weather Safety System.`;
        
        if (navigator.share) {
            navigator.share({
                title: 'Emergency Location Share',
                text: message,
                url: locationUrl
            }).then(() => {
                console.log('Location shared successfully');
            }).catch(error => {
                console.error('Error sharing location:', error);
                this.fallbackLocationShare(message, locationUrl);
            });
        } else {
            this.fallbackLocationShare(message, locationUrl);
        }
    }
    
    fallbackLocationShare(message, locationUrl) {
        // Copy to clipboard as fallback
        navigator.clipboard.writeText(message).then(() => {
            alert('Emergency location details copied to clipboard. Share this with your emergency contacts:\n\n' + message);
        }).catch(() => {
            // Final fallback - show the information
            const textarea = document.createElement('textarea');
            textarea.value = message;
            document.body.appendChild(textarea);
            textarea.select();
            document.execCommand('copy');
            document.body.removeChild(textarea);
            
            alert('Emergency location details copied to clipboard. Share this with your emergency contacts.');
        });
    }
    
    testSevereAlert() {
        const severeAlert = {
            type: 'severe_test_alert',
            risk_level: 'extreme',
            message: '🚨 EXTREME DANGER: This is a test of the severe weather alert system. In a real emergency, seek immediate shelter!',
            timestamp: new Date().toISOString(),
            location: this.userLocation
        };
        
        this.handleWeatherAlert(severeAlert);
        
        // Also update the risk display to show extreme
        this.updateRiskAssessment({
            risk_level: 'extreme',
            confidence: 95,
            weather_params: {
                temperature: 15.5,
                humidity: 95,
                wind_speed: 25.5,
                pressure: 1005,
                visibility: 5.0,
                weather_condition: 'thunderstorm'
            }
        });
    }
    
    // City search functionality
    async searchByCity(cityName) {
        if (!cityName) {
            cityName = document.getElementById('citySearch').value.trim();
        }
        
        if (!cityName) {
            this.showInAppAlert('Invalid Input', 'Please enter a city or country name.');
            return;
        }
        
        // Show loading state
        const searchBtn = document.querySelector('#customLocationDiv .btn-primary');
        const originalText = searchBtn.innerHTML;
        searchBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Searching...';
        searchBtn.disabled = true;
        
        try {
            const location = await this.geocodeCity(cityName);
            if (location) {
                this.userLocation = { lat: location.lat, lon: location.lon };
                this.updateLocationDisplay(location.lat, location.lon, location.name);
                this.fetchWeatherData();
                
                // Clear input
                document.getElementById('citySearch').value = '';
                this.showInAppAlert('Location Found', `Successfully found ${location.name}`);
            } else {
                this.showInAppAlert('Location Not Found', 'Could not find the specified location. Please try a different city name.');
            }
        } catch (error) {
            console.error('Geocoding error:', error);
            this.showInAppAlert('Search Error', 'Error searching for location. Please try again.');
        } finally {
            // Restore button state
            searchBtn.innerHTML = originalText;
            searchBtn.disabled = false;
        }
    }
    
    // Geocoding function
    async geocodeCity(cityName) {
        try {
            // Try OpenWeather Geocoding API first (if we have a valid API key)
            const response = await fetch(`http://api.openweathermap.org/geo/1.0/direct?q=${encodeURIComponent(cityName)}&limit=1&appid=demo_key_for_testing`);
            
            if (response.ok) {
                const data = await response.json();
                if (data && data.length > 0) {
                    const location = data[0];
                    return {
                        lat: location.lat,
                        lon: location.lon,
                        name: `${location.name}, ${location.country}`
                    };
                }
            }
        } catch (error) {
            console.log('API geocoding failed, using fallback');
        }
        
        // Fallback to predefined city database
        return this.geocodeCityFallback(cityName);
    }
    
    // Fallback geocoding with predefined cities
    geocodeCityFallback(cityName) {
        const cities = {
            // Major world cities
            'london': { lat: 51.5074, lon: -0.1278, name: 'London, UK' },
            'paris': { lat: 48.8566, lon: 2.3522, name: 'Paris, France' },
            'tokyo': { lat: 35.6762, lon: 139.6503, name: 'Tokyo, Japan' },
            'new york': { lat: 40.7128, lon: -74.0060, name: 'New York, USA' },
            'sydney': { lat: -33.8688, lon: 151.2093, name: 'Sydney, Australia' },
            'dubai': { lat: 25.2048, lon: 55.2708, name: 'Dubai, UAE' },
            'singapore': { lat: 1.3521, lon: 103.8198, name: 'Singapore' },
            'moscow': { lat: 55.7558, lon: 37.6176, name: 'Moscow, Russia' },
            'beijing': { lat: 39.9042, lon: 116.4074, name: 'Beijing, China' },
            'cairo': { lat: 30.0444, lon: 31.2357, name: 'Cairo, Egypt' },
            
            // Indian cities
            'mumbai': { lat: 19.0760, lon: 72.8777, name: 'Mumbai, India' },
            'delhi': { lat: 28.6139, lon: 77.2090, name: 'Delhi, India' },
            'new delhi': { lat: 28.6139, lon: 77.2090, name: 'New Delhi, India' },
            'bangalore': { lat: 12.9716, lon: 77.5946, name: 'Bangalore, India' },
            'chennai': { lat: 13.0827, lon: 80.2707, name: 'Chennai, India' },
            'kolkata': { lat: 22.5726, lon: 88.3639, name: 'Kolkata, India' },
            'hyderabad': { lat: 17.3850, lon: 78.4867, name: 'Hyderabad, India' },
            'pune': { lat: 18.5204, lon: 73.8567, name: 'Pune, India' },
            'ahmedabad': { lat: 23.0225, lon: 72.5714, name: 'Ahmedabad, India' },
            'jaipur': { lat: 26.9124, lon: 75.7873, name: 'Jaipur, India' },
            'madurai': { lat: 9.9252, lon: 78.1198, name: 'Madurai, India' },
            'kochi': { lat: 9.9312, lon: 76.2673, name: 'Kochi, India' },
            'coimbatore': { lat: 11.0168, lon: 76.9558, name: 'Coimbatore, India' },
            
            // Countries (capital cities)
            'india': { lat: 28.6139, lon: 77.2090, name: 'New Delhi, India' },
            'usa': { lat: 38.9072, lon: -77.0369, name: 'Washington DC, USA' },
            'uk': { lat: 51.5074, lon: -0.1278, name: 'London, UK' },
            'france': { lat: 48.8566, lon: 2.3522, name: 'Paris, France' },
            'japan': { lat: 35.6762, lon: 139.6503, name: 'Tokyo, Japan' },
            'australia': { lat: -35.2809, lon: 149.1300, name: 'Canberra, Australia' },
            'canada': { lat: 45.4215, lon: -75.6972, name: 'Ottawa, Canada' },
            'germany': { lat: 52.5200, lon: 13.4050, name: 'Berlin, Germany' },
            'italy': { lat: 41.9028, lon: 12.4964, name: 'Rome, Italy' },
            'spain': { lat: 40.4168, lon: -3.7038, name: 'Madrid, Spain' },
            'russia': { lat: 55.7558, lon: 37.6176, name: 'Moscow, Russia' },
            'china': { lat: 39.9042, lon: 116.4074, name: 'Beijing, China' },
            'brazil': { lat: -15.8267, lon: -47.9218, name: 'Brasília, Brazil' }
        };
        
        const searchKey = cityName.toLowerCase().trim();
        
        // Direct match
        if (cities[searchKey]) {
            return cities[searchKey];
        }
        
        // Partial match
        for (const [key, location] of Object.entries(cities)) {
            if (key.includes(searchKey) || searchKey.includes(key)) {
                return location;
            }
        }
        
        return null;
    }
    
    // Custom location functionality
    useCustomLocation() {
        const lat = parseFloat(document.getElementById('customLat').value);
        const lon = parseFloat(document.getElementById('customLon').value);
        
        if (isNaN(lat) || isNaN(lon)) {
            this.showInAppAlert('Invalid Coordinates', 'Please enter valid latitude and longitude values.');
            return;
        }
        
        if (lat < -90 || lat > 90 || lon < -180 || lon > 180) {
            this.showInAppAlert('Invalid Range', 'Latitude must be between -90 and 90, longitude between -180 and 180.');
            return;
        }
        
        this.userLocation = { lat, lon };
        this.updateLocationDisplay(lat, lon, `Custom Location (${lat.toFixed(2)}, ${lon.toFixed(2)})`);
        this.fetchWeatherData();
        
        // Clear inputs
        document.getElementById('customLat').value = '';
        document.getElementById('customLon').value = '';
    }
}

// Global map initialization function (required by Google Maps API)
function initMap() {
    // This will be called by the Google Maps API
    if (window.weatherApp && window.weatherApp.userLocation) {
        window.weatherApp.initMap();
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.weatherApp = new WeatherApp();
    
    // Request notification permission
    if ('Notification' in window && Notification.permission === 'default') {
        Notification.requestPermission();
    }
});

// Global functions for HTML onclick handlers
function searchByCity() {
    if (window.weatherApp) {
        window.weatherApp.searchByCity();
    }
}

function useCustomLocation() {
    if (window.weatherApp) {
        window.weatherApp.useCustomLocation();
    }
}

function showManualInput() {
    window.location.href = '/manual_input';
}

function showLiveWeather() {
    window.location.href = '/';
}

// Add Enter key support for city search
document.addEventListener('DOMContentLoaded', () => {
    const citySearchInput = document.getElementById('citySearch');
    if (citySearchInput) {
        citySearchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                searchByCity();
            }
        });
    }
});

// Add error notification styles
const errorStyles = `
    .error-notification {
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 1001;
        background: #dc3545;
        color: white;
        padding: 15px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        max-width: 400px;
        animation: slideInRight 0.3s ease-out;
    }
    
    .error-content {
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    .error-content button {
        background: none;
        border: none;
        color: white;
        cursor: pointer;
        padding: 5px;
        margin-left: auto;
    }
    
    @keyframes slideInRight {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
`;

// Inject error styles
const styleSheet = document.createElement('style');
styleSheet.textContent = errorStyles;
document.head.appendChild(styleSheet);

// Initialize the weather monitor when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.weatherMonitor = new WeatherMonitor();
});
