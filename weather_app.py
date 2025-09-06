#!/usr/bin/env python3
"""
Clean Weather Application with Cloud Burst Risk Assessment
Features: Normal Weather Check, Risk Assessment, Predictions, Alerts, Location Handling
"""

from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import requests
import json
import os
from datetime import datetime, timedelta
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'weather_app_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*")

class WeatherApp:
    def __init__(self):
        self.api_key = os.getenv('OPENWEATHER_API_KEY', 'your_api_key_here')
        self.base_url = "http://api.openweathermap.org/data/2.5"
        self.forecast_url = "http://api.openweathermap.org/data/2.5/forecast"
        self.geocoding_url = "http://api.openweathermap.org/geo/1.0"
        
    def get_current_weather(self, lat=None, lon=None, city=None):
        """Get current weather data by coordinates or city name"""
        try:
            if lat and lon:
                url = f"{self.base_url}/weather?lat={lat}&lon={lon}&appid={self.api_key}&units=metric"
            elif city:
                url = f"{self.base_url}/weather?q={city}&appid={self.api_key}&units=metric"
            else:
                return None
            
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching weather data: {e}")
            return None
    
    def get_weather_forecast(self, lat=None, lon=None, city=None):
        """Get 5-day weather forecast"""
        try:
            if lat and lon:
                url = f"{self.forecast_url}?lat={lat}&lon={lon}&appid={self.api_key}&units=metric"
            elif city:
                url = f"{self.forecast_url}?q={city}&appid={self.api_key}&units=metric"
            else:
                return None
            
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching forecast data: {e}")
            return None
    
    def search_cities(self, query):
        """Search for cities by name"""
        try:
            url = f"{self.geocoding_url}/direct?q={query}&limit=5&appid={self.api_key}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error searching cities: {e}")
            return []
    
    def reverse_geocode(self, lat, lon):
        """Get location name from coordinates"""
        try:
            url = f"{self.geocoding_url}/reverse?lat={lat}&lon={lon}&limit=1&appid={self.api_key}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            if data:
                location = data[0]
                return f"{location.get('name', '')}, {location.get('country', '')}"
            return f"{lat:.2f}, {lon:.2f}"
        except Exception as e:
            print(f"Error in reverse geocoding: {e}")
            return f"{lat:.2f}, {lon:.2f}"
    
    def assess_cloudburst_risk(self, weather_data, forecast_data=None):
        """Assess cloud burst risk based on weather conditions"""
        if not weather_data:
            return {'risk_level': 'Unknown', 'risk_score': 0, 'factors': []}
        
        risk_score = 0
        risk_factors = []
        
        # Current weather analysis
        main = weather_data.get('main', {})
        weather = weather_data.get('weather', [{}])[0]
        wind = weather_data.get('wind', {})
        rain = weather_data.get('rain', {})
        
        # Humidity factor (0-30 points)
        humidity = main.get('humidity', 0)
        if humidity > 90:
            risk_score += 30
            risk_factors.append(f"Very high humidity ({humidity}%)")
        elif humidity > 80:
            risk_score += 20
            risk_factors.append(f"High humidity ({humidity}%)")
        elif humidity > 70:
            risk_score += 10
            risk_factors.append(f"Moderate humidity ({humidity}%)")
        
        # Pressure factor (0-25 points)
        pressure = main.get('pressure', 1013)
        if pressure < 1000:
            risk_score += 25
            risk_factors.append(f"Very low pressure ({pressure} hPa)")
        elif pressure < 1005:
            risk_score += 15
            risk_factors.append(f"Low pressure ({pressure} hPa)")
        elif pressure < 1010:
            risk_score += 8
            risk_factors.append(f"Below normal pressure ({pressure} hPa)")
        
        # Wind speed factor (0-20 points)
        wind_speed = wind.get('speed', 0) * 3.6  # Convert to km/h
        if wind_speed > 50:
            risk_score += 20
            risk_factors.append(f"Very strong winds ({wind_speed:.1f} km/h)")
        elif wind_speed > 30:
            risk_score += 15
            risk_factors.append(f"Strong winds ({wind_speed:.1f} km/h)")
        elif wind_speed > 20:
            risk_score += 8
            risk_factors.append(f"Moderate winds ({wind_speed:.1f} km/h)")
        
        # Precipitation factor (0-25 points)
        rain_1h = rain.get('1h', 0)
        if rain_1h > 20:
            risk_score += 25
            risk_factors.append(f"Heavy rainfall ({rain_1h} mm/h)")
        elif rain_1h > 10:
            risk_score += 15
            risk_factors.append(f"Moderate rainfall ({rain_1h} mm/h)")
        elif rain_1h > 5:
            risk_score += 8
            risk_factors.append(f"Light rainfall ({rain_1h} mm/h)")
        
        # Weather condition factor (0-15 points)
        condition = weather.get('main', '').lower()
        if 'thunderstorm' in condition:
            risk_score += 15
            risk_factors.append("Thunderstorm conditions")
        elif 'rain' in condition:
            risk_score += 8
            risk_factors.append("Rainy conditions")
        elif 'drizzle' in condition:
            risk_score += 5
            risk_factors.append("Drizzle conditions")
        
        # Temperature factor (0-10 points)
        temp = main.get('temp', 20)
        if 15 <= temp <= 30:  # Optimal range for cloud burst
            risk_score += 10
            risk_factors.append(f"Temperature in cloud burst range ({temp}°C)")
        
        # Determine risk level
        if risk_score >= 70:
            risk_level = 'High'
            risk_color = '#dc3545'  # Red
        elif risk_score >= 40:
            risk_level = 'Medium'
            risk_color = '#ffc107'  # Yellow
        else:
            risk_level = 'Low'
            risk_color = '#28a745'  # Green
        
        return {
            'risk_level': risk_level,
            'risk_score': risk_score,
            'risk_color': risk_color,
            'factors': risk_factors,
            'max_score': 125
        }
    
    def analyze_severe_weather(self, weather_data, forecast_data=None):
        """Analyze for severe weather conditions"""
        severe_conditions = []
        
        if not weather_data:
            return severe_conditions
        
        main = weather_data.get('main', {})
        weather = weather_data.get('weather', [{}])[0]
        wind = weather_data.get('wind', {})
        
        # Temperature extremes
        temp = main.get('temp', 20)
        if temp > 40:
            severe_conditions.append({
                'type': 'Heat Wave',
                'severity': 'High',
                'description': f'Extreme heat ({temp}°C)'
            })
        elif temp < 0:
            severe_conditions.append({
                'type': 'Freezing',
                'severity': 'Medium',
                'description': f'Freezing temperature ({temp}°C)'
            })
        
        # Wind conditions
        wind_speed = wind.get('speed', 0) * 3.6
        if wind_speed > 60:
            severe_conditions.append({
                'type': 'Storm',
                'severity': 'High',
                'description': f'Very strong winds ({wind_speed:.1f} km/h)'
            })
        elif wind_speed > 40:
            severe_conditions.append({
                'type': 'Strong Winds',
                'severity': 'Medium',
                'description': f'Strong winds ({wind_speed:.1f} km/h)'
            })
        
        # Weather conditions
        condition = weather.get('main', '').lower()
        if 'thunderstorm' in condition:
            severe_conditions.append({
                'type': 'Thunderstorm',
                'severity': 'High',
                'description': 'Thunderstorm activity detected'
            })
        
        return severe_conditions

# Initialize weather app
weather_app = WeatherApp()

@app.route('/')
def index():
    return render_template('weather_index.html')

@app.route('/api/weather/current')
def get_current_weather():
    """Get current weather data"""
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    city = request.args.get('city')
    
    weather_data = weather_app.get_current_weather(lat, lon, city)
    if not weather_data:
        return jsonify({'error': 'Unable to fetch weather data'}), 500
    
    # Assess cloud burst risk
    risk_assessment = weather_app.assess_cloudburst_risk(weather_data)
    
    # Check for severe weather
    severe_weather = weather_app.analyze_severe_weather(weather_data)
    
    return jsonify({
        'weather': weather_data,
        'risk_assessment': risk_assessment,
        'severe_weather': severe_weather,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/weather/forecast')
def get_weather_forecast():
    """Get weather forecast"""
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    city = request.args.get('city')
    
    forecast_data = weather_app.get_weather_forecast(lat, lon, city)
    if not forecast_data:
        return jsonify({'error': 'Unable to fetch forecast data'}), 500
    
    return jsonify({
        'forecast': forecast_data,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/cities/search')
def search_cities():
    """Search for cities"""
    query = request.args.get('q', '')
    if not query:
        return jsonify([])
    
    cities = weather_app.search_cities(query)
    return jsonify(cities)

@app.route('/api/location/reverse')
def reverse_geocode():
    """Reverse geocode coordinates to location name"""
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    
    if not lat or not lon:
        return jsonify({'error': 'Coordinates required'}), 400
    
    location_name = weather_app.reverse_geocode(lat, lon)
    return jsonify({'location': location_name})

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('connected', {'status': 'Connected to weather service'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    print("🌦️  Starting Clean Weather Application...")
    print("📱 Access the application at: http://localhost:5001")
    print("🔄 Press Ctrl+C to stop the server\n")
    socketio.run(app, debug=True, host='0.0.0.0', port=5001)
