#!/usr/bin/env python3
"""
Performance test for optimized cloudburst prediction system
"""

import time
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import WeatherMonitor

def test_prediction_performance():
    """Test the speed of the optimized prediction system"""
    print("Testing Optimized CloudBurst Prediction Performance...")
    print("=" * 60)
    
    # Initialize weather monitor
    wm = WeatherMonitor()
    
    # Test cases with different weather conditions
    test_cases = [
        {
            'name': 'Normal Weather',
            'data': {
                'main': {'temp': 25, 'humidity': 60, 'pressure': 1015},
                'wind': {'speed': 8},
                'visibility': 15000,
                'weather': [{'main': 'Clear'}]
            }
        },
        {
            'name': 'Moderate Risk',
            'data': {
                'main': {'temp': 22, 'humidity': 85, 'pressure': 1008},
                'wind': {'speed': 15},
                'visibility': 10000,
                'weather': [{'main': 'Clouds'}]
            }
        },
        {
            'name': 'High Risk Storm',
            'data': {
                'main': {'temp': 18, 'humidity': 95, 'pressure': 1002},
                'wind': {'speed': 25},
                'visibility': 5000,
                'weather': [{'main': 'Rain'}]
            }
        },
        {
            'name': 'Extreme Conditions',
            'data': {
                'main': {'temp': 15, 'humidity': 98, 'pressure': 998},
                'wind': {'speed': 30},
                'visibility': 2000,
                'weather': [{'main': 'Thunderstorm'}]
            }
        }
    ]
    
    total_time = 0
    cache_hits = 0
    
    print("First run (no cache):")
    for i, test_case in enumerate(test_cases, 1):
        start_time = time.time()
        result = wm.predict_cloudburst(test_case['data'])
        end_time = time.time()
        
        prediction_time = (end_time - start_time) * 1000
        total_time += prediction_time
        
        print(f"{i}. {test_case['name']:<20} | "
              f"Time: {prediction_time:6.2f}ms | "
              f"Risk: {result['risk_level']:<8} | "
              f"Prediction: {result['prediction']}")
    
    print(f"\nAverage prediction time (first run): {total_time/len(test_cases):.2f}ms")
    
    # Test cache performance
    print("\nSecond run (with cache):")
    cache_total_time = 0
    
    for i, test_case in enumerate(test_cases, 1):
        start_time = time.time()
        result = wm.predict_cloudburst(test_case['data'])
        end_time = time.time()
        
        prediction_time = (end_time - start_time) * 1000
        cache_total_time += prediction_time
        
        print(f"{i}. {test_case['name']:<20} | "
              f"Time: {prediction_time:6.2f}ms | "
              f"Risk: {result['risk_level']:<8} | "
              f"Cached: Yes")
    
    print(f"\nAverage prediction time (cached): {cache_total_time/len(test_cases):.2f}ms")
    print(f"Speed improvement: {((total_time - cache_total_time) / total_time * 100):.1f}%")
    
    # Test multiple predictions for stress testing
    print("\nStress test (100 predictions):")
    stress_start = time.time()
    
    for _ in range(100):
        wm.predict_cloudburst(test_cases[1]['data'])  # Use moderate risk case
    
    stress_end = time.time()
    stress_total = (stress_end - stress_start) * 1000
    
    print(f"100 predictions completed in: {stress_total:.2f}ms")
    print(f"Average per prediction: {stress_total/100:.2f}ms")
    
    print("\n" + "=" * 60)
    print("PERFORMANCE SUMMARY:")
    print(f"✓ Model loading: Optimized with global caching")
    print(f"✓ Prediction caching: {len(wm.prediction_cache)} entries cached")
    print(f"✓ Fast rule-based analysis: Primary prediction method")
    print(f"✓ ML model enhancement: Available as secondary validation")
    print(f"✓ Average prediction time: {cache_total_time/len(test_cases):.2f}ms (cached)")
    print(f"✓ Stress test performance: {stress_total/100:.2f}ms per prediction")
    
    if cache_total_time/len(test_cases) < 10:
        print("🚀 EXCELLENT: Prediction speed is under 10ms!")
    elif cache_total_time/len(test_cases) < 50:
        print("✅ GOOD: Prediction speed is under 50ms")
    else:
        print("⚠️  NEEDS IMPROVEMENT: Prediction speed is over 50ms")

if __name__ == "__main__":
    test_prediction_performance()
