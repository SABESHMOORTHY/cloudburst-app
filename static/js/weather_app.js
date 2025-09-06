// Clean Weather Application JavaScript
class WeatherApplication {
    constructor() {
        this.socket = null;
        this.currentLocation = null;
        this.hourlyChart = null;
        
        this.init();
    }
    
    init() {
        this.initSocketConnection();
        this.setupEventListeners();
        this.requestLocationPermission();
    }
    
    initSocketConnection() {
        this.socket = io();
        
        this.socket.on('connect', () => {
            console.log('Connected to weather service');
        });
        
        this.socket.on('disconnect', () => {
            console.log('Disconnected from weather service');
        });
    }
    
    setupEventListeners() {
        // Location controls
        document.getElementById('locationBtn').addEventListener('click', () => {
            this.getCurrentLocation();
        });
        
        document.getElementById('searchBtn').addEventListener('click', () => {
            this.searchCity();
        });
        
        document.getElementById('clearBtn').addEventListener('click', () => {
            this.clearSearch();
        });
        
        const cityInput = document.getElementById('cityInput');
        
        cityInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.searchCity();
            }
        });
        
        // Real-time search suggestions
        cityInput.addEventListener('input', (e) => {
            this.handleSearchInput(e.target.value);
        });
        
        // Hide suggestions when clicking outside
        document.addEventListener('click', (e) => {
            if (!e.target.closest('.search-container')) {
                this.hideSuggestions();
            }
        });
        
        // Popular location chips
        document.querySelectorAll('.location-chip').forEach(chip => {
            chip.addEventListener('click', (e) => {
                const cityName = e.target.dataset.city;
                this.selectLocation(cityName);
            });
        });
        
        // Forecast tabs
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.switchForecastTab(e.target.dataset.tab);
            });
        });
    }
    
    requestLocationPermission() {
        if ('geolocation' in navigator) {
            this.getCurrentLocation();
        } else {
            this.showError('Geolocation is not supported by this browser');
        }
    }
    
    getCurrentLocation() {
        if ('geolocation' in navigator) {
            navigator.geolocation.getCurrentPosition(
                (position) => {
                    this.currentLocation = {
                        lat: position.coords.latitude,
                        lon: position.coords.longitude
                    };
                    this.updateLocationDisplay();
                    this.loadWeatherData();
                },
                (error) => {
                    this.handleLocationError(error);
                },
                {
                    enableHighAccuracy: true,
                    timeout: 10000,
                    maximumAge: 300000
                }
            );
        }
    }
    
    handleLocationError(error) {
        let message = 'Unable to get your location. ';
        switch(error.code) {
            case error.PERMISSION_DENIED:
                message += 'Please allow location access or search for a city manually.';
                break;
            case error.POSITION_UNAVAILABLE:
                message += 'Location information is unavailable.';
                break;
            case error.TIMEOUT:
                message += 'Location request timed out.';
                break;
        }
        this.showError(message);
    }
    
    async updateLocationDisplay() {
        if (this.currentLocation) {
            try {
                const response = await fetch(`/api/location/reverse?lat=${this.currentLocation.lat}&lon=${this.currentLocation.lon}`);
                const data = await response.json();
                document.getElementById('currentLocation').innerHTML = 
                    `<i class="fas fa-map-marker-alt"></i> ${data.location}`;
            } catch (error) {
                document.getElementById('currentLocation').innerHTML = 
                    `<i class="fas fa-map-marker-alt"></i> ${this.currentLocation.lat.toFixed(2)}, ${this.currentLocation.lon.toFixed(2)}`;
            }
        }
    }
    
    async handleSearchInput(query) {
        if (query.length < 2) {
            this.hideSuggestions();
            return;
        }
        
        try {
            const response = await fetch(`/api/cities/search?q=${encodeURIComponent(query)}`);
            const cities = await response.json();
            this.showSuggestions(cities);
        } catch (error) {
            console.error('Error fetching suggestions:', error);
        }
    }
    
    showSuggestions(cities) {
        const suggestionsContainer = document.getElementById('searchSuggestions');
        
        if (cities.length === 0) {
            this.hideSuggestions();
            return;
        }
        
        suggestionsContainer.innerHTML = cities.slice(0, 5).map(city => `
            <div class="suggestion-item" data-lat="${city.lat}" data-lon="${city.lon}" data-name="${city.name}, ${city.country}">
                <div class="suggestion-main">${city.name}</div>
                <div class="suggestion-sub">${city.state ? city.state + ', ' : ''}${city.country}</div>
            </div>
        `).join('');
        
        // Add click listeners to suggestions
        suggestionsContainer.querySelectorAll('.suggestion-item').forEach(item => {
            item.addEventListener('click', () => {
                this.selectLocationFromSuggestion(item);
            });
        });
        
        suggestionsContainer.style.display = 'block';
    }
    
    hideSuggestions() {
        document.getElementById('searchSuggestions').style.display = 'none';
    }
    
    selectLocationFromSuggestion(item) {
        const lat = parseFloat(item.dataset.lat);
        const lon = parseFloat(item.dataset.lon);
        const name = item.dataset.name;
        
        this.currentLocation = { lat, lon, name };
        document.getElementById('cityInput').value = name;
        document.getElementById('currentLocation').innerHTML = 
            `<i class="fas fa-map-marker-alt"></i> ${name}`;
        
        this.hideSuggestions();
        this.loadWeatherData();
    }
    
    selectLocation(cityName) {
        document.getElementById('cityInput').value = cityName;
        this.searchCity();
    }
    
    clearSearch() {
        document.getElementById('cityInput').value = '';
        document.getElementById('currentLocation').innerHTML = '';
        this.hideSuggestions();
        this.currentLocation = null;
        
        // Clear weather displays
        document.getElementById('currentWeather').innerHTML = 
            '<div class="loading"><i class="fas fa-info-circle"></i> Select a location to view weather data</div>';
        document.getElementById('riskAssessment').innerHTML = 
            '<div class="loading"><i class="fas fa-info-circle"></i> Select a location for risk assessment</div>';
        document.getElementById('alertsContainer').innerHTML = `
            <div class="alert alert-info">
                <i class="fas fa-info-circle"></i>
                <span>Select a location to monitor weather conditions</span>
            </div>
        `;
    }

    async searchCity() {
        const cityName = document.getElementById('cityInput').value.trim();
        if (!cityName) return;
        
        try {
            // Search for the city first
            const searchResponse = await fetch(`/api/cities/search?q=${encodeURIComponent(cityName)}`);
            const cities = await searchResponse.json();
            
            if (cities.length > 0) {
                const city = cities[0];
                this.currentLocation = {
                    lat: city.lat,
                    lon: city.lon,
                    name: `${city.name}, ${city.country}`
                };
                
                document.getElementById('currentLocation').innerHTML = 
                    `<i class="fas fa-map-marker-alt"></i> ${this.currentLocation.name}`;
                
                this.hideSuggestions();
                this.loadWeatherData();
            } else {
                this.showError('Location not found. Please try a different name or select from suggestions.');
            }
        } catch (error) {
            this.showError('Error searching for location');
        }
    }
    
    async loadWeatherData() {
        if (!this.currentLocation) return;
        
        try {
            // Load current weather
            await this.loadCurrentWeather();
            
            // Load forecast
            await this.loadForecast();
            
        } catch (error) {
            this.showError('Error loading weather data');
        }
    }
    
    async loadCurrentWeather() {
        const params = new URLSearchParams({
            lat: this.currentLocation.lat,
            lon: this.currentLocation.lon
        });
        
        const response = await fetch(`/api/weather/current?${params}`);
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        this.displayCurrentWeather(data.weather);
        this.displayRiskAssessment(data.risk_assessment);
        this.displayAlerts(data.severe_weather, data.risk_assessment);
    }
    
    displayCurrentWeather(weather) {
        const container = document.getElementById('currentWeather');
        const main = weather.main;
        const weatherInfo = weather.weather[0];
        const wind = weather.wind;
        
        // Get weather icon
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
        
        const iconClass = iconMap[weatherInfo.icon] || 'fas fa-cloud';
        
        container.innerHTML = `
            <div class="current-weather">
                <div class="weather-icon">
                    <i class="${iconClass}" style="color: #74b9ff;"></i>
                </div>
                <div class="temperature">${Math.round(main.temp)}°C</div>
                <div class="weather-description">${weatherInfo.description}</div>
                <div class="feels-like">Feels like ${Math.round(main.feels_like)}°C</div>
                
                <div class="weather-details">
                    <div class="detail-item">
                        <i class="fas fa-tint"></i>
                        <span>Humidity: ${main.humidity}%</span>
                    </div>
                    <div class="detail-item">
                        <i class="fas fa-wind"></i>
                        <span>Wind: ${Math.round(wind.speed * 3.6)} km/h</span>
                    </div>
                    <div class="detail-item">
                        <i class="fas fa-compress-arrows-alt"></i>
                        <span>Pressure: ${main.pressure} hPa</span>
                    </div>
                    <div class="detail-item">
                        <i class="fas fa-eye"></i>
                        <span>Visibility: ${weather.visibility ? (weather.visibility/1000).toFixed(1) : 'N/A'} km</span>
                    </div>
                </div>
            </div>
        `;
    }
    
    displayRiskAssessment(risk) {
        const container = document.getElementById('riskAssessment');
        
        container.innerHTML = `
            <div class="risk-assessment">
                <div class="risk-indicator risk-${risk.risk_level.toLowerCase()}" style="background-color: ${risk.risk_color}">
                    ${risk.risk_level.toUpperCase()}<br>
                    <small>${risk.risk_score}/${risk.max_score}</small>
                </div>
                <div class="risk-description">
                    <strong>Cloud Burst Risk: ${risk.risk_level}</strong>
                    <div class="risk-factors">
                        ${risk.factors.length > 0 ? 
                            risk.factors.map(factor => `<div class="risk-factor">${factor}</div>`).join('') :
                            '<div class="risk-factor">No significant risk factors detected</div>'
                        }
                    </div>
                </div>
            </div>
        `;
    }
    
    displayAlerts(severeWeather, riskAssessment) {
        const container = document.getElementById('alertsContainer');
        const alerts = [];
        
        // Cloud burst risk alerts
        if (riskAssessment.risk_level === 'High') {
            alerts.push({
                type: 'high',
                icon: 'fas fa-exclamation-triangle',
                message: 'HIGH CLOUD BURST RISK: Stay indoors and avoid travel if possible.'
            });
        } else if (riskAssessment.risk_level === 'Medium') {
            alerts.push({
                type: 'medium',
                icon: 'fas fa-exclamation-circle',
                message: 'MEDIUM CLOUD BURST RISK: Monitor weather conditions closely.'
            });
        }
        
        // Severe weather alerts
        severeWeather.forEach(condition => {
            alerts.push({
                type: condition.severity === 'High' ? 'high' : 'medium',
                icon: 'fas fa-bolt',
                message: `${condition.type.toUpperCase()}: ${condition.description}`
            });
        });
        
        if (alerts.length === 0) {
            container.innerHTML = `
                <div class="alert alert-info">
                    <i class="fas fa-info-circle"></i>
                    <span>No active weather alerts. Conditions are normal.</span>
                </div>
            `;
        } else {
            container.innerHTML = alerts.map(alert => `
                <div class="alert alert-${alert.type}">
                    <i class="${alert.icon}"></i>
                    <span>${alert.message}</span>
                </div>
            `).join('');
        }
    }
    
    async loadForecast() {
        const params = new URLSearchParams({
            lat: this.currentLocation.lat,
            lon: this.currentLocation.lon
        });
        
        const response = await fetch(`/api/weather/forecast?${params}`);
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        this.displayHourlyForecast(data.forecast);
        this.displayDailyForecast(data.forecast);
    }
    
    displayHourlyForecast(forecast) {
        const hourlyData = forecast.list.slice(0, 8); // Next 24 hours (3-hour intervals)
        
        const labels = hourlyData.map(item => {
            const date = new Date(item.dt * 1000);
            return date.getHours() + ':00';
        });
        
        const temperatures = hourlyData.map(item => item.main.temp);
        const humidity = hourlyData.map(item => item.main.humidity);
        
        const ctx = document.getElementById('hourlyChart').getContext('2d');
        
        if (this.hourlyChart) {
            this.hourlyChart.destroy();
        }
        
        this.hourlyChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Temperature (°C)',
                    data: temperatures,
                    borderColor: '#74b9ff',
                    backgroundColor: 'rgba(116, 185, 255, 0.1)',
                    tension: 0.4,
                    yAxisID: 'y'
                }, {
                    label: 'Humidity (%)',
                    data: humidity,
                    borderColor: '#00b894',
                    backgroundColor: 'rgba(0, 184, 148, 0.1)',
                    tension: 0.4,
                    yAxisID: 'y1'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        title: {
                            display: true,
                            text: 'Temperature (°C)'
                        }
                    },
                    y1: {
                        type: 'linear',
                        display: true,
                        position: 'right',
                        title: {
                            display: true,
                            text: 'Humidity (%)'
                        },
                        grid: {
                            drawOnChartArea: false,
                        },
                    }
                }
            }
        });
    }
    
    displayDailyForecast(forecast) {
        const container = document.getElementById('dailyForecast');
        
        // Group by day (take one forecast per day)
        const dailyData = [];
        const processedDays = new Set();
        
        forecast.list.forEach(item => {
            const date = new Date(item.dt * 1000);
            const dayKey = date.toDateString();
            
            if (!processedDays.has(dayKey) && dailyData.length < 7) {
                dailyData.push(item);
                processedDays.add(dayKey);
            }
        });
        
        container.innerHTML = dailyData.map(item => {
            const date = new Date(item.dt * 1000);
            const dayName = date.toLocaleDateString('en', { weekday: 'short' });
            const weather = item.weather[0];
            
            return `
                <div class="forecast-item">
                    <div><strong>${dayName}</strong></div>
                    <div><i class="fas fa-thermometer-half"></i> ${Math.round(item.main.temp)}°C</div>
                    <div><i class="fas fa-tint"></i> ${item.main.humidity}%</div>
                    <div style="font-size: 0.9em;">${weather.description}</div>
                </div>
            `;
        }).join('');
    }
    
    switchForecastTab(tab) {
        // Update tab buttons
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tab}"]`).classList.add('active');
        
        // Update content
        document.querySelectorAll('.forecast-content').forEach(content => {
            content.classList.remove('active');
        });
        
        if (tab === '24h') {
            document.getElementById('forecast24h').classList.add('active');
        } else {
            document.getElementById('forecast7d').classList.add('active');
        }
    }
    
    showError(message) {
        const alertsContainer = document.getElementById('alertsContainer');
        alertsContainer.innerHTML = `
            <div class="alert alert-high">
                <i class="fas fa-exclamation-triangle"></i>
                <span>${message}</span>
            </div>
        `;
    }
}

// Initialize the application when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new WeatherApplication();
});
