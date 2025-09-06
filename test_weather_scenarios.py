#!/usr/bin/env python3
"""
Test Weather Scenarios for CloudBurst Weather Safety System
This script tests the application with various weather conditions including the test cases from memory.
"""

import requests
import json
import time
from datetime import datetime

# Test cases from memory - enhanced with additional scenarios
TEST_SCENARIOS = [
    # Severe Cloudburst Test Cases
    {
        "name": "High Risk Storm",
        "description": "Severe cloudburst conditions with high humidity and strong winds",
        "weather_data": {
            "main": {
                "temp": 15.5,
                "feels_like": 13.25,
                "humidity": 95,
                "pressure": 1005
            },
            "wind": {
                "speed": 7.08,  # 25.5 km/h converted to m/s
                "deg": 270
            },
            "visibility": 5000,  # 5 km in meters
            "weather": [{"main": "Thunderstorm", "description": "heavy thunderstorm"}]
        },
        "expected_risk": "extreme"
    },
    {
        "name": "Extreme Conditions",
        "description": "Maximum risk scenario with all danger factors present",
        "weather_data": {
            "main": {
                "temp": 18.0,
                "feels_like": 15.0,
                "humidity": 98,
                "pressure": 1000
            },
            "wind": {
                "speed": 8.33,  # 30 km/h converted to m/s
                "deg": 280
            },
            "visibility": 3000,  # 3 km in meters
            "weather": [{"main": "Thunderstorm", "description": "severe thunderstorm with heavy rain"}]
        },
        "expected_risk": "extreme"
    },
    
    # Normal Weather Test Cases
    {
        "name": "Clear Spring Day",
        "description": "Pleasant spring weather with normal conditions",
        "weather_data": {
            "main": {
                "temp": 9.47222,
                "feels_like": 7.38889,
                "humidity": 89,
                "pressure": 1015.13
            },
            "wind": {
                "speed": 3.92,  # 14.1197 km/h converted to m/s
                "deg": 251
            },
            "visibility": 15826,  # 15.8263 km in meters
            "weather": [{"main": "Clear", "description": "clear sky"}]
        },
        "expected_risk": "low"
    },
    {
        "name": "Mild Autumn",
        "description": "Comfortable autumn weather",
        "weather_data": {
            "main": {
                "temp": 12.5,
                "feels_like": 11.2,
                "humidity": 75,
                "pressure": 1018.5
            },
            "wind": {
                "speed": 2.36,  # 8.5 km/h converted to m/s
                "deg": 220
            },
            "visibility": 18000,  # 18 km in meters
            "weather": [{"main": "Clouds", "description": "few clouds"}]
        },
        "expected_risk": "low"
    },
    {
        "name": "Pleasant Summer",
        "description": "Ideal summer evening conditions",
        "weather_data": {
            "main": {
                "temp": 18.75,
                "feels_like": 17.8,
                "humidity": 65,
                "pressure": 1020.25
            },
            "wind": {
                "speed": 1.72,  # 6.2 km/h converted to m/s
                "deg": 180
            },
            "visibility": 20000,  # 20 km in meters
            "weather": [{"main": "Clear", "description": "clear sky"}]
        },
        "expected_risk": "low"
    },
    {
        "name": "Cool Winter",
        "description": "Typical winter day with moderate conditions",
        "weather_data": {
            "main": {
                "temp": 5.25,
                "feels_like": 3.1,
                "humidity": 82,
                "pressure": 1022.8
            },
            "wind": {
                "speed": 3.33,  # 12 km/h converted to m/s
                "deg": 300
            },
            "visibility": 16500,  # 16.5 km in meters
            "weather": [{"main": "Clouds", "description": "scattered clouds"}]
        },
        "expected_risk": "low"
    },
    
    # Moderate/Uncertain Conditions
    {
        "name": "Borderline Case",
        "description": "Uncertain conditions that could develop either way",
        "weather_data": {
            "main": {
                "temp": 13.0,
                "feels_like": 11.5,
                "humidity": 88,
                "pressure": 1010
            },
            "wind": {
                "speed": 5.0,  # 18 km/h converted to m/s
                "deg": 240
            },
            "visibility": 12000,  # 12 km in meters
            "weather": [{"main": "Rain", "description": "light rain"}]
        },
        "expected_risk": "moderate"
    },
    
    # Additional Edge Cases
    {
        "name": "High Wind Low Humidity",
        "description": "Strong winds but low humidity - testing wind factor",
        "weather_data": {
            "main": {
                "temp": 20.0,
                "feels_like": 19.0,
                "humidity": 45,
                "pressure": 1018
            },
            "wind": {
                "speed": 9.0,  # 32.4 km/h - very strong wind
                "deg": 270
            },
            "visibility": 15000,
            "weather": [{"main": "Clear", "description": "windy but clear"}]
        },
        "expected_risk": "moderate"
    },
    {
        "name": "Low Pressure High Humidity",
        "description": "Testing pressure and humidity combination",
        "weather_data": {
            "main": {
                "temp": 16.0,
                "feels_like": 15.0,
                "humidity": 92,
                "pressure": 1008
            },
            "wind": {
                "speed": 2.0,  # Light wind
                "deg": 180
            },
            "visibility": 8000,
            "weather": [{"main": "Mist", "description": "mist"}]
        },
        "expected_risk": "severe"
    }
]

class WeatherTester:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.results = []
    
    def test_cloudburst_prediction(self, weather_data):
        """Test cloudburst prediction logic directly"""
        try:
            # Import the prediction logic from app
            import sys
            import os
            sys.path.append(os.path.dirname(os.path.abspath(__file__)))
            
            from app import WeatherMonitor
            monitor = WeatherMonitor()
            
            prediction = monitor.predict_cloudburst(weather_data)
            return prediction
            
        except Exception as e:
            print(f"Error testing prediction: {e}")
            return None
    
    def run_scenario_test(self, scenario):
        """Run a single test scenario"""
        print(f"\n🧪 Testing: {scenario['name']}")
        print(f"📝 Description: {scenario['description']}")
        print(f"🎯 Expected Risk: {scenario['expected_risk']}")
        
        # Test the prediction
        prediction = self.test_cloudburst_prediction(scenario['weather_data'])
        
        if prediction:
            actual_risk = prediction.get('risk_level', 'unknown')
            confidence = prediction.get('confidence', 0)
            score = prediction.get('score', 0)
            
            print(f"📊 Actual Risk: {actual_risk}")
            print(f"🎲 Confidence: {confidence}%")
            print(f"📈 Risk Score: {score}")
            
            # Check if prediction matches expectation
            success = actual_risk == scenario['expected_risk']
            status = "✅ PASS" if success else "❌ FAIL"
            print(f"🔍 Result: {status}")
            
            # Store result
            result = {
                'scenario': scenario['name'],
                'expected': scenario['expected_risk'],
                'actual': actual_risk,
                'confidence': confidence,
                'score': score,
                'success': success,
                'weather_params': prediction.get('weather_params', {})
            }
            self.results.append(result)
            
            return result
        else:
            print("❌ Failed to get prediction")
            return None
    
    def run_all_tests(self):
        """Run all test scenarios"""
        print("🌦️  CloudBurst Weather Safety System - Test Suite")
        print("=" * 60)
        print(f"📅 Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🧪 Total Scenarios: {len(TEST_SCENARIOS)}")
        
        for i, scenario in enumerate(TEST_SCENARIOS, 1):
            print(f"\n{'='*20} Test {i}/{len(TEST_SCENARIOS)} {'='*20}")
            self.run_scenario_test(scenario)
            time.sleep(0.5)  # Small delay between tests
        
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        print(f"\n{'='*60}")
        print("📊 TEST SUMMARY")
        print(f"{'='*60}")
        
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r['success'])
        failed_tests = total_tests - passed_tests
        
        print(f"📈 Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"📊 Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print(f"\n❌ Failed Tests:")
            for result in self.results:
                if not result['success']:
                    print(f"   • {result['scenario']}: Expected {result['expected']}, Got {result['actual']}")
        
        print(f"\n🎯 Risk Level Distribution:")
        risk_counts = {}
        for result in self.results:
            risk = result['actual']
            risk_counts[risk] = risk_counts.get(risk, 0) + 1
        
        for risk, count in risk_counts.items():
            print(f"   • {risk.title()}: {count} scenarios")
        
        # Performance analysis
        print(f"\n📈 Confidence Analysis:")
        confidences = [r['confidence'] for r in self.results]
        if confidences:
            avg_confidence = sum(confidences) / len(confidences)
            print(f"   • Average Confidence: {avg_confidence:.1f}%")
            print(f"   • Min Confidence: {min(confidences):.1f}%")
            print(f"   • Max Confidence: {max(confidences):.1f}%")

def main():
    """Main test runner"""
    tester = WeatherTester()
    
    try:
        tester.run_all_tests()
    except KeyboardInterrupt:
        print("\n\n⏹️  Tests interrupted by user")
    except Exception as e:
        print(f"\n❌ Test suite error: {e}")
    
    print(f"\n🏁 Testing completed at {datetime.now().strftime('%H:%M:%S')}")

if __name__ == "__main__":
    main()
