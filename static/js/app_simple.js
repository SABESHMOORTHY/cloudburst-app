// Simplified Weather App for CloudBurst Prediction
class WeatherApp {
    constructor() {
        this.userLocation = null;
        this.init();
    }
    
    init() {
        this.setupEventListeners();
        this.requestLocationOrDefault();
    }
    
    setupEventListeners() {
        // City search functionality
        const searchBtn = document.getElementById('searchBtn');
        const cityInput = document.getElementById('citySearch');
        
        if (searchBtn) {
            searchBtn.addEventListener('click', () => this.searchByCity());
        }
        
        if (cityInput) {
            cityInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.searchByCity();
                }
            });
        }
    }
    
    requestLocationOrDefault() {
        if ('geolocation' in navigator) {
            navigator.geolocation.getCurrentPosition(
                (position) => {
                    this.userLocation = {
                        latitude: position.coords.latitude,
                        longitude: position.coords.longitude
                    };
                    this.getWeatherData();
                },
                (error) => {
                    console.log('Location access denied, using default location');
                    this.useDefaultLocation();
                },
                { timeout: 5000 }
            );
        } else {
            this.useDefaultLocation();
        }
    }
    
    useDefaultLocation() {
        // Default to Delhi, India
        this.userLocation = {
            latitude: 28.6139,
            longitude: 77.2090
        };
        this.setLocationDisplay('Delhi, India');
        this.getWeatherData();
    }
    
    setLocationDisplay(locationName) {
        const locationElement = document.getElementById('selectedLocation');
        if (locationElement) {
            locationElement.textContent = locationName;
            locationElement.style.display = 'block';
        }
    }
    
    async getWeatherData() {
        if (!this.userLocation) return;
        
        try {
            const response = await fetch(`/api/weather/${this.userLocation.latitude}/${this.userLocation.longitude}`);
            const data = await response.json();
            
            if (data.success) {
                this.updateWeatherDisplay(data.weather);
                this.updateWeatherPrediction(data.prediction);
            } else {
                this.showError('Failed to get weather data');
            }
        } catch (error) {
            console.error('Weather API error:', error);
            this.showError('Unable to fetch weather data');
        }
    }
    
    updateWeatherDisplay(weather) {
        // Update basic weather info
        const tempElement = document.getElementById('currentTemp');
        const descElement = document.getElementById('weatherDescription');
        const feelsLikeElement = document.getElementById('feelsLike');
        const humidityElement = document.getElementById('humidity');
        const windElement = document.getElementById('windSpeed');
        const pressureElement = document.getElementById('pressure');
        const visibilityElement = document.getElementById('visibility');
        
        if (tempElement) tempElement.textContent = Math.round(weather.main.temp);
        if (descElement) descElement.textContent = weather.weather[0].description;
        if (feelsLikeElement) feelsLikeElement.textContent = Math.round(weather.main.feels_like) + '°C';
        if (humidityElement) humidityElement.textContent = weather.main.humidity + '%';
        if (windElement) windElement.textContent = Math.round(weather.wind.speed * 3.6) + ' km/h';
        if (pressureElement) pressureElement.textContent = weather.main.pressure + ' mb';
        if (visibilityElement) visibilityElement.textContent = (weather.visibility / 1000).toFixed(1) + ' km';
    }
    
    updateWeatherPrediction(prediction) {
        if (!prediction) return;
        
        const weatherTypeElement = document.getElementById('weatherType');
        const confidenceElement = document.getElementById('confidence');
        
        // Update prediction display
        if (weatherTypeElement && prediction.prediction) {
            const predictionType = prediction.prediction;
            let displayText, color;
            
            switch(predictionType) {
                case 'cloudburst':
                    displayText = '🌩️ CLOUDBURST DETECTED';
                    color = '#dc3545';
                    break;
                case 'severe_weather':
                    displayText = '⛈️ SEVERE WEATHER';
                    color = '#fd7e14';
                    break;
                case 'moderate_weather':
                    displayText = '☁️ MODERATE WEATHER';
                    color = '#ffc107';
                    break;
                case 'normal_weather':
                    displayText = '☀️ NORMAL WEATHER';
                    color = '#28a745';
                    break;
                default:
                    displayText = '🔍 ANALYZING...';
                    color = '#6c757d';
            }
            
            weatherTypeElement.innerHTML = `<span style="color: ${color}">${displayText}</span>`;
        }
        
        // Update confidence
        if (confidenceElement && prediction.confidence) {
            confidenceElement.textContent = Math.round(prediction.confidence * 100) + '%';
        }
        
        // Update risk assessment
        this.updateRiskAssessment(prediction);
    }
    
    updateRiskAssessment(prediction) {
        const riskLevelElement = document.getElementById('riskLevel');
        
        if (riskLevelElement && prediction.risk_level) {
            const level = prediction.risk_level;
            const indicator = riskLevelElement.querySelector('.risk-indicator');
            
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
    
    async searchByCity() {
        const cityInput = document.getElementById('citySearch');
        if (!cityInput || !cityInput.value.trim()) return;
        
        const cityName = cityInput.value.trim();
        
        try {
            const response = await fetch(`/api/geocode/${encodeURIComponent(cityName)}`);
            const data = await response.json();
            
            if (data.success && data.coordinates) {
                this.userLocation = {
                    latitude: data.coordinates.lat,
                    longitude: data.coordinates.lon
                };
                
                this.setLocationDisplay(data.location_name || cityName);
                this.getWeatherData();
                cityInput.value = '';
            } else {
                this.showError('City not found. Please try a different name.');
            }
        } catch (error) {
            console.error('Geocoding error:', error);
            this.showError('Unable to search for city');
        }
    }
    
    showError(message) {
        // Simple error display
        const errorDiv = document.createElement('div');
        errorDiv.className = 'alert alert-danger';
        errorDiv.textContent = message;
        errorDiv.style.position = 'fixed';
        errorDiv.style.top = '20px';
        errorDiv.style.right = '20px';
        errorDiv.style.zIndex = '9999';
        
        document.body.appendChild(errorDiv);
        
        setTimeout(() => {
            if (errorDiv.parentNode) {
                errorDiv.parentNode.removeChild(errorDiv);
            }
        }, 5000);
    }
}

// Global functions for HTML onclick handlers
function searchByCity() {
    if (window.weatherApp) {
        window.weatherApp.searchByCity();
    }
}

function showManualInput() {
    window.location.href = '/manual_input';
}

function showLiveWeather() {
    window.location.href = '/';
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.weatherApp = new WeatherApp();
});
