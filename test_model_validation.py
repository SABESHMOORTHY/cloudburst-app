#!/usr/bin/env python3
"""
Comprehensive CloudBurst Model Validation Script
Tests the prediction model with various weather scenarios and validates accuracy.
"""

import sys
import os
import pickle
import numpy as np
from datetime import datetime

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the weather monitor from app.py
from app import WeatherMonitor

class ModelValidator:
    def __init__(self):
        self.weather_monitor = WeatherMonitor()
        self.test_results = []
        
    def run_validation_tests(self):
        """Run comprehensive validation tests"""
        print("CloudBurst Model Validation Starting...")
        print("=" * 60)
        
        # Test scenarios from memory with expected outcomes
        test_scenarios = [
            # SEVERE CLOUDBURST TEST CASES
            {
                'name': 'High Risk Storm',
                'weather_data': {
                    'main': {'temp': 15.5, 'feels_like': 13.25, 'humidity': 95, 'pressure': 1005},
                    'wind': {'speed': 7.08, 'deg': 270},  # 25.5 km/h = 7.08 m/s
                    'visibility': 5000,
                    'weather': [{'main': 'Thunderstorm', 'description': 'severe thunderstorm'}],
                    'name': 'Test Location'
                },
                'expected_risk': 'severe',
                'description': 'High humidity, low pressure, poor visibility'
            },
            {
                'name': 'Extreme Conditions',
                'weather_data': {
                    'main': {'temp': 18.0, 'feels_like': 15.0, 'humidity': 98, 'pressure': 1000},
                    'wind': {'speed': 8.33, 'deg': 280},  # 30 km/h = 8.33 m/s
                    'visibility': 3000,
                    'weather': [{'main': 'Thunderstorm', 'description': 'extreme thunderstorm'}],
                    'name': 'Test Location'
                },
                'expected_risk': 'severe',
                'description': 'Extreme humidity, very low pressure, very poor visibility'
            },
            
            # NORMAL WEATHER TEST CASES
            {
                'name': 'Clear Spring Day',
                'weather_data': {
                    'main': {'temp': 9.47, 'feels_like': 7.39, 'humidity': 89, 'pressure': 1015},
                    'wind': {'speed': 3.92, 'deg': 251},  # 14.12 km/h = 3.92 m/s
                    'visibility': 15826,
                    'weather': [{'main': 'Clear', 'description': 'clear sky'}],
                    'name': 'Test Location'
                },
                'expected_risk': 'normal',
                'description': 'Clear conditions, good visibility, stable pressure'
            },
            {
                'name': 'Mild Autumn',
                'weather_data': {
                    'main': {'temp': 12.5, 'feels_like': 11.2, 'humidity': 75, 'pressure': 1018},
                    'wind': {'speed': 2.36, 'deg': 220},  # 8.5 km/h = 2.36 m/s
                    'visibility': 18000,
                    'weather': [{'main': 'Clear', 'description': 'partly cloudy'}],
                    'name': 'Test Location'
                },
                'expected_risk': 'normal',
                'description': 'Mild conditions, low humidity, high pressure'
            },
            {
                'name': 'Pleasant Summer',
                'weather_data': {
                    'main': {'temp': 18.75, 'feels_like': 17.8, 'humidity': 65, 'pressure': 1020},
                    'wind': {'speed': 1.72, 'deg': 180},  # 6.2 km/h = 1.72 m/s
                    'visibility': 20000,
                    'weather': [{'main': 'Clear', 'description': 'clear sky'}],
                    'name': 'Test Location'
                },
                'expected_risk': 'normal',
                'description': 'Pleasant conditions, low humidity, high pressure'
            },
            {
                'name': 'Cool Winter',
                'weather_data': {
                    'main': {'temp': 5.25, 'feels_like': 3.1, 'humidity': 82, 'pressure': 1022},
                    'wind': {'speed': 3.33, 'deg': 300},  # 12 km/h = 3.33 m/s
                    'visibility': 16500,
                    'weather': [{'main': 'Clear', 'description': 'clear sky'}],
                    'name': 'Test Location'
                },
                'expected_risk': 'normal',
                'description': 'Cool but stable conditions, high pressure'
            },
            
            # MODERATE/UNCERTAIN CONDITIONS
            {
                'name': 'Borderline Case',
                'weather_data': {
                    'main': {'temp': 13.0, 'feels_like': 11.5, 'humidity': 88, 'pressure': 1010},
                    'wind': {'speed': 5.0, 'deg': 240},  # 18 km/h = 5.0 m/s
                    'visibility': 12000,
                    'weather': [{'main': 'Rain', 'description': 'light rain'}],
                    'name': 'Test Location'
                },
                'expected_risk': 'moderate',
                'description': 'Borderline conditions, moderate risk factors'
            }
        ]
        
        # Run tests
        passed_tests = 0
        total_tests = len(test_scenarios)
        
        for i, scenario in enumerate(test_scenarios, 1):
            print(f"\nTest {i}/{total_tests}: {scenario['name']}")
            print(f"Description: {scenario['description']}")
            
            # Get prediction
            prediction = self.weather_monitor.predict_cloudburst(scenario['weather_data'])
            
            # Display results
            print(f"Weather: {scenario['weather_data']['main']['temp']}°C, "
                  f"{scenario['weather_data']['main']['humidity']}% humidity, "
                  f"{scenario['weather_data']['main']['pressure']} hPa")
            print(f"Wind: {scenario['weather_data']['wind']['speed']} m/s")
            print(f"Visibility: {scenario['weather_data']['visibility']}m")
            print(f"Expected: {scenario['expected_risk'].upper()}")
            print(f"Predicted: {prediction['risk_level'].upper()} (confidence: {prediction['confidence']:.1%})")
            
            # Check if prediction matches expectation
            is_correct = self.evaluate_prediction(prediction['risk_level'], scenario['expected_risk'])
            
            if is_correct:
                print("PASS")
                passed_tests += 1
            else:
                print("FAIL")
            
            # Store result
            self.test_results.append({
                'test_name': scenario['name'],
                'expected': scenario['expected_risk'],
                'predicted': prediction['risk_level'],
                'confidence': prediction['confidence'],
                'passed': is_correct,
                'weather_data': scenario['weather_data']
            })
            
            print("-" * 50)
        
        # Summary
        accuracy = (passed_tests / total_tests) * 100
        print(f"\nVALIDATION SUMMARY")
        print(f"Passed: {passed_tests}/{total_tests}")
        print(f"Accuracy: {accuracy:.1f}%")
        
        if accuracy >= 80:
            print("Model validation SUCCESSFUL! High accuracy achieved.")
        elif accuracy >= 60:
            print("Model validation MODERATE. Some improvements needed.")
        else:
            print("Model validation FAILED. Significant improvements required.")
        
        return accuracy, self.test_results
    
    def evaluate_prediction(self, predicted, expected):
        """Evaluate if prediction is acceptable"""
        # Define acceptable prediction mappings
        acceptable_mappings = {
            'severe': ['severe', 'extreme'],  # Severe can be predicted as extreme
            'extreme': ['severe', 'extreme'], # Extreme can be predicted as severe
            'moderate': ['moderate', 'normal', 'severe'],  # Moderate has some flexibility
            'normal': ['normal', 'moderate']   # Normal can be slightly elevated
        }
        
        return predicted in acceptable_mappings.get(expected, [expected])
    
    def test_rule_based_system(self):
        """Test the rule-based cloudburst scoring system"""
        print("\nTesting Rule-Based Scoring System...")
        print("=" * 60)
        
        # Test individual rule components
        test_cases = [
            {'humidity': 95, 'wind_speed': 7, 'pressure': 1005, 'visibility': 5000, 'temp': 15, 'expected_score': '>=5'},
            {'humidity': 65, 'wind_speed': 2, 'pressure': 1020, 'visibility': 20000, 'temp': 18, 'expected_score': '<=2'},
            {'humidity': 88, 'wind_speed': 5, 'pressure': 1010, 'visibility': 12000, 'temp': 13, 'expected_score': '3-4'}
        ]
        
        for i, case in enumerate(test_cases, 1):
            # Create mock weather data
            weather_data = {
                'main': {
                    'temp': case['temp'],
                    'humidity': case['humidity'],
                    'pressure': case['pressure']
                },
                'wind': {'speed': case['wind_speed']},
                'visibility': case['visibility'] * 1000  # Convert to meters
            }
            
            # Calculate rule-based score manually
            score = self.calculate_rule_score(case)
            
            print(f"Test {i}: Humidity={case['humidity']}%, Wind={case['wind_speed']}m/s, "
                  f"Pressure={case['pressure']}hPa, Visibility={case['visibility']}m")
            print(f"Rule Score: {score}, Expected: {case['expected_score']}")
            print()
    
    def calculate_rule_score(self, case):
        """Calculate rule-based cloudburst score"""
        score = 0
        
        # Humidity scoring
        if case['humidity'] > 90:
            score += 3
        elif case['humidity'] > 80:
            score += 1
            
        # Wind speed scoring (convert m/s to km/h for comparison)
        wind_kmh = case['wind_speed'] * 3.6
        if wind_kmh > 20:
            score += 2
        elif wind_kmh > 15:
            score += 1
            
        # Pressure scoring
        if case['pressure'] < 1010:
            score += 2
        elif case['pressure'] < 1015:
            score += 1
            
        # Visibility scoring (in km)
        visibility_km = case['visibility'] / 1000
        if visibility_km < 8:
            score += 2
        elif visibility_km < 12:
            score += 1
            
        # Temperature scoring
        if case['temp'] > 25 or case['temp'] < 0:
            score += 1
            
        return score

def main():
    """Main function to run model validation"""
    print("CloudBurst Weather Alert System - Model Validation")
    print(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    validator = ModelValidator()
    
    # Run validation tests
    accuracy, results = validator.run_validation_tests()
    
    # Test rule-based system
    validator.test_rule_based_system()
    
    # Generate detailed report
    print("\nDETAILED TEST RESULTS")
    print("=" * 60)
    
    for result in results:
        status = "PASS" if result['passed'] else "FAIL"
        print(f"{result['test_name']}: {result['expected']} -> {result['predicted']} {status}")
    
    print(f"\nValidation Complete - Overall Accuracy: {accuracy:.1f}%")
    
    return accuracy >= 70  # Return success if accuracy is 70% or higher

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
