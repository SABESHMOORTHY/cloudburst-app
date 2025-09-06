// Manual Weather Input JavaScript
class ManualWeatherInput {
    constructor() {
        this.initializeForm();
        this.setupEventListeners();
    }

    initializeForm() {
        this.form = document.getElementById('manualWeatherForm');
        this.resultsCard = document.getElementById('resultsCard');
    }

    setupEventListeners() {
        this.form.addEventListener('submit', (e) => {
            e.preventDefault();
            this.analyzeWeather();
        });
    }

    loadPresetData(type) {
        const presets = {
            normal: {
                temperature: 22.5,
                humidity: 65,
                pressure: 1018,
                windSpeed: 3.2,
                visibility: 18.5,
                weatherCondition: 'Clear'
            },
            cloudburst: {
                temperature: 16.8,
                humidity: 95,
                pressure: 1005,
                windSpeed: 8.5,
                visibility: 4.2,
                weatherCondition: 'Thunderstorm'
            }
        };

        const preset = presets[type];
        if (preset) {
            document.getElementById('temperature').value = preset.temperature;
            document.getElementById('humidity').value = preset.humidity;
            document.getElementById('pressure').value = preset.pressure;
            document.getElementById('windSpeed').value = preset.windSpeed;
            document.getElementById('visibility').value = preset.visibility;
            document.getElementById('weatherCondition').value = preset.weatherCondition;

            // Show notification
            this.showNotification(`Loaded ${type} weather preset data`, 'success');
        }
    }

    async analyzeWeather() {
        const formData = new FormData(this.form);
        const weatherData = {
            temperature: parseFloat(formData.get('temperature')),
            humidity: parseInt(formData.get('humidity')),
            pressure: parseInt(formData.get('pressure')),
            windSpeed: parseFloat(formData.get('windSpeed')),
            visibility: parseFloat(formData.get('visibility')),
            weatherCondition: formData.get('weatherCondition')
        };

        // Validate data
        if (!this.validateWeatherData(weatherData)) {
            return;
        }

        // Show loading state
        this.showLoadingState();

        try {
            // Send data to backend for analysis
            const response = await fetch('/analyze_manual_weather', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(weatherData)
            });

            if (response.ok) {
                const result = await response.json();
                this.displayResults(result, weatherData);
            } else {
                throw new Error('Analysis failed');
            }
        } catch (error) {
            console.error('Error analyzing weather:', error);
            this.showError('Failed to analyze weather data. Please try again.');
        }
    }

    validateWeatherData(data) {
        const validations = [
            { field: 'temperature', min: -50, max: 60, name: 'Temperature' },
            { field: 'humidity', min: 0, max: 100, name: 'Humidity' },
            { field: 'pressure', min: 900, max: 1100, name: 'Pressure' },
            { field: 'windSpeed', min: 0, max: 50, name: 'Wind Speed' },
            { field: 'visibility', min: 0, max: 50, name: 'Visibility' }
        ];

        for (const validation of validations) {
            const value = data[validation.field];
            if (isNaN(value) || value < validation.min || value > validation.max) {
                this.showError(`${validation.name} must be between ${validation.min} and ${validation.max}`);
                return false;
            }
        }

        if (!data.weatherCondition) {
            this.showError('Please select a weather condition');
            return false;
        }

        return true;
    }

    showLoadingState() {
        this.resultsCard.style.display = 'block';
        document.getElementById('predictionTitle').textContent = 'Analyzing Weather Data...';
        document.getElementById('predictionDescription').textContent = 'Processing parameters and calculating prediction...';
        document.getElementById('confidenceValue').textContent = '--';
        document.getElementById('confidenceFill').style.width = '0%';
    }

    displayResults(result, inputData) {
        // Update prediction display
        const predictionIcon = document.querySelector('.prediction-icon i');
        const predictionTitle = document.getElementById('predictionTitle');
        const predictionDescription = document.getElementById('predictionDescription');
        const confidenceValue = document.getElementById('confidenceValue');
        const confidenceFill = document.getElementById('confidenceFill');

        // Determine weather type and styling
        let weatherType, icon, description, color;
        
        if (result.prediction === 'cloudburst' || result.risk_level === 'severe' || result.risk_level === 'extreme') {
            weatherType = 'CLOUDBURST DETECTED';
            icon = 'fas fa-cloud-bolt';
            description = 'High probability of cloudburst conditions detected. Immediate precautions recommended.';
            color = '#dc3545';
        } else if (result.risk_level === 'moderate') {
            weatherType = 'MODERATE WEATHER';
            icon = 'fas fa-cloud';
            description = 'Moderate weather conditions with some risk factors present.';
            color = '#ffc107';
        } else {
            weatherType = 'NORMAL WEATHER';
            icon = 'fas fa-sun';
            description = 'Normal weather conditions detected. No immediate concerns.';
            color = '#28a745';
        }

        // Update UI
        predictionIcon.className = icon;
        predictionIcon.style.color = color;
        predictionTitle.textContent = weatherType;
        predictionTitle.style.color = color;
        predictionDescription.textContent = description;
        
        const confidence = Math.round(result.confidence * 100);
        confidenceValue.textContent = `${confidence}%`;
        confidenceFill.style.width = `${confidence}%`;
        confidenceFill.style.backgroundColor = color;

        // Update analysis details
        this.updateAnalysisDetails(result, inputData);
        
        // Update recommendations
        this.updateRecommendations(result, weatherType);

        // Scroll to results
        this.resultsCard.scrollIntoView({ behavior: 'smooth' });
    }

    updateAnalysisDetails(result, inputData) {
        const analysisGrid = document.getElementById('analysisGrid');
        
        const analysisItems = [
            { label: 'Temperature', value: `${inputData.temperature}°C`, status: this.getParameterStatus('temperature', inputData.temperature) },
            { label: 'Humidity', value: `${inputData.humidity}%`, status: this.getParameterStatus('humidity', inputData.humidity) },
            { label: 'Pressure', value: `${inputData.pressure} hPa`, status: this.getParameterStatus('pressure', inputData.pressure) },
            { label: 'Wind Speed', value: `${inputData.windSpeed} m/s`, status: this.getParameterStatus('windSpeed', inputData.windSpeed) },
            { label: 'Visibility', value: `${inputData.visibility} km`, status: this.getParameterStatus('visibility', inputData.visibility) },
            { label: 'Condition', value: inputData.weatherCondition, status: this.getParameterStatus('condition', inputData.weatherCondition) }
        ];

        analysisGrid.innerHTML = analysisItems.map(item => `
            <div class="analysis-item ${item.status}">
                <div class="analysis-label">${item.label}</div>
                <div class="analysis-value">${item.value}</div>
                <div class="analysis-status">
                    <i class="fas fa-${item.status === 'high-risk' ? 'exclamation-triangle' : item.status === 'moderate-risk' ? 'exclamation-circle' : 'check-circle'}"></i>
                </div>
            </div>
        `).join('');
    }

    getParameterStatus(parameter, value) {
        const riskThresholds = {
            temperature: { high: [35, Infinity, -Infinity, 0], moderate: [30, 35, 0, 5] },
            humidity: { high: [90, 100], moderate: [80, 90] },
            pressure: { high: [900, 1010], moderate: [1010, 1015] },
            windSpeed: { high: [15, Infinity], moderate: [10, 15] },
            visibility: { high: [0, 5], moderate: [5, 10] },
            condition: { high: ['Thunderstorm'], moderate: ['Rain', 'Snow'] }
        };

        const thresholds = riskThresholds[parameter];
        if (!thresholds) return 'normal';

        if (parameter === 'condition') {
            if (thresholds.high.includes(value)) return 'high-risk';
            if (thresholds.moderate.includes(value)) return 'moderate-risk';
            return 'normal';
        }

        // Numeric parameters
        if (this.isInRange(value, thresholds.high)) return 'high-risk';
        if (this.isInRange(value, thresholds.moderate)) return 'moderate-risk';
        return 'normal';
    }

    isInRange(value, range) {
        if (range.length === 2) {
            return value >= range[0] && value <= range[1];
        }
        // Handle multiple ranges
        for (let i = 0; i < range.length; i += 2) {
            if (value >= range[i] && value <= range[i + 1]) {
                return true;
            }
        }
        return false;
    }

    updateRecommendations(result, weatherType) {
        const recommendations = document.getElementById('recommendations');
        let recommendationList = [];

        if (weatherType === 'CLOUDBURST DETECTED') {
            recommendationList = [
                'Seek immediate shelter in a sturdy building',
                'Avoid outdoor activities and travel',
                'Stay away from flood-prone areas',
                'Keep emergency supplies ready',
                'Monitor weather updates continuously'
            ];
        } else if (weatherType === 'MODERATE WEATHER') {
            recommendationList = [
                'Monitor weather conditions closely',
                'Be prepared for changing conditions',
                'Avoid unnecessary outdoor exposure',
                'Keep emergency contacts handy'
            ];
        } else {
            recommendationList = [
                'Weather conditions are normal',
                'Safe for outdoor activities',
                'Continue regular monitoring',
                'Enjoy the pleasant weather'
            ];
        }

        recommendations.innerHTML = `
            <h4>Recommendations</h4>
            <ul class="recommendation-list">
                ${recommendationList.map(rec => `<li><i class="fas fa-check-circle"></i> ${rec}</li>`).join('')}
            </ul>
        `;
    }

    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.innerHTML = `
            <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
            <span>${message}</span>
        `;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }

    showError(message) {
        this.showNotification(message, 'error');
    }
}

// Global functions for HTML onclick handlers
function loadPresetData(type) {
    if (window.manualWeatherInput) {
        window.manualWeatherInput.loadPresetData(type);
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.manualWeatherInput = new ManualWeatherInput();
});
