import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_ENV', 'development') == 'development'
    
    # Weather API Configuration
    OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', '')
    OPENWEATHER_BASE_URL = 'http://api.openweathermap.org/data/2.5'
    
    # Indian Meteorological Department (IMD) API Configuration
    IMD_API_KEY = os.getenv('IMD_API_KEY', '')
    IMD_BASE_URL = 'https://api.data.gov.in/resource'
    IMD_DATASET_ID = '3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69'  # Weather data dataset
    
    # Flood Monitoring APIs
    FLOOD_API_ENABLED = os.getenv('FLOOD_API_ENABLED', 'true').lower() == 'true'
    FLOOD_PRONE_AREAS_API = 'https://api.data.gov.in/resource/flood-prone-areas'
    
    # SMS/Notification Configuration
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER', '')
    
    # Google Maps Configuration
    GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY', '')
    
    # Emergency Services Configuration
    EMERGENCY_NOTIFICATION_ENABLED = os.getenv('EMERGENCY_NOTIFICATION_ENABLED', 'true').lower() == 'true'
    EMERGENCY_EMAIL = os.getenv('EMERGENCY_EMAIL', 'emergency@example.com')
    
    # Emergency Response Teams Configuration
    EMERGENCY_RESPONSE_TEAMS = {
        'fire_department': {
            'phone': '101',
            'email': os.getenv('FIRE_DEPT_EMAIL', 'fire@emergency.gov.in'),
            'api_endpoint': os.getenv('FIRE_DEPT_API', '')
        },
        'ambulance_service': {
            'phone': '102',
            'email': os.getenv('AMBULANCE_EMAIL', 'ambulance@emergency.gov.in'),
            'api_endpoint': os.getenv('AMBULANCE_API', '')
        },
        'police': {
            'phone': '100',
            'email': os.getenv('POLICE_EMAIL', 'police@emergency.gov.in'),
            'api_endpoint': os.getenv('POLICE_API', '')
        },
        'disaster_management': {
            'phone': '1078',
            'email': os.getenv('DISASTER_MGMT_EMAIL', 'disaster@ndma.gov.in'),
            'api_endpoint': os.getenv('DISASTER_MGMT_API', '')
        }
    }
    
    # Cloudburst Risk Thresholds
    RISK_THRESHOLDS = {
        'humidity_high': 0.9,
        'humidity_moderate': 0.8,
        'wind_speed_high': 20,  # km/h
        'wind_speed_moderate': 15,  # km/h
        'pressure_low': 1010,  # mb
        'pressure_moderate': 1015,  # mb
        'visibility_low': 8,  # km
        'visibility_moderate': 12,  # km
        'temperature_extreme_high': 25,  # °C
        'temperature_extreme_low': 0  # °C
    }
    
    # Alert Configuration
    ALERT_INTERVALS = {
        'extreme': 300,  # 5 minutes
        'severe': 600,   # 10 minutes
        'moderate': 1800,  # 30 minutes
        'low': 3600      # 1 hour
    }
    
    # Emergency Contacts (Indian Emergency Numbers)
    EMERGENCY_CONTACTS = {
        'ambulance': '102',
        'fire': '101',
        'police': '100',
        'disaster_helpline': '1078',
        'women_helpline': '1091',
        'child_helpline': '1098',
        'senior_citizen_helpline': '1291',
        'railway_helpline': '139',
        'flood_helpline': '1070',
        'tourist_helpline': '1363'
    }
    
    # Flood-Prone Areas (Major Indian cities and regions)
    FLOOD_PRONE_AREAS = {
        'mumbai': {
            'coordinates': [(19.0760, 72.8777)],
            'radius_km': 50,
            'risk_level': 'high',
            'evacuation_centers': [
                {'name': 'Bandra Kurla Complex', 'lat': 19.0596, 'lon': 72.8656},
                {'name': 'MMRDA Grounds', 'lat': 19.0825, 'lon': 72.8811}
            ]
        },
        'chennai': {
            'coordinates': [(13.0827, 80.2707)],
            'radius_km': 40,
            'risk_level': 'high',
            'evacuation_centers': [
                {'name': 'Marina Beach Relief Center', 'lat': 13.0475, 'lon': 80.2824},
                {'name': 'Chepauk Stadium', 'lat': 13.0732, 'lon': 80.2609}
            ]
        },
        'kolkata': {
            'coordinates': [(22.5726, 88.3639)],
            'radius_km': 35,
            'risk_level': 'moderate',
            'evacuation_centers': [
                {'name': 'Salt Lake Stadium', 'lat': 22.5645, 'lon': 88.3433},
                {'name': 'Maidan Ground', 'lat': 22.5448, 'lon': 88.3426}
            ]
        },
        'delhi': {
            'coordinates': [(28.6139, 77.2090)],
            'radius_km': 45,
            'risk_level': 'moderate',
            'evacuation_centers': [
                {'name': 'Jawaharlal Nehru Stadium', 'lat': 28.5706, 'lon': 77.2339},
                {'name': 'Red Fort Grounds', 'lat': 28.6562, 'lon': 77.2410}
            ]
        }
    }
    
    # Safety Messages by Risk Level
    SAFETY_MESSAGES = {
        'extreme': {
            'title': '🚨 EXTREME DANGER: SEVERE CLOUDBURST IMMINENT',
            'message': 'Seek immediate shelter indoors. Avoid travel and stay away from water bodies. Contact emergency services if in danger.',
            'actions': ['Stay indoors', 'Avoid all travel', 'Contact emergency services', 'Move to higher ground if in flood-prone area']
        },
        'severe': {
            'title': '⚠️ SEVERE WARNING: HIGH CLOUDBURST RISK',
            'message': 'Move to safe location immediately. Avoid outdoor activities and monitor weather updates closely.',
            'actions': ['Move to safe shelter', 'Avoid outdoor activities', 'Monitor weather alerts', 'Prepare emergency supplies']
        },
        'moderate': {
            'title': '🌧️ MODERATE ALERT: POSSIBLE HEAVY RAINFALL',
            'message': 'Stay alert and avoid flood-prone areas. Keep emergency contacts ready.',
            'actions': ['Stay alert', 'Avoid flood-prone areas', 'Keep emergency contacts ready', 'Monitor weather conditions']
        },
        'low': {
            'title': '🌤️ NORMAL WEATHER CONDITIONS',
            'message': 'Weather conditions are mostly normal with light cloud cover.',
            'actions': ['Continue normal activities', 'Stay weather-aware', 'Keep emergency contacts updated']
        }
    }

class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    
    # Enhanced security for production
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

class TestingConfig(Config):
    TESTING = True
    DEBUG = True
    
    # Use mock APIs for testing
    OPENWEATHER_API_KEY = 'test-api-key'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
