#!/usr/bin/env python3
"""
Module 1 - User Location Access
Real-Time Weather & Cloudburst Detection Web App

Features:
- GPS location tracking with user permission
- Manual city input as fallback
- Real-time location display
- Comprehensive error handling
- Location coordinates display for testing
"""

from flask import Flask, render_template, request, jsonify
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'module1_location_secret'

class LocationService:
    def __init__(self):
        self.api_key = os.getenv('OPENWEATHER_API_KEY', 'your_api_key_here')
        self.geocoding_url = "http://api.openweathermap.org/geo/1.0"
    
    def search_cities(self, query):
        """Search for cities by name with autocomplete"""
        try:
            if not query or len(query) < 2:
                return []
            
            url = f"{self.geocoding_url}/direct?q={query}&limit=8&appid={self.api_key}"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            cities = response.json()
            # Format city data for frontend
            formatted_cities = []
            for city in cities:
                city_info = {
                    'name': city.get('name', ''),
                    'country': city.get('country', ''),
                    'state': city.get('state', ''),
                    'lat': city.get('lat'),
                    'lon': city.get('lon'),
                    'display_name': f"{city.get('name', '')}, {city.get('state', '') + ', ' if city.get('state') else ''}{city.get('country', '')}"
                }
                formatted_cities.append(city_info)
            
            return formatted_cities
        except requests.exceptions.RequestException as e:
            print(f"Network error searching cities: {e}")
            return []
        except Exception as e:
            print(f"Error searching cities: {e}")
            return []
    
    def reverse_geocode(self, lat, lon):
        """Get location name from coordinates"""
        try:
            url = f"{self.geocoding_url}/reverse?lat={lat}&lon={lon}&limit=1&appid={self.api_key}"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            if data:
                location = data[0]
                city = location.get('name', '')
                state = location.get('state', '')
                country = location.get('country', '')
                
                # Build display name
                parts = [city]
                if state:
                    parts.append(state)
                if country:
                    parts.append(country)
                
                return {
                    'name': city,
                    'state': state,
                    'country': country,
                    'display_name': ', '.join(parts),
                    'lat': lat,
                    'lon': lon
                }
            
            return {
                'name': 'Unknown Location',
                'display_name': f"Coordinates: {lat:.4f}, {lon:.4f}",
                'lat': lat,
                'lon': lon
            }
        except Exception as e:
            print(f"Error in reverse geocoding: {e}")
            return {
                'name': 'Unknown Location',
                'display_name': f"Coordinates: {lat:.4f}, {lon:.4f}",
                'lat': lat,
                'lon': lon
            }
    
    def validate_coordinates(self, lat, lon):
        """Validate latitude and longitude values"""
        try:
            lat = float(lat)
            lon = float(lon)
            
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                return True, lat, lon
            else:
                return False, None, None
        except (ValueError, TypeError):
            return False, None, None

# Initialize location service
location_service = LocationService()

@app.route('/')
def index():
    """Main page for Module 1 - Location Access"""
    return render_template('module1_location.html')

@app.route('/api/location/search')
def search_cities():
    """Search for cities with autocomplete"""
    query = request.args.get('q', '').strip()
    
    if not query:
        return jsonify({'cities': [], 'error': None})
    
    try:
        cities = location_service.search_cities(query)
        return jsonify({
            'cities': cities,
            'error': None,
            'query': query
        })
    except Exception as e:
        return jsonify({
            'cities': [],
            'error': f'Search failed: {str(e)}',
            'query': query
        }), 500

@app.route('/api/location/reverse')
def reverse_geocode():
    """Convert coordinates to location name"""
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    
    if not lat or not lon:
        return jsonify({'error': 'Latitude and longitude are required'}), 400
    
    # Validate coordinates
    valid, lat_val, lon_val = location_service.validate_coordinates(lat, lon)
    if not valid:
        return jsonify({'error': 'Invalid coordinates provided'}), 400
    
    try:
        location_info = location_service.reverse_geocode(lat_val, lon_val)
        return jsonify({
            'location': location_info,
            'error': None
        })
    except Exception as e:
        return jsonify({
            'location': None,
            'error': f'Reverse geocoding failed: {str(e)}'
        }), 500

@app.route('/api/location/validate')
def validate_location():
    """Validate and format location data"""
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    
    if not lat or not lon:
        return jsonify({'valid': False, 'error': 'Coordinates required'})
    
    valid, lat_val, lon_val = location_service.validate_coordinates(lat, lon)
    
    if valid:
        return jsonify({
            'valid': True,
            'lat': lat_val,
            'lon': lon_val,
            'formatted': f"{lat_val:.6f}, {lon_val:.6f}",
            'error': None
        })
    else:
        return jsonify({
            'valid': False,
            'error': 'Invalid coordinate format or range'
        })

if __name__ == '__main__':
    print("🌍 Module 1 - User Location Access")
    print("📍 Starting Location Service...")
    print("🌐 Access at: http://localhost:5002")
    print("🔄 Press Ctrl+C to stop\n")
    app.run(debug=True, host='0.0.0.0', port=5002)
