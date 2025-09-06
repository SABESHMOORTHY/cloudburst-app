from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import pickle
import requests
import json
import os
from datetime import datetime
import threading
import time
from geopy.geocoders import Nominatim
from weather_service import WeatherService
from notification_service import NotificationService
from config import Config

app = Flask(__name__)
config = Config()
app.config.from_object(config)
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize services
weather_service = WeatherService(config)
notification_service = NotificationService(config)

# Global model instance for caching
model = None

def load_model():
    """Load and cache the cloudburst prediction model with optimizations"""
    global model
    if model is None:
        try:
            import warnings
            warnings.filterwarnings('ignore')
            
            # Use faster pickle protocol and buffered reading
            with open("cbmodel.pkl", "rb") as f:
                model = pickle.load(f)
            print("Cloudburst model loaded successfully")
        except Exception as e:
            print(f"Warning: Could not load cloudburst model: {e}")
            model = None
    return model

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

class WeatherMonitor:
    def __init__(self):
        self.active_alerts = {}
        self.user_locations = {}
        self.prediction_cache = {}
        self.cache_timeout = 300  # 5 minutes cache
        self.fast_cache = {}  # Ultra-fast cache for recent predictions
        self.fast_cache_timeout = 60  # 1 minute for ultra-fast cache
        
        # Preload model at startup in background
        import threading
        threading.Thread(target=load_model, daemon=True).start()
        
    def get_weather_data(self, lat, lon):
        """Fetch weather data using enhanced weather service"""
        return weather_service.get_weather_data(lat, lon)
    
    def get_mock_weather_data(self, lat, lon):
        """Generate realistic mock weather data based on location and test scenarios"""
        import random
        from datetime import datetime
        
        # Location-specific weather patterns
        weather_patterns = {
            # India locations
            'india': {
                'temp_range': (20, 35),
                'humidity_range': (60, 90),
                'pressure_range': (1005, 1020),
                'common_weather': ['Clouds', 'Clear', 'Haze', 'Rain']
            },
            # International locations
            'temperate': {
                'temp_range': (5, 25),
                'humidity_range': (40, 80),
                'pressure_range': (1010, 1025),
                'common_weather': ['Clear', 'Clouds', 'Rain']
            },
            'tropical': {
                'temp_range': (22, 32),
                'humidity_range': (70, 95),
                'pressure_range': (1008, 1018),
                'common_weather': ['Clouds', 'Rain', 'Thunderstorm']
            }
        }
        
        # Determine location type
        if 8 <= lat <= 37 and 68 <= lon <= 97:  # India bounds
            pattern = weather_patterns['india']
            location_name = self.get_indian_city_name(lat, lon)
        elif -40 <= lat <= 70:  # Temperate zones
            pattern = weather_patterns['temperate']
            location_name = self.get_international_city_name(lat, lon)
        else:  # Tropical/other
            pattern = weather_patterns['tropical']
            location_name = f"Location {lat:.2f}, {lon:.2f}"
        
        # Generate weather based on test scenarios from memory
        test_scenarios = [
            # Severe conditions
            {'temp': 15.5, 'humidity': 95, 'pressure': 1005, 'wind_speed': 7.08, 'visibility': 5000, 'condition': 'Thunderstorm'},
            {'temp': 18.0, 'humidity': 98, 'pressure': 1000, 'wind_speed': 8.33, 'visibility': 3000, 'condition': 'Thunderstorm'},
            # Normal conditions  
            {'temp': 9.47, 'humidity': 89, 'pressure': 1015, 'wind_speed': 3.92, 'visibility': 15826, 'condition': 'Clear'},
            {'temp': 18.75, 'humidity': 65, 'pressure': 1020, 'wind_speed': 1.72, 'visibility': 20000, 'condition': 'Clear'},
            # Moderate conditions
            {'temp': 13.0, 'humidity': 88, 'pressure': 1010, 'wind_speed': 5.0, 'visibility': 12000, 'condition': 'Rain'}
        ]
        
        # Sometimes use test scenarios, sometimes generate random
        if random.random() < 0.3:  # 30% chance of test scenario
            scenario = random.choice(test_scenarios)
            return {
                'main': {
                    'temp': scenario['temp'],
                    'feels_like': scenario['temp'] - 2,
                    'humidity': int(scenario['humidity'] * 100) if scenario['humidity'] < 1 else scenario['humidity'],
                    'pressure': scenario['pressure']
                },
                'wind': {
                    'speed': scenario['wind_speed'],
                    'deg': random.randint(0, 360)
                },
                'visibility': scenario['visibility'],
                'weather': [{
                    'main': scenario['condition'],
                    'description': scenario['condition'].lower(),
                    'icon': self.get_weather_icon(scenario['condition'])
                }],
                'name': location_name
            }
        else:
            # Generate realistic random weather
            temp = random.uniform(*pattern['temp_range'])
            humidity = random.randint(*pattern['humidity_range'])
            pressure = random.randint(*pattern['pressure_range'])
            wind_speed = random.uniform(0.5, 8.0)
            visibility = random.randint(5000, 20000)
            weather_condition = random.choice(pattern['common_weather'])
            
            return {
                'main': {
                    'temp': round(temp, 1),
                    'feels_like': round(temp + random.uniform(-3, 5), 1),
                    'humidity': humidity,
                    'pressure': pressure
                },
                'wind': {
                    'speed': round(wind_speed, 1),
                    'deg': random.randint(0, 360)
                },
                'visibility': visibility,
                'weather': [{
                    'main': weather_condition,
                    'description': weather_condition.lower(),
                    'icon': self.get_weather_icon(weather_condition)
                }],
                'name': location_name
            }
    
    def get_indian_city_name(self, lat, lon):
        """Get Indian city name based on coordinates"""
        cities = {
            (28.6, 77.2): "New Delhi",
            (19.1, 72.9): "Mumbai", 
            (13.1, 80.3): "Chennai",
            (12.9, 77.6): "Bangalore",
            (22.6, 88.4): "Kolkata",
            (9.9, 78.1): "Madurai"
        }
        
        # Find closest city
        min_dist = float('inf')
        closest_city = "India"
        
        for (city_lat, city_lon), name in cities.items():
            dist = ((lat - city_lat) ** 2 + (lon - city_lon) ** 2) ** 0.5
            if dist < min_dist:
                min_dist = dist
                closest_city = name
        
        return closest_city
    
    def get_international_city_name(self, lat, lon):
        """Get international city name based on coordinates"""
        cities = {
            (40.7, -74.0): "New York",
            (51.5, -0.1): "London",
            (35.7, 139.7): "Tokyo",
            (-33.9, 151.2): "Sydney",
            (48.9, 2.4): "Paris"
        }
        
        # Find closest city
        min_dist = float('inf')
        closest_city = f"Location {lat:.1f}, {lon:.1f}"
        
        for (city_lat, city_lon), name in cities.items():
            dist = ((lat - city_lat) ** 2 + (lon - city_lon) ** 2) ** 0.5
            if dist < min_dist:
                min_dist = dist
                closest_city = name
        
        return closest_city
    
    def get_weather_icon(self, condition):
        """Get weather icon code based on condition"""
        icon_map = {
            'Clear': '01d',
            'Clouds': '03d', 
            'Rain': '10d',
            'Thunderstorm': '11d',
            'Haze': '50d'
        }
        return icon_map.get(condition, '01d')
    
    def predict_weather_type(self, weather_data):
        """Comprehensive weather prediction including cloudburst detection"""
        if not weather_data:
            return {'prediction': 'unknown', 'risk_level': 'unknown', 'confidence': 0}
        
        try:
            # Extract weather parameters
            temp = weather_data.get('main', {}).get('temp', 20)
            feels_like = weather_data.get('main', {}).get('feels_like', temp)
            humidity = weather_data.get('main', {}).get('humidity', 50) / 100.0
            wind_speed = weather_data.get('wind', {}).get('speed', 0)
            pressure = weather_data.get('main', {}).get('pressure', 1013)
            visibility = weather_data.get('visibility', 10000) / 1000.0  # Convert to km
            weather_condition = weather_data.get('weather', [{}])[0].get('main', 'Unknown')
            
            # Enhanced weather analysis
            weather_analysis = self.analyze_weather_conditions(
                temp, humidity, wind_speed, pressure, visibility, weather_condition
            )
            
            return weather_analysis
            
        except Exception as e:
            print(f"Error in weather prediction: {e}")
            return {'prediction': 'unknown', 'risk_level': 'unknown', 'confidence': 0}
    
    def predict_cloudburst(self, weather_data):
        """Ultra-fast cloudburst prediction with multi-level caching"""
        if not weather_data:
            return {'prediction': 'unknown', 'risk_level': 'unknown', 'confidence': 0}
        
        try:
            # Extract parameters once
            main_data = weather_data.get('main', {})
            temp = main_data.get('temp', 20)
            humidity = main_data.get('humidity', 50) / 100.0
            wind_speed = weather_data.get('wind', {}).get('speed', 0)
            pressure = main_data.get('pressure', 1013)
            visibility = weather_data.get('visibility', 10000) / 1000.0
            condition = weather_data.get('weather', [{}])[0].get('main', 'Unknown')
            
            # Create optimized cache key
            cache_key = f"{temp:.1f}_{humidity:.2f}_{wind_speed:.1f}_{pressure:.0f}_{condition}"
            current_time = time.time()
            
            # Check ultra-fast cache first (1 minute)
            if cache_key in self.fast_cache:
                cached_result, cache_time = self.fast_cache[cache_key]
                if current_time - cache_time < self.fast_cache_timeout:
                    return cached_result
            
            # Check regular cache (5 minutes)
            if cache_key in self.prediction_cache:
                cached_result, cache_time = self.prediction_cache[cache_key]
                if current_time - cache_time < self.cache_timeout:
                    # Store in fast cache for even quicker access
                    self.fast_cache[cache_key] = (cached_result, current_time)
                    return cached_result
            
            # Simple binary prediction
            prediction_result = self.simple_prediction(temp, humidity, wind_speed, pressure, visibility, condition)
            
            # Store in both caches
            self.fast_cache[cache_key] = (prediction_result, current_time)
            self.prediction_cache[cache_key] = (prediction_result, current_time)
            
            # Periodic cache cleanup (less frequent)
            if len(self.prediction_cache) > 50:
                self.clean_cache(current_time)
            
            return prediction_result
            
        except Exception as e:
            print(f"Error in prediction: {e}")
            return {'prediction': 'unknown', 'risk_level': 'unknown', 'confidence': 0}
    
    def ultra_fast_analysis(self, temp, humidity, wind_speed, pressure, visibility, condition):
        """Ultra-optimized weather analysis with minimal calculations"""
        # Pre-calculate common values
        wind_kmh = wind_speed * 3.6
        
        # Quick risk scoring with optimized logic
        risk_score = 0
        
        # Critical factors (single pass)
        if humidity > 0.95: risk_score += 4
        elif humidity > 0.90: risk_score += 3
        elif humidity > 0.80: risk_score += 1
        
        if pressure < 1000: risk_score += 3
        elif pressure < 1005: risk_score += 2
        elif pressure < 1010: risk_score += 1
        
        if wind_kmh > 25: risk_score += 2
        elif wind_kmh > 15: risk_score += 1
        
        if visibility < 5: risk_score += 2
        elif visibility < 10: risk_score += 1
        
        # Weather condition bonus
        if condition == 'Thunderstorm': risk_score += 3
        elif condition == 'Rain': risk_score += 1
        
        # Pre-computed response templates for speed
        base_params = {
            'temperature': temp,
            'humidity': humidity * 100,
            'wind_speed': wind_speed,
            'pressure': pressure,
            'visibility': visibility,
            'weather_condition': condition
        }
        
        # Fast risk level determination
        if risk_score >= 8:
            return {
                'prediction': 'cloudburst',
                'risk_level': 'extreme',
                'confidence': 0.95,
                'cloudburst_score': risk_score,
                'weather_params': base_params
            }
        elif risk_score >= 5:
            return {
                'prediction': 'severe_weather',
                'risk_level': 'severe',
                'confidence': 0.85,
                'cloudburst_score': risk_score,
                'weather_params': base_params
            }
        elif risk_score >= 3:
            return {
                'prediction': 'moderate_weather',
                'risk_level': 'high',
                'confidence': 0.75,
                'cloudburst_score': risk_score,
                'weather_params': base_params
            }
        elif risk_score >= 1:
            return {
                'prediction': 'light_weather',
                'risk_level': 'moderate',
                'confidence': 0.70,
                'cloudburst_score': risk_score,
                'weather_params': base_params
            }
        else:
            return {
                'prediction': 'normal_weather',
                'risk_level': 'low',
                'confidence': 0.80,
                'cloudburst_score': risk_score,
                'weather_params': base_params
            }
    
    def fast_weather_analysis(self, temp, humidity, wind_speed, pressure, visibility, condition):
        """Optimized fast weather analysis"""
        # Quick scoring system
        risk_score = 0
        
        # Critical factors (weighted heavily)
        if humidity > 0.95: risk_score += 4
        elif humidity > 0.90: risk_score += 3
        elif humidity > 0.80: risk_score += 1
        
        if pressure < 1000: risk_score += 3
        elif pressure < 1005: risk_score += 2
        elif pressure < 1010: risk_score += 1
        
        # Secondary factors
        wind_kmh = wind_speed * 3.6
        if wind_kmh > 25: risk_score += 2
        elif wind_kmh > 15: risk_score += 1
        
        if visibility < 5: risk_score += 2
        elif visibility < 10: risk_score += 1
        
        if condition == 'Thunderstorm': risk_score += 3
        elif condition == 'Rain': risk_score += 1
        
        # Determine risk level quickly
        if risk_score >= 8:
            return {
                'prediction': 'cloudburst',
                'risk_level': 'extreme',
                'confidence': 0.95,
                'cloudburst_score': risk_score,
                'weather_params': {
                    'temperature': temp,
                    'humidity': humidity * 100,
                    'wind_speed': wind_speed,
                    'pressure': pressure,
                    'visibility': visibility,
                    'weather_condition': condition
                }
            }
        elif risk_score >= 5:
            return {
                'prediction': 'severe_weather',
                'risk_level': 'severe',
                'confidence': 0.85,
                'cloudburst_score': risk_score,
                'weather_params': {
                    'temperature': temp,
                    'humidity': humidity * 100,
                    'wind_speed': wind_speed,
                    'pressure': pressure,
                    'visibility': visibility,
                    'weather_condition': condition
                }
            }
        elif risk_score >= 3:
            return {
                'prediction': 'moderate_weather',
                'risk_level': 'high',
                'confidence': 0.75,
                'cloudburst_score': risk_score,
                'weather_params': {
                    'temperature': temp,
                    'humidity': humidity * 100,
                    'wind_speed': wind_speed,
                    'pressure': pressure,
                    'visibility': visibility,
                    'weather_condition': condition
                }
            }
        elif risk_score >= 1:
            return {
                'prediction': 'light_weather',
                'risk_level': 'moderate',
                'confidence': 0.70,
                'cloudburst_score': risk_score,
                'weather_params': {
                    'temperature': temp,
                    'humidity': humidity * 100,
                    'wind_speed': wind_speed,
                    'pressure': pressure,
                    'visibility': visibility,
                    'weather_condition': condition
                }
            }
        else:
            return {
                'prediction': 'normal_weather',
                'risk_level': 'low',
                'confidence': 0.80,
                'cloudburst_score': risk_score,
                'weather_params': {
                    'temperature': temp,
                    'humidity': humidity * 100,
                    'wind_speed': wind_speed,
                    'pressure': pressure,
                    'visibility': visibility,
                    'weather_condition': condition
                }
            }
    
    def clean_cache(self, current_time):
        """Optimized cache cleanup"""
        # Clean regular cache
        expired_keys = [key for key, (_, cache_time) in self.prediction_cache.items() 
                       if current_time - cache_time > self.cache_timeout]
        for key in expired_keys:
            del self.prediction_cache[key]
        
        # Clean fast cache
        expired_fast_keys = [key for key, (_, cache_time) in self.fast_cache.items() 
                            if current_time - cache_time > self.fast_cache_timeout]
        for key in expired_fast_keys:
            del self.fast_cache[key]
    
    def analyze_weather_conditions(self, temp, humidity, wind_speed, pressure, visibility, condition):
        """Legacy method - redirects to fast prediction"""
        # Create mock weather data for compatibility
        weather_data = {
            'main': {'temp': temp, 'humidity': humidity * 100, 'pressure': pressure},
            'wind': {'speed': wind_speed},
            'visibility': visibility * 1000,
            'weather': [{'main': condition}]
        }
        return self.predict_cloudburst(weather_data)
    
    def calculate_cloudburst_score(self, temp, humidity, wind_speed, pressure, visibility, condition):
        """Calculate cloudburst probability score"""
        score = 0
        
        # Humidity scoring (most important for cloudburst)
        if humidity > 0.95:
            score += 4
        elif humidity > 0.90:
            score += 3
        elif humidity > 0.80:
            score += 1
            
        # Pressure scoring (low pressure indicates storms)
        if pressure < 1000:
            score += 3
        elif pressure < 1005:
            score += 2
        elif pressure < 1010:
            score += 1
            
        # Wind speed scoring
        wind_kmh = wind_speed * 3.6
        if wind_kmh > 25:
            score += 2
        elif wind_kmh > 15:
            score += 1
            
        # Visibility scoring (poor visibility in storms)
        if visibility < 5:
            score += 3
        elif visibility < 8:
            score += 2
        elif visibility < 12:
            score += 1
            
        # Weather condition scoring
        if condition == 'Thunderstorm':
            score += 3
        elif condition == 'Rain':
            score += 1
            
        # Temperature scoring (moderate temps favor cloudbursts)
        if 10 <= temp <= 25:
            score += 1
        elif temp < 5 or temp > 35:
            score -= 1
            
        return max(0, score)
    
    def calculate_normal_weather_score(self, temp, humidity, wind_speed, pressure, visibility, condition):
        """Calculate normal weather probability score"""
        score = 0
        
        # Pressure scoring (high pressure indicates stable weather)
        if pressure > 1020:
            score += 3
        elif pressure > 1015:
            score += 2
        elif pressure > 1010:
            score += 1
            
        # Humidity scoring (moderate humidity is normal)
        if 40 <= humidity <= 70:
            score += 3
        elif 30 <= humidity <= 80:
            score += 2
        elif humidity < 90:
            score += 1
            
        # Visibility scoring (good visibility is normal)
        if visibility > 15:
            score += 3
        elif visibility > 10:
            score += 2
        elif visibility > 8:
            score += 1
            
        # Wind speed scoring (light to moderate winds are normal)
        wind_kmh = wind_speed * 3.6
        if 5 <= wind_kmh <= 15:
            score += 2
        elif wind_kmh < 25:
            score += 1
            
        # Weather condition scoring
        if condition in ['Clear', 'Clouds']:
            score += 2
        elif condition in ['Mist', 'Haze']:
            score += 1
            
        # Temperature scoring (comfortable range)
        if 15 <= temp <= 30:
            score += 2
        elif 5 <= temp <= 35:
            score += 1
            
        return score
    
    def send_simple_alert(self, user_id, location, prediction_data):
        """Send simple alert based on prediction"""
        prediction = prediction_data.get('prediction', 'UNKNOWN')
        alert_message = prediction_data.get('alert_message', 'Weather update available')
        
        # Emit alert to user
        socketio.emit('weather_alert', {
            'type': 'weather_update',
            'prediction': prediction,
            'risk_level': prediction_data.get('risk_level', 'UNKNOWN'),
            'message': alert_message,
            'location': location,
            'timestamp': datetime.now().isoformat(),
            'weather_params': prediction_data.get('weather_params', {}),
            'indicators': prediction_data.get('indicators', 0)
        }, room=user_id)
        
        # Store alert if it's a cloudburst
        if prediction == 'CLOUDBURST':
            self.active_alerts[user_id] = {
                'prediction': prediction,
                'location': location,
                'timestamp': datetime.now(),
                'message': alert_message
            }
    
    def get_alert_message(self, risk_level):
        """Get appropriate alert message based on risk level"""
        safety_info = config.SAFETY_MESSAGES.get(risk_level, config.SAFETY_MESSAGES['low'])
        return safety_info['message']

    def calculate_cloudburst_score(self, temp, humidity, wind_speed, pressure, visibility, condition):
        """Calculate cloudburst probability score"""
        score = 0
        
        # Humidity scoring (most important for cloudburst)
        if humidity > 0.95:
            score += 4
        elif humidity > 0.90:
            score += 3
        elif humidity > 0.80:
            score += 1
            
        # Pressure scoring (low pressure indicates storms)
        if pressure < 1000:
            score += 3
        elif pressure < 1005:
            score += 2
        elif pressure < 1010:
            score += 1
            
        # Wind speed scoring
        wind_kmh = wind_speed * 3.6
        if wind_kmh > 25:
            score += 2
        elif wind_kmh > 15:
            score += 1
            
        # Visibility scoring (poor visibility in storms)
        if visibility < 5:
            score += 3
        elif visibility < 8:
            score += 2
        elif visibility < 12:
            score += 1
            
        # Weather condition scoring
        if condition == 'Thunderstorm':
            score += 3
        elif condition == 'Rain':
            score += 1
            
        # Temperature scoring (moderate temps favor cloudbursts)
        if 10 <= temp <= 25:
            score += 1
            
        return score

    def calculate_normal_weather_score(self, temp, humidity, wind_speed, pressure, visibility, condition):
        """Calculate normal weather probability score"""
        score = 0
        
        # Pressure scoring (high pressure indicates stable weather)
        if pressure > 1020:
            score += 3
        elif pressure > 1015:
            score += 2
        elif pressure > 1010:
            score += 1
            
        # Humidity scoring (moderate humidity is normal)
        if 40 <= humidity <= 70:
            score += 3
        elif 30 <= humidity <= 80:
            score += 2
        elif humidity < 90:
            score += 1
            
        # Visibility scoring (good visibility is normal)
        if visibility > 15:
            score += 3
        elif visibility > 10:
            score += 2
        elif visibility > 8:
            score += 1
            
        # Wind speed scoring (light to moderate winds are normal)
        wind_kmh = wind_speed * 3.6
        if 5 <= wind_kmh <= 15:
            score += 2
        elif wind_kmh < 25:
            score += 1
            
        # Weather condition scoring
        if condition in ['Clear', 'Clouds']:
            score += 2
        elif condition == 'Mist':
            score += 1
            
        return score

    def send_alert(self, user_id, location, risk_data):
        """Send alert to user and emergency services"""
        risk_level = risk_data.get('risk_level', 'unknown')
        
        if risk_level in ['extreme', 'severe']:
            # Emit real-time alert to user
            socketio.emit('weather_alert', {
                'type': 'cloudburst_alert',
                'risk_level': risk_level,
                'location': location,
                'timestamp': datetime.now().isoformat(),
                'message': self.get_alert_message(risk_level),
            })
            
            # Send SMS alert if configured
            try:
                from notification_service import send_sms_alert
                send_sms_alert(user_id, location, risk_data)
            except ImportError:
                pass

weather_monitor = WeatherMonitor()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/clean')
def clean_weather():
    return render_template('weather_index.html')

# Clean Weather App API Endpoints
@app.route('/api/weather/current')
def get_current_weather_clean():
    """Optimized weather data using OpenWeather API only"""
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    city = request.args.get('city')
    
    try:
        # Check cache first for faster response
        cache_key = f"weather_{lat}_{lon}_{city}"
        if hasattr(weather_monitor, 'ultra_fast_cache') and cache_key in weather_monitor.ultra_fast_cache:
            cached_data, cache_time = weather_monitor.ultra_fast_cache[cache_key]
            if time.time() - cache_time < 300:  # 5 minute cache for faster loading
                return jsonify(cached_data)
        
        # Get OpenWeather API key
        api_key = os.getenv('OPENWEATHER_API_KEY', 'your_api_key_here')
        
        if lat and lon:
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {'lat': lat, 'lon': lon, 'appid': api_key, 'units': 'metric'}
        elif city:
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {'q': city, 'appid': api_key, 'units': 'metric'}
        else:
            return jsonify({'error': 'Location required'}), 400
        
        # Ultra-fast API call with minimal timeout
        response = requests.get(url, params=params, timeout=3)
        response.raise_for_status()
        weather_data = response.json()
        
        # Enhanced ML model prediction - COMMENTED OUT
        # ml_prediction = get_enhanced_ml_prediction(weather_data)
        
        # Fast risk assessment - OpenWeather API only
        risk_assessment = assess_clean_cloudburst_risk(weather_data)
        # risk_assessment['ml_confidence'] = ml_prediction['confidence']
        # risk_assessment['ml_prediction'] = ml_prediction['prediction']
        
        # Severe weather analysis
        severe_weather = analyze_clean_severe_weather(weather_data)
        
        result = {
            'weather': weather_data,
            'risk_assessment': risk_assessment,
            'severe_weather': severe_weather,
            'ml_enhanced': False,  # ML disabled - using OpenWeather API only
            'timestamp': datetime.now().isoformat()
        }
        
        # Cache for 2 minutes
        if not hasattr(weather_monitor, 'ultra_fast_cache'):
            weather_monitor.ultra_fast_cache = {}
        weather_monitor.ultra_fast_cache[cache_key] = (result, time.time())
        
        return jsonify(result)
        
    except requests.exceptions.RequestException as e:
        print(f"OpenWeather API error: {e}")
        return jsonify({'error': 'Weather service temporarily unavailable'}), 503
    except Exception as e:
        print(f"Error in get_current_weather_clean: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/weather/forecast')
def get_weather_forecast_clean():
    """Optimized forecast using OpenWeather API only"""
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    city = request.args.get('city')
    
    try:
        # Check cache first
        cache_key = f"forecast_{lat}_{lon}_{city}"
        if hasattr(weather_monitor, 'ultra_fast_cache') and cache_key in weather_monitor.ultra_fast_cache:
            cached_data, cache_time = weather_monitor.ultra_fast_cache[cache_key]
            if time.time() - cache_time < 300:  # 5 minute cache
                return jsonify(cached_data)
        
        # Get OpenWeather API key
        api_key = os.getenv('OPENWEATHER_API_KEY', 'your_api_key_here')
        
        if lat and lon:
            url = f"http://api.openweathermap.org/data/2.5/forecast"
            params = {'lat': lat, 'lon': lon, 'appid': api_key, 'units': 'metric'}
        elif city:
            url = f"http://api.openweathermap.org/data/2.5/forecast"
            params = {'q': city, 'appid': api_key, 'units': 'metric'}
        else:
            return jsonify({'error': 'Location required'}), 400
        
        # Ultra-fast API call
        response = requests.get(url, params=params, timeout=3)
        response.raise_for_status()
        forecast_data = response.json()
        
        # Add quick risk analysis to forecast items
        enhanced_forecast = forecast_data.copy()
        for item in enhanced_forecast['list'][:5]:  # Only process first 5 items for ultra-fast loading
            try:
                # Quick risk assessment for each forecast item
                temp = item['main']['temp']
                humidity = item['main']['humidity'] / 100.0
                pressure = item['main']['pressure']
                wind_speed = item['wind']['speed']
                
                # Fast risk calculation
                risk_score = 0
                if humidity > 0.8: risk_score += 30
                if pressure < 1010: risk_score += 25
                if wind_speed > 15: risk_score += 20
                
                item['cloudburst_risk'] = 'High' if risk_score > 50 else 'Medium' if risk_score > 25 else 'Low'
                item['risk_score'] = risk_score
            except:
                item['cloudburst_risk'] = 'Unknown'
                item['risk_score'] = 0
        
        result = {
            'forecast': enhanced_forecast,
            'ml_enhanced': False,  # ML disabled - using OpenWeather API only
            'timestamp': datetime.now().isoformat()
        }
        
        # Cache for 5 minutes
        if not hasattr(weather_monitor, 'ultra_fast_cache'):
            weather_monitor.ultra_fast_cache = {}
        weather_monitor.ultra_fast_cache[cache_key] = (result, time.time())
        
        return jsonify(result)
        
    except requests.exceptions.RequestException as e:
        print(f"OpenWeather forecast API error: {e}")
        return jsonify({'error': 'Forecast service temporarily unavailable'}), 503
    except Exception as e:
        print(f"Error in get_weather_forecast_clean: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/cities/search')
def search_cities_clean():
    """Search for cities for clean app using direct OpenWeather Geocoding API"""
    query = request.args.get('q', '')
    if not query:
        return jsonify([])
    
    try:
        # Get OpenWeather API key
        api_key = os.getenv('OPENWEATHER_API_KEY', 'your_api_key_here')
        
        # Direct OpenWeather Geocoding API call
        url = f"http://api.openweathermap.org/geo/1.0/direct"
        params = {
            'q': query,
            'limit': 5,
            'appid': api_key
        }
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        cities = response.json()
        
        return jsonify(cities)
    except requests.exceptions.RequestException as e:
        print(f"OpenWeather geocoding API error: {e}")
        return jsonify([])
    except Exception as e:
        print(f"Error in search_cities_clean: {e}")
        return jsonify([])

@app.route('/api/location/reverse')
def reverse_geocode_clean():
    """Reverse geocode coordinates to location name using direct OpenWeather API"""
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    
    if not lat or not lon:
        return jsonify({'error': 'Coordinates required'}), 400
    
    try:
        # Get OpenWeather API key
        api_key = os.getenv('OPENWEATHER_API_KEY', 'your_api_key_here')
        
        # Direct OpenWeather reverse geocoding API call
        url = f"http://api.openweathermap.org/geo/1.0/reverse"
        params = {
            'lat': lat,
            'lon': lon,
            'limit': 1,
            'appid': api_key
        }
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data and len(data) > 0:
            location = data[0]
            location_name = f"{location.get('name', '')}, {location.get('country', '')}"
            return jsonify({'location': location_name})
        else:
            return jsonify({'location': f'{lat:.2f}, {lon:.2f}'})
            
    except requests.exceptions.RequestException as e:
        print(f"OpenWeather reverse geocoding API error: {e}")
        return jsonify({'location': f'{lat:.2f}, {lon:.2f}'})
    except Exception as e:
        print(f"Error in reverse_geocode_clean: {e}")
        return jsonify({'location': f'{lat:.2f}, {lon:.2f}'})

@app.route('/api/reverse-geocode/<float:lat>/<float:lon>')
def reverse_geocode_api(lat, lon):
    """API endpoint for reverse geocoding to protect API key"""
    address = weather_service.get_address_from_coords(lat, lon)
    if address:
        return jsonify({'success': True, 'address': address})
    else:
        return jsonify({'success': False, 'error': 'Could not get address'}), 404

@app.route('/api/weather/<float:lat>/<float:lon>')
def get_weather(lat, lon):
    """API endpoint to get weather data and cloudburst prediction"""
    weather_data = weather_monitor.get_weather_data(lat, lon)
    if not weather_data:
        return jsonify({'error': 'Could not fetch weather data'}), 500
    
    prediction = weather_monitor.predict_cloudburst(weather_data)
    
    return jsonify({
        'weather': weather_data,
        'cloudburst_prediction': prediction,
        'emergency_contacts': emergency_contacts,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/weather_data')
def get_weather_data():
    """Get current weather data for user location"""
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    
    if not lat or not lon:
        return jsonify({'error': 'Location coordinates required'}), 400
    
    weather_data = weather_monitor.get_weather_data(lat, lon)
    if not weather_data:
        return jsonify({'error': 'Unable to fetch weather data'}), 500
    
    # Get comprehensive weather prediction
    prediction = weather_monitor.predict_weather_type(weather_data)
    
    return jsonify({
        'weather': weather_data,
        'prediction': prediction,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/manual_input')
def manual_input():
    """Render manual weather input page"""
    return render_template('manual_input.html')

@app.route('/analyze_manual_weather', methods=['POST'])
def analyze_manual_weather():
    """Analyze manually input weather data"""
    try:
        data = request.get_json()
        
        # Create weather data structure
        weather_data = {
            'main': {
                'temp': data['temperature'],
                'humidity': data['humidity'],
                'pressure': data['pressure']
            },
            'wind': {
                'speed': data['windSpeed']
            },
            'visibility': data['visibility'] * 1000,  # Convert km to meters
            'weather': [{
                'main': data['weatherCondition']
            }]
        }
        
        # Get comprehensive weather prediction
        prediction = weather_monitor.predict_weather_type(weather_data)
        
        return jsonify({
            'success': True,
            'prediction': prediction['prediction'],
            'risk_level': prediction['risk_level'],
            'confidence': prediction['confidence'],
            'weather_params': prediction['weather_params'],
            'cloudburst_score': prediction.get('cloudburst_score', 0),
            'normal_score': prediction.get('normal_score', 0),
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Error analyzing manual weather: {e}")
        return jsonify({'error': 'Failed to analyze weather data'}), 500

@app.route('/api/emergency/notify', methods=['POST'])
def notify_emergency():
    """Notify emergency services"""
    data = request.json
    user_location = data.get('location')
    risk_level = data.get('risk_level')
    user_contact = data.get('user_contact')
    weather_data = data.get('weather_data')
    
    # Notify emergency services using enhanced notification system
    if config.EMERGENCY_NOTIFICATION_ENABLED:
        result = notification_service.notify_emergency_services(
            user_location, risk_level, user_contact, weather_data
        )
        
        if result and result.get('overall_success'):
            return jsonify({
                'success': True,
                'message': 'Emergency services have been notified',
                'notification_details': result
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to notify some emergency services',
                'notification_details': result
            }), 500
    else:
        return jsonify({
            'success': False,
            'message': 'Emergency notifications are disabled'
        }), 503

@app.route('/api/flood-risk/<float:lat>/<float:lon>')
def get_flood_risk(lat, lon):
    """Get flood risk assessment for location"""
    try:
        # Get current weather data
        weather_data = weather_monitor.get_weather_data(lat, lon)
        if not weather_data:
            return jsonify({'error': 'Unable to fetch weather data'}), 500
        
        # Get flood risk assessment
        flood_risk = weather_service.assess_flood_risk(lat, lon, weather_data)
        
        # Get evacuation centers
        evacuation_centers = weather_service.get_evacuation_routes(lat, lon)
        
        return jsonify({
            'flood_risk': flood_risk,
            'evacuation_centers': evacuation_centers,
            'location': {'lat': lat, 'lon': lon},
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Error getting flood risk: {e}")
        return jsonify({'error': 'Failed to assess flood risk'}), 500

@app.route('/api/evacuation-centers/<float:lat>/<float:lon>')
def get_evacuation_centers(lat, lon):
    """Get nearby evacuation centers"""
    try:
        evacuation_centers = weather_service.get_evacuation_routes(lat, lon)
        
        return jsonify({
            'evacuation_centers': evacuation_centers,
            'location': {'lat': lat, 'lon': lon},
            'total_centers': len(evacuation_centers)
        })
        
    except Exception as e:
        print(f"Error getting evacuation centers: {e}")
        return jsonify({'error': 'Failed to get evacuation centers'}), 500

@app.route('/api/emergency/contacts')
def get_emergency_contacts():
    """Get comprehensive emergency contact information"""
    try:
        contact_info = notification_service.get_emergency_contact_info()
        return jsonify(contact_info)
        
    except Exception as e:
        print(f"Error getting emergency contacts: {e}")
        return jsonify({'error': 'Failed to get emergency contacts'}), 500

@app.route('/api/weather/forecast/<float:lat>/<float:lon>')
def get_weather_forecast(lat, lon):
    """Get weather forecast for location"""
    try:
        days = request.args.get('days', 5, type=int)
        forecast = weather_service.get_weather_forecast(lat, lon, days)
        
        return jsonify({
            'forecast': forecast,
            'location': {'lat': lat, 'lon': lon},
            'days': days,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Error getting forecast: {e}")
        return jsonify({'error': 'Failed to get weather forecast'}), 500

@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {request.sid}')
    emit('connected', {'message': 'Connected to weather monitoring service'})

@socketio.on('register_location')
def handle_location_registration(data):
    """Register user location for monitoring"""
    user_id = request.sid
    lat = data.get('latitude')
    lon = data.get('longitude')
    
    if lat and lon:
        weather_monitor.user_locations[user_id] = {
            'latitude': lat,
            'longitude': lon,
            'last_update': datetime.now()
        }
        
        # Get initial weather data
        weather_data = weather_monitor.get_weather_data(lat, lon)
        prediction = weather_monitor.predict_cloudburst(weather_data)
        
        emit('location_registered', {
            'success': True,
            'weather': weather_data,
            'prediction': prediction
        })
        
        # Check if immediate alert is needed
        if prediction.get('risk_level') in ['extreme', 'severe']:
            weather_monitor.send_alert(user_id, {'lat': lat, 'lon': lon}, prediction)

@socketio.on('disconnect')
def handle_disconnect():
    user_id = request.sid
    if user_id in weather_monitor.user_locations:
        del weather_monitor.user_locations[user_id]
    if user_id in weather_monitor.active_alerts:
        del weather_monitor.active_alerts[user_id]
    print(f'Client disconnected: {user_id}')

def background_monitoring():
    """Background task to continuously monitor weather for all registered users"""
    while True:
        try:
            for user_id, location_data in weather_monitor.user_locations.copy().items():
                lat = location_data['latitude']
                lon = location_data['longitude']
                
                weather_data = weather_monitor.get_weather_data(lat, lon)
                prediction = weather_monitor.predict_cloudburst(weather_data)
                
                # Send updated data to client
                socketio.emit('weather_update', {
                    'weather': weather_data,
                    'prediction': prediction,
                    'timestamp': datetime.now().isoformat()
                }, room=user_id)
                
                # Check for alerts
                if prediction.get('risk_level') in ['extreme', 'severe']:
                    # Only send alert if not already sent recently
                    if user_id not in weather_monitor.active_alerts:
                        weather_monitor.send_alert(user_id, {'lat': lat, 'lon': lon}, prediction, weather_data)
                
            time.sleep(300)  # Check every 5 minutes
            
        except Exception as e:
            print(f"Error in background monitoring: {e}")
            time.sleep(60)

if __name__ == '__main__':
    # Start background monitoring thread
    monitoring_thread = threading.Thread(target=background_monitoring, daemon=True)
    monitoring_thread.start()

# Enhanced ML prediction function - COMMENTED OUT FOR OPENWEATHER API ONLY MODE
# def get_enhanced_ml_prediction(weather_data):
#     """Enhanced ML prediction using the trained model"""
#     try:
#         # Extract features for ML model
#         temp = weather_data['main']['temp']
#         feels_like = weather_data['main']['feels_like']
#         humidity = weather_data['main']['humidity'] / 100.0
#         pressure = weather_data['main']['pressure']
#         wind_speed = weather_data['wind']['speed']
#         wind_deg = weather_data['wind'].get('deg', 0)
#         visibility = weather_data.get('visibility', 10000) / 1000.0
#         
#         # Prepare features for ML model
#         features = np.array([[temp, feels_like, humidity, wind_speed, wind_deg, visibility, pressure]])
#         
#         # Get ML prediction
#         if hasattr(weather_monitor, 'model') and weather_monitor.model:
#             try:
#                 prediction = weather_monitor.model.predict(features)[0]
#                 confidence = weather_monitor.model.predict_proba(features)[0].max()
#                 
#                 return {
#                     'prediction': 'cloudburst' if prediction == 1 else 'normal',
#                     'confidence': float(confidence),
#                     'ml_enhanced': True
#                 }
#             except Exception as ml_error:
#                 print(f"ML prediction error: {ml_error}")
#         
#         # Fallback to rule-based prediction
#         return {
#             'prediction': 'cloudburst' if humidity > 0.8 and pressure < 1010 else 'normal',
#             'confidence': 0.7,
#             'ml_enhanced': False
#         }
#         
#     except Exception as e:
#         print(f"Error in get_enhanced_ml_prediction: {e}")
#         return {
#             'prediction': 'normal',
#             'confidence': 0.5,
#             'ml_enhanced': False
#         }

def assess_clean_cloudburst_risk(weather_data):
    """Clean cloud burst risk assessment"""
    if not weather_data:
        return {'risk_level': 'Unknown', 'risk_score': 0, 'factors': []}
    
    risk_score = 0
    risk_factors = []
    
    main = weather_data.get('main', {})
    weather = weather_data.get('weather', [{}])[0]
    wind = weather_data.get('wind', {})
    rain = weather_data.get('rain', {})
    
    # Humidity factor (0-30 points)
    humidity = main.get('humidity', 0)
    if humidity > 90:
        risk_score += 30
        risk_factors.append(f'Very high humidity ({humidity}%)')
    elif humidity > 80:
        risk_score += 20
        risk_factors.append(f'High humidity ({humidity}%)')
    elif humidity > 70:
        risk_score += 10
        risk_factors.append(f'Moderate humidity ({humidity}%)')
    
    # Pressure factor (0-25 points)
    pressure = main.get('pressure', 1013)
    if pressure < 1000:
        risk_score += 25
        risk_factors.append(f'Very low pressure ({pressure} hPa)')
    elif pressure < 1005:
        risk_score += 15
        risk_factors.append(f'Low pressure ({pressure} hPa)')
    elif pressure < 1010:
        risk_score += 8
        risk_factors.append(f'Below normal pressure ({pressure} hPa)')
    
    # Wind speed factor (0-20 points)
    wind_speed = wind.get('speed', 0) * 3.6
    if wind_speed > 50:
        risk_score += 20
        risk_factors.append(f'Very strong winds ({wind_speed:.1f} km/h)')
    elif wind_speed > 30:
        risk_score += 15
        risk_factors.append(f'Strong winds ({wind_speed:.1f} km/h)')
    elif wind_speed > 20:
        risk_score += 8
        risk_factors.append(f'Moderate winds ({wind_speed:.1f} km/h)')
    
    # Precipitation factor (0-25 points)
    rain_1h = rain.get('1h', 0)
    if rain_1h > 20:
        risk_score += 25
        risk_factors.append(f'Heavy rainfall ({rain_1h} mm/h)')
    elif rain_1h > 10:
        risk_score += 15
        risk_factors.append(f'Moderate rainfall ({rain_1h} mm/h)')
    elif rain_1h > 5:
        risk_score += 8
        risk_factors.append(f'Light rainfall ({rain_1h} mm/h)')
    
    # Weather condition factor (0-15 points)
    condition = weather.get('main', '').lower()
    if 'thunderstorm' in condition:
        risk_score += 15
        risk_factors.append('Thunderstorm conditions')
    elif 'rain' in condition:
        risk_score += 8
        risk_factors.append('Rainy conditions')
    elif 'drizzle' in condition:
        risk_score += 5
        risk_factors.append('Drizzle conditions')
    
    # Temperature factor (0-10 points)
    temp = main.get('temp', 20)
    if 15 <= temp <= 30:
        risk_score += 10
        risk_factors.append(f'Temperature in cloud burst range ({temp}°C)')
    
    # Determine risk level
    if risk_score >= 70:
        risk_level = 'High'
        risk_color = '#dc3545'
    elif risk_score >= 40:
        risk_level = 'Medium'
        risk_color = '#ffc107'
    else:
        risk_level = 'Low'
        risk_color = '#28a745'
    
    return {
        'risk_level': risk_level,
        'risk_score': risk_score,
        'risk_color': risk_color,
        'factors': risk_factors,
        'max_score': 125
    }

def analyze_clean_severe_weather(weather_data):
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

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
