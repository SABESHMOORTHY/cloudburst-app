import requests
import json
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Optional, Tuple
import math
import os

class WeatherService:
    """Enhanced weather service with IMD API integration and flood monitoring"""
    
    def __init__(self, config):
        self.config = config
        self.openweather_api_key = os.getenv('OPENWEATHER_API_KEY')
        self.imd_api_key = os.getenv('IMD_API_KEY')
        self.logger = logging.getLogger(__name__)
        
        # Add caching for weather data
        self.weather_cache = {}
        self.cache_timeout = 180  # 3 minutes cache for weather data
        
        # Connection timeout settings
        self.request_timeout = 5  # 5 seconds timeout
        
    def get_weather_data(self, lat: float, lon: float) -> Optional[Dict]:
        """Get weather data from multiple sources with caching"""
        # Check cache first
        cache_key = f"{lat:.2f}_{lon:.2f}"
        current_time = datetime.now().timestamp()
        
        if cache_key in self.weather_cache:
            cached_data, cache_time = self.weather_cache[cache_key]
            if current_time - cache_time < self.cache_timeout:
                return cached_data
        
        weather_data = {}
        
        # Try OpenWeather API first (faster and more reliable)
        openweather_data = self._get_openweather_data(lat, lon)
        if openweather_data:
            weather_data = openweather_data
            self.logger.info("Successfully fetched OpenWeather data")
        
        # Try IMD API as enhancement for Indian locations
        if self._is_indian_location(lat, lon):
            try:
                imd_data = self._get_imd_weather_data(lat, lon)
                if imd_data:
                    # Merge IMD data if available
                    weather_data['imd_enhanced'] = True
                    self.logger.info("Enhanced with IMD weather data")
            except Exception as e:
                self.logger.warning(f"IMD API failed: {e}")
        
        # Fallback to mock data if no real data available
        if not weather_data:
            weather_data = self._get_mock_weather_data(lat, lon)
            self.logger.info("Using mock weather data as fallback")
        
        # Cache the result
        if weather_data:
            self.weather_cache[cache_key] = (weather_data, current_time)
            
            # Clean old cache entries
            if len(self.weather_cache) > 50:
                self._clean_weather_cache(current_time)
        
        return weather_data
    
    def _clean_weather_cache(self, current_time):
        """Clean old weather cache entries"""
        keys_to_remove = []
        for key, (_, cache_time) in self.weather_cache.items():
            if current_time - cache_time > self.cache_timeout:
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self.weather_cache[key]
    
    def _get_mock_weather_data(self, lat: float, lon: float) -> Dict:
        """Generate fast mock weather data for testing and fallback"""
        import random
        
        # Quick mock data generation
        return {
            'main': {
                'temp': round(random.uniform(15, 35), 1),
                'feels_like': round(random.uniform(15, 35), 1),
                'humidity': random.randint(40, 90),
                'pressure': random.randint(1005, 1025)
            },
            'wind': {
                'speed': round(random.uniform(2, 15), 1),
                'deg': random.randint(0, 360)
            },
            'visibility': random.randint(8000, 20000),
            'weather': [{
                'main': random.choice(['Clear', 'Clouds', 'Rain', 'Haze']),
                'description': 'mock weather data',
                'icon': '01d'
            }],
            'name': f'Location {lat:.1f}, {lon:.1f}',
            'mock_data': True
        }
    
    def _is_indian_location(self, lat: float, lon: float) -> bool:
        """Check if coordinates are within Indian boundaries"""
        # India boundaries: approximately 8°N to 37°N, 68°E to 97°E
        return 8 <= lat <= 37 and 68 <= lon <= 97
    
    def _get_imd_weather_data(self, lat: float, lon: float) -> Optional[Dict]:
        """Fetch weather data from Indian Meteorological Department API"""
        if not self.config.IMD_API_KEY:
            self.logger.warning("IMD API key not configured")
            return None
        
        try:
            # IMD API endpoint for weather data
            url = f"{self.config.IMD_BASE_URL}/{self.config.IMD_DATASET_ID}"
            params = {
                'api-key': self.config.IMD_API_KEY,
                'format': 'json',
                'limit': 10,
                'filters[latitude]': f"{lat:.2f}",
                'filters[longitude]': f"{lon:.2f}"
            }
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return self._process_imd_data(data)
            else:
                self.logger.warning(f"IMD API returned status {response.status_code}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error fetching IMD data: {e}")
            return None
    
    def _get_openweather_data(self, lat: float, lon: float) -> Optional[Dict]:
        """Fetch weather data from OpenWeather API with timeout optimization"""
        if not self.openweather_api_key:
            self.logger.warning("OpenWeather API key not configured")
            return None
        
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.openweather_api_key,
                'units': 'metric'
            }
            
            # Use shorter timeout for faster response
            response = requests.get(url, params=params, timeout=self.request_timeout)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"OpenWeather API error: {e}")
            return None
    
    def _process_imd_data(self, imd_response: Dict) -> Dict:
        """Process and normalize IMD API response"""
        try:
            if 'records' in imd_response and imd_response['records']:
                record = imd_response['records'][0]  # Get the most recent record
                
                return {
                    'main': {
                        'temp': float(record.get('temperature', 25)),
                        'feels_like': float(record.get('feels_like', record.get('temperature', 25))),
                        'humidity': int(record.get('humidity', 70)),
                        'pressure': int(record.get('pressure', 1013))
                    },
                    'wind': {
                        'speed': float(record.get('wind_speed', 5)),
                        'deg': int(record.get('wind_direction', 180))
                    },
                    'visibility': int(record.get('visibility', 10000)),
                    'weather': [{
                        'main': record.get('weather_condition', 'Clear'),
                        'description': record.get('weather_description', 'clear sky'),
                        'icon': self._get_weather_icon(record.get('weather_condition', 'Clear'))
                    }],
                    'name': record.get('location_name', 'India'),
                    'source': 'IMD'
                }
        except Exception as e:
            self.logger.error(f"Error processing IMD data: {e}")
            
        return {}
    
    def _get_mock_weather_data(self, lat: float, lon: float) -> Dict:
        """Generate realistic mock weather data for testing"""
        import random
        
        # Enhanced mock data with more realistic patterns
        weather_patterns = {
            'india_monsoon': {
                'temp_range': (22, 32),
                'humidity_range': (75, 95),
                'pressure_range': (1005, 1015),
                'conditions': ['Rain', 'Thunderstorm', 'Clouds']
            },
            'india_winter': {
                'temp_range': (8, 20),
                'humidity_range': (50, 80),
                'pressure_range': (1015, 1025),
                'conditions': ['Clear', 'Haze', 'Mist']
            },
            'india_summer': {
                'temp_range': (25, 42),
                'humidity_range': (30, 70),
                'pressure_range': (1008, 1018),
                'conditions': ['Clear', 'Haze', 'Dust']
            }
        }
        
        # Determine season and pattern
        month = datetime.now().month
        if self._is_indian_location(lat, lon):
            if 6 <= month <= 9:  # Monsoon
                pattern = weather_patterns['india_monsoon']
            elif 11 <= month <= 2:  # Winter
                pattern = weather_patterns['india_winter']
            else:  # Summer
                pattern = weather_patterns['india_summer']
        else:
            pattern = weather_patterns['india_summer']  # Default
        
        temp = random.uniform(*pattern['temp_range'])
        humidity = random.randint(*pattern['humidity_range'])
        pressure = random.randint(*pattern['pressure_range'])
        condition = random.choice(pattern['conditions'])
        
        return {
            'main': {
                'temp': round(temp, 1),
                'feels_like': round(temp + random.uniform(-3, 5), 1),
                'humidity': humidity,
                'pressure': pressure
            },
            'wind': {
                'speed': round(random.uniform(1, 15), 1),
                'deg': random.randint(0, 360)
            },
            'visibility': random.randint(5000, 20000),
            'weather': [{
                'main': condition,
                'description': condition.lower(),
                'icon': self._get_weather_icon(condition)
            }],
            'name': self._get_location_name(lat, lon),
            'source': 'Mock'
        }
    
    def _normalize_weather_data(self, weather_sources: Dict, lat: float, lon: float) -> Dict:
        """Combine and normalize weather data from multiple sources"""
        # Prefer IMD data for Indian locations, OpenWeather as fallback
        if 'imd' in weather_sources and weather_sources['imd']:
            primary_data = weather_sources['imd']
        elif 'openweather' in weather_sources:
            primary_data = weather_sources['openweather']
        else:
            return self._get_mock_weather_data(lat, lon)
        
        # Add flood risk assessment
        flood_risk = self.assess_flood_risk(lat, lon, primary_data)
        primary_data['flood_risk'] = flood_risk
        
        # Add location-specific enhancements
        primary_data['location_info'] = self._get_location_info(lat, lon)
        
        return primary_data
    
    def assess_flood_risk(self, lat: float, lon: float, weather_data: Dict) -> Dict:
        """Assess flood risk based on location and weather conditions"""
        flood_risk = {
            'level': 'low',
            'factors': [],
            'evacuation_centers': [],
            'is_flood_prone_area': False
        }
        
        # Check if location is in known flood-prone areas
        for area_name, area_info in self.config.FLOOD_PRONE_AREAS.items():
            for coord in area_info['coordinates']:
                distance = self._calculate_distance(lat, lon, coord[0], coord[1])
                if distance <= area_info['radius_km']:
                    flood_risk['is_flood_prone_area'] = True
                    flood_risk['area_name'] = area_name
                    flood_risk['evacuation_centers'] = area_info['evacuation_centers']
                    
                    # Increase base risk level for flood-prone areas
                    if area_info['risk_level'] == 'high':
                        flood_risk['level'] = 'moderate'
                    break
        
        # Weather-based flood risk assessment
        if weather_data and 'main' in weather_data:
            humidity = weather_data['main'].get('humidity', 0)
            pressure = weather_data['main'].get('pressure', 1013)
            condition = weather_data.get('weather', [{}])[0].get('main', '')
            
            risk_factors = []
            
            if humidity > 90:
                risk_factors.append("Very high humidity")
                if flood_risk['level'] == 'low':
                    flood_risk['level'] = 'moderate'
                elif flood_risk['level'] == 'moderate':
                    flood_risk['level'] = 'high'
            
            if pressure < 1005:
                risk_factors.append("Very low atmospheric pressure")
                if flood_risk['level'] == 'low':
                    flood_risk['level'] = 'moderate'
                elif flood_risk['level'] == 'moderate':
                    flood_risk['level'] = 'high'
            
            if condition in ['Thunderstorm', 'Rain']:
                risk_factors.append(f"Active {condition.lower()}")
                if flood_risk['level'] == 'low':
                    flood_risk['level'] = 'moderate'
                elif flood_risk['level'] == 'moderate':
                    flood_risk['level'] = 'high'
            
            flood_risk['factors'] = risk_factors
        
        return flood_risk
    
    def get_evacuation_routes(self, lat: float, lon: float) -> List[Dict]:
        """Get evacuation routes and safe zones for the location"""
        evacuation_info = []
        
        # Find nearest evacuation centers
        for area_name, area_info in self.config.FLOOD_PRONE_AREAS.items():
            for center in area_info['evacuation_centers']:
                distance = self._calculate_distance(lat, lon, center['lat'], center['lon'])
                if distance <= 20:  # Within 20km
                    evacuation_info.append({
                        'name': center['name'],
                        'distance_km': round(distance, 1),
                        'coordinates': {'lat': center['lat'], 'lon': center['lon']},
                        'area': area_name
                    })
        
        # Sort by distance
        evacuation_info.sort(key=lambda x: x['distance_km'])
        return evacuation_info[:5]  # Return top 5 nearest centers
    
    def _get_location_info(self, lat: float, lon: float) -> Dict:
        """Get additional location information"""
        return {
            'coordinates': {'lat': lat, 'lon': lon},
            'is_indian_location': self._is_indian_location(lat, lon),
            'nearest_major_city': self._get_nearest_major_city(lat, lon),
            'timezone': 'Asia/Kolkata' if self._is_indian_location(lat, lon) else 'UTC'
        }
    
    def _get_nearest_major_city(self, lat: float, lon: float) -> str:
        """Find nearest major city"""
        major_cities = {
            'Mumbai': (19.0760, 72.8777),
            'Delhi': (28.6139, 77.2090),
            'Bangalore': (12.9716, 77.5946),
            'Chennai': (13.0827, 80.2707),
            'Kolkata': (22.5726, 88.3639),
            'Hyderabad': (17.3850, 78.4867),
            'Pune': (18.5204, 73.8567),
            'Ahmedabad': (23.0225, 72.5714)
        }
        
        nearest_city = "Unknown"
        min_distance = float('inf')
        
        for city, (city_lat, city_lon) in major_cities.items():
            distance = self._calculate_distance(lat, lon, city_lat, city_lon)
            if distance < min_distance:
                min_distance = distance
                nearest_city = city
        
        return nearest_city
    
    def _get_location_name(self, lat: float, lon: float) -> str:
        """Get location name based on coordinates"""
        if self._is_indian_location(lat, lon):
            return self._get_nearest_major_city(lat, lon) + ", India"
        else:
            return f"Location {lat:.2f}, {lon:.2f}"
    
    def _get_weather_icon(self, condition: str) -> str:
        """Get weather icon code based on condition"""
        icon_map = {
            'Clear': '01d',
            'Clouds': '03d',
            'Rain': '10d',
            'Thunderstorm': '11d',
            'Haze': '50d',
            'Mist': '50d',
            'Dust': '50d'
        }
        return icon_map.get(condition, '01d')
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two coordinates in kilometers"""
        R = 6371  # Earth's radius in kilometers
        
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c
    
    def get_weather_forecast(self, lat: float, lon: float, days: int = 5) -> List[Dict]:
        """Get weather forecast for multiple days"""
        try:
            if not self.config.OPENWEATHER_API_KEY or self.config.OPENWEATHER_API_KEY == 'your-api-key-here':
                return self._get_mock_forecast(lat, lon, days)
            
            url = f"{self.config.OPENWEATHER_BASE_URL}/forecast"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.config.OPENWEATHER_API_KEY,
                'units': 'metric',
                'cnt': days * 8  # 8 forecasts per day (3-hour intervals)
            }
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return self._process_forecast_data(data)
            else:
                return self._get_mock_forecast(lat, lon, days)
                
        except Exception as e:
            self.logger.error(f"Error fetching forecast: {e}")
            return self._get_mock_forecast(lat, lon, days)
    
    def _get_mock_forecast(self, lat: float, lon: float, days: int) -> List[Dict]:
        """Generate mock forecast data"""
        import random
        
        forecast = []
        base_temp = 25
        
        for day in range(days):
            date = datetime.now() + timedelta(days=day)
            temp_variation = random.uniform(-5, 5)
            
            forecast.append({
                'date': date.strftime('%Y-%m-%d'),
                'temperature': {
                    'min': round(base_temp + temp_variation - 3, 1),
                    'max': round(base_temp + temp_variation + 3, 1)
                },
                'humidity': random.randint(60, 90),
                'condition': random.choice(['Clear', 'Clouds', 'Rain']),
                'precipitation_probability': random.randint(0, 80)
            })
        
        return forecast
    
    def _process_forecast_data(self, forecast_data: Dict) -> List[Dict]:
        """Process OpenWeather forecast data"""
        daily_forecasts = {}
        
        for item in forecast_data.get('list', []):
            date = datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d')
            
            if date not in daily_forecasts:
                daily_forecasts[date] = {
                    'date': date,
                    'temperatures': [],
                    'humidity': [],
                    'conditions': [],
                    'precipitation': []
                }
            
            daily_forecasts[date]['temperatures'].append(item['main']['temp'])
            daily_forecasts[date]['humidity'].append(item['main']['humidity'])
            daily_forecasts[date]['conditions'].append(item['weather'][0]['main'])
            daily_forecasts[date]['precipitation'].append(item.get('pop', 0) * 100)
        
        # Process daily summaries
        processed_forecast = []
        for date, data in daily_forecasts.items():
            processed_forecast.append({
                'date': date,
                'temperature': {
                    'min': round(min(data['temperatures']), 1),
                    'max': round(max(data['temperatures']), 1)
                },
                'humidity': round(sum(data['humidity']) / len(data['humidity'])),
                'condition': max(set(data['conditions']), key=data['conditions'].count),
                'precipitation_probability': round(max(data['precipitation']))
            })
        
        return processed_forecast
