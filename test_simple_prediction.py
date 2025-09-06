#!/usr/bin/env python3
"""
Simple test for binary weather prediction: Normal vs Cloudburst
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import WeatherMonitor

def test_simple_prediction():
    """Test the simplified binary prediction system"""
    print("🌦️  Testing Simple Weather Prediction System")
    print("=" * 50)
    
    wm = WeatherMonitor()
    
    # Test cases
    test_cases = [
        {
            'name': 'Normal Weather',
            'temp': 25,
            'humidity': 0.65,  # 65%
            'wind_speed': 5,   # 18 km/h
            'pressure': 1015,
            'visibility': 15,
            'condition': 'Clear'
        },
        {
            'name': 'Cloudburst Conditions',
            'temp': 18,
            'humidity': 0.95,  # 95% - HIGH
            'wind_speed': 8,   # 28.8 km/h - HIGH
            'pressure': 1000,  # LOW
            'visibility': 5,   # LOW
            'condition': 'Thunderstorm'  # STORM
        },
        {
            'name': 'Borderline Case',
            'temp': 20,
            'humidity': 0.88,  # 88%
            'wind_speed': 6,   # 21.6 km/h - HIGH
            'pressure': 1003,  # LOW
            'visibility': 12,
            'condition': 'Rain'  # STORM
        }
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n{i}. Testing: {case['name']}")
        print("-" * 30)
        
        result = wm.simple_prediction(
            case['temp'], case['humidity'], case['wind_speed'],
            case['pressure'], case['visibility'], case['condition']
        )
        
        print(f"Prediction: {result['prediction']}")
        print(f"Risk Level: {result['risk_level']}")
        print(f"Confidence: {result['confidence']:.0%}")
        print(f"Indicators: {result['indicators']}/5")
        print(f"Message: {result['alert_message']}")
        
        # Show which indicators triggered
        indicators = []
        if case['humidity'] > 0.90:
            indicators.append("High Humidity")
        if case['pressure'] < 1005:
            indicators.append("Low Pressure")
        if case['wind_speed'] * 3.6 > 20:
            indicators.append("Strong Winds")
        if case['visibility'] < 8:
            indicators.append("Poor Visibility")
        if case['condition'] in ['Thunderstorm', 'Rain']:
            indicators.append("Storm Conditions")
        
        if indicators:
            print(f"Active Indicators: {', '.join(indicators)}")
        else:
            print("Active Indicators: None")
    
    print("\n" + "=" * 50)
    print("✅ Simple prediction system test completed!")

if __name__ == "__main__":
    test_simple_prediction()
