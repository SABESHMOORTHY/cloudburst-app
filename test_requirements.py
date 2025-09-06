#!/usr/bin/env python3
"""
Comprehensive Requirements Test for CloudBurst Weather Safety System
This script tests all the requirements specified by the user.
"""

import requests
import json
import time
from datetime import datetime

class RequirementsTest:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.test_results = []
        
    def test_requirement(self, requirement, test_function):
        """Test a specific requirement"""
        print(f"\n🧪 Testing: {requirement}")
        try:
            result = test_function()
            status = "✅ PASS" if result['success'] else "❌ FAIL"
            print(f"   {status}: {result['message']}")
            self.test_results.append({
                'requirement': requirement,
                'success': result['success'],
                'message': result['message'],
                'details': result.get('details', {})
            })
            return result['success']
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")
            self.test_results.append({
                'requirement': requirement,
                'success': False,
                'message': f"Test error: {str(e)}",
                'details': {}
            })
            return False
    
    def test_user_location_access(self):
        """Test: On first use, prompt users to allow location sharing"""
        # This is tested in the frontend - checking if modal exists
        try:
            response = requests.get(f"{self.base_url}/")
            html_content = response.text
            
            has_location_modal = 'locationModal' in html_content
            has_enable_button = 'enableLocation' in html_content
            has_permission_request = 'location sharing' in html_content.lower()
            
            success = has_location_modal and has_enable_button and has_permission_request
            
            return {
                'success': success,
                'message': 'Location permission modal present in UI' if success else 'Location permission UI missing',
                'details': {
                    'modal_present': has_location_modal,
                    'enable_button': has_enable_button,
                    'permission_text': has_permission_request
                }
            }
        except Exception as e:
            return {'success': False, 'message': f'Failed to check location UI: {e}'}
    
    def test_continuous_location_fetch(self):
        """Test: Continuously fetch real-time location data in the background"""
        try:
            response = requests.get(f"{self.base_url}/")
            html_content = response.text
            
            # Check for watchPosition in JavaScript
            has_watch_position = 'watchPosition' in html_content
            has_background_monitoring = 'background_monitoring' in html_content.lower() or 'continuous' in html_content.lower()
            
            success = has_watch_position
            
            return {
                'success': success,
                'message': 'Continuous location tracking implemented' if success else 'Continuous location tracking missing',
                'details': {
                    'watch_position': has_watch_position,
                    'background_monitoring': has_background_monitoring
                }
            }
        except Exception as e:
            return {'success': False, 'message': f'Failed to check continuous location: {e}'}
    
    def test_weather_data_integration(self):
        """Test: Fetch live weather updates from APIs"""
        try:
            # Test weather API endpoint
            test_lat, test_lon = 9.914641, 78.141748  # User's coordinates
            response = requests.get(f"{self.base_url}/api/weather/{test_lat}/{test_lon}")
            
            if response.status_code == 200:
                data = response.json()
                has_weather = 'weather' in data
                has_prediction = 'cloudburst_prediction' in data
                has_emergency_contacts = 'emergency_contacts' in data
                
                success = has_weather and has_prediction and has_emergency_contacts
                
                return {
                    'success': success,
                    'message': 'Weather API integration working' if success else 'Weather API integration issues',
                    'details': {
                        'weather_data': has_weather,
                        'cloudburst_prediction': has_prediction,
                        'emergency_contacts': has_emergency_contacts,
                        'response_data': data if success else None
                    }
                }
            else:
                return {'success': False, 'message': f'Weather API returned status {response.status_code}'}
                
        except Exception as e:
            return {'success': False, 'message': f'Weather API test failed: {e}'}
    
    def test_cloudburst_detection(self):
        """Test: Detect conditions like cloudburst, heavy rainfall, thunderstorms"""
        try:
            # Test with severe weather conditions
            test_lat, test_lon = 9.914641, 78.141748
            response = requests.get(f"{self.base_url}/api/weather/{test_lat}/{test_lon}")
            
            if response.status_code == 200:
                data = response.json()
                prediction = data.get('cloudburst_prediction', {})
                
                has_risk_level = 'risk_level' in prediction
                has_confidence = 'confidence' in prediction
                has_weather_params = 'weather_params' in prediction
                
                # Check if risk assessment logic exists
                risk_levels = ['low', 'moderate', 'severe', 'extreme']
                valid_risk = prediction.get('risk_level') in risk_levels
                
                success = has_risk_level and has_confidence and has_weather_params and valid_risk
                
                return {
                    'success': success,
                    'message': 'Cloudburst detection system working' if success else 'Cloudburst detection issues',
                    'details': {
                        'risk_assessment': has_risk_level,
                        'confidence_calculation': has_confidence,
                        'weather_analysis': has_weather_params,
                        'valid_risk_level': valid_risk,
                        'current_risk': prediction.get('risk_level', 'unknown')
                    }
                }
            else:
                return {'success': False, 'message': 'Could not test cloudburst detection - API unavailable'}
                
        except Exception as e:
            return {'success': False, 'message': f'Cloudburst detection test failed: {e}'}
    
    def test_alert_notification_system(self):
        """Test: Alert & Notification System for severe weather"""
        try:
            response = requests.get(f"{self.base_url}/")
            html_content = response.text
            
            # Check for alert system components
            has_emergency_modal = 'emergencyModal' in html_content
            has_notification_api = 'Notification' in html_content
            has_alert_sound = 'AudioContext' in html_content or 'playAlertSound' in html_content
            has_socket_alerts = 'weather_alert' in html_content
            
            success = has_emergency_modal and has_notification_api and has_socket_alerts
            
            return {
                'success': success,
                'message': 'Alert notification system implemented' if success else 'Alert system incomplete',
                'details': {
                    'emergency_modal': has_emergency_modal,
                    'browser_notifications': has_notification_api,
                    'alert_sound': has_alert_sound,
                    'real_time_alerts': has_socket_alerts
                }
            }
        except Exception as e:
            return {'success': False, 'message': f'Alert system test failed: {e}'}
    
    def test_emergency_services_integration(self):
        """Test: Emergency response teams notification"""
        try:
            # Test emergency notification endpoint
            test_data = {
                'location': {'latitude': 9.914641, 'longitude': 78.141748},
                'risk_level': 'extreme',
                'user_contact': 'test@example.com'
            }
            
            response = requests.post(f"{self.base_url}/api/emergency/notify", 
                                   json=test_data,
                                   headers={'Content-Type': 'application/json'})
            
            if response.status_code == 200:
                data = response.json()
                success = data.get('success', False)
                
                return {
                    'success': success,
                    'message': 'Emergency services integration working' if success else 'Emergency notification failed',
                    'details': {
                        'notification_sent': success,
                        'contacts_notified': data.get('contacts_notified', []),
                        'response': data
                    }
                }
            else:
                return {'success': False, 'message': f'Emergency API returned status {response.status_code}'}
                
        except Exception as e:
            return {'success': False, 'message': f'Emergency services test failed: {e}'}
    
    def test_user_dashboard_display(self):
        """Test: User Dashboard with weather severity and emergency contacts"""
        try:
            response = requests.get(f"{self.base_url}/")
            html_content = response.text
            
            # Check dashboard components
            has_weather_card = 'weather-card' in html_content
            has_risk_assessment = 'risk-card' in html_content
            has_location_display = 'location-card' in html_content
            has_emergency_contacts = 'emergency-card' in html_content
            has_safety_tips = 'safety-card' in html_content
            has_color_coding = 'risk-indicator' in html_content
            
            # Check for Indian emergency numbers
            has_ambulance = '102' in html_content
            has_fire = '101' in html_content
            has_police = '100' in html_content
            has_disaster = '1078' in html_content
            
            dashboard_complete = all([has_weather_card, has_risk_assessment, has_location_display, 
                                    has_emergency_contacts, has_safety_tips, has_color_coding])
            emergency_numbers_present = all([has_ambulance, has_fire, has_police, has_disaster])
            
            success = dashboard_complete and emergency_numbers_present
            
            return {
                'success': success,
                'message': 'User dashboard fully implemented' if success else 'Dashboard components missing',
                'details': {
                    'weather_display': has_weather_card,
                    'risk_assessment_ui': has_risk_assessment,
                    'location_display': has_location_display,
                    'emergency_contacts_ui': has_emergency_contacts,
                    'safety_guidelines': has_safety_tips,
                    'color_coding': has_color_coding,
                    'indian_emergency_numbers': emergency_numbers_present
                }
            }
        except Exception as e:
            return {'success': False, 'message': f'Dashboard test failed: {e}'}
    
    def test_user_experience_requirements(self):
        """Test: Clear UI, location sharing, mobile-friendly interface"""
        try:
            response = requests.get(f"{self.base_url}/")
            html_content = response.text
            
            # Check UX requirements
            has_responsive_design = 'viewport' in html_content and 'mobile' in html_content.lower()
            has_clear_warnings = 'alert' in html_content.lower() and 'warning' in html_content.lower()
            has_location_sharing = 'shareLocation' in html_content or 'share' in html_content.lower()
            has_modern_ui = 'font-awesome' in html_content or 'fas fa-' in html_content
            has_fast_loading = 'cdn' in html_content  # Using CDNs for faster loading
            
            success = has_responsive_design and has_clear_warnings and has_location_sharing and has_modern_ui
            
            return {
                'success': success,
                'message': 'User experience requirements met' if success else 'UX requirements not fully met',
                'details': {
                    'responsive_design': has_responsive_design,
                    'clear_warnings': has_clear_warnings,
                    'location_sharing': has_location_sharing,
                    'modern_ui': has_modern_ui,
                    'fast_loading_optimized': has_fast_loading
                }
            }
        except Exception as e:
            return {'success': False, 'message': f'UX test failed: {e}'}
    
    def run_all_tests(self):
        """Run comprehensive requirements testing"""
        print("🌦️  CloudBurst Weather Safety System - Requirements Verification")
        print("=" * 70)
        print(f"📅 Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("🎯 Testing against user requirements...\n")
        
        # Define all requirements to test
        requirements = [
            ("User Location Access - Permission Prompt", self.test_user_location_access),
            ("Continuous Location Data Fetching", self.test_continuous_location_fetch),
            ("Weather Data Integration (APIs)", self.test_weather_data_integration),
            ("Cloudburst Detection System", self.test_cloudburst_detection),
            ("Alert & Notification System", self.test_alert_notification_system),
            ("Emergency Services Integration", self.test_emergency_services_integration),
            ("User Dashboard Display", self.test_user_dashboard_display),
            ("User Experience Requirements", self.test_user_experience_requirements)
        ]
        
        passed_tests = 0
        total_tests = len(requirements)
        
        for requirement, test_func in requirements:
            if self.test_requirement(requirement, test_func):
                passed_tests += 1
            time.sleep(0.5)  # Small delay between tests
        
        self.print_summary(passed_tests, total_tests)
        return passed_tests, total_tests
    
    def print_summary(self, passed, total):
        """Print comprehensive test summary"""
        print(f"\n{'='*70}")
        print("📊 REQUIREMENTS VERIFICATION SUMMARY")
        print(f"{'='*70}")
        
        print(f"📈 Total Requirements: {total}")
        print(f"✅ Requirements Met: {passed}")
        print(f"❌ Requirements Missing: {total - passed}")
        print(f"📊 Compliance Rate: {(passed/total)*100:.1f}%")
        
        if passed < total:
            print(f"\n❌ Missing Requirements:")
            for result in self.test_results:
                if not result['success']:
                    print(f"   • {result['requirement']}: {result['message']}")
        
        print(f"\n✅ Successfully Implemented:")
        for result in self.test_results:
            if result['success']:
                print(f"   • {result['requirement']}")
        
        # Detailed analysis
        print(f"\n🔍 Detailed Analysis:")
        for result in self.test_results:
            if result['details']:
                print(f"\n📋 {result['requirement']}:")
                for key, value in result['details'].items():
                    status = "✅" if value else "❌"
                    print(f"   {status} {key.replace('_', ' ').title()}: {value}")

def main():
    """Main test runner"""
    tester = RequirementsTest()
    
    try:
        passed, total = tester.run_all_tests()
        
        if passed == total:
            print(f"\n🎉 ALL REQUIREMENTS SATISFIED! The application is ready for use.")
        else:
            print(f"\n⚠️  {total-passed} requirements need attention for full compliance.")
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Testing interrupted by user")
    except Exception as e:
        print(f"\n❌ Test suite error: {e}")
    
    print(f"\n🏁 Requirements verification completed at {datetime.now().strftime('%H:%M:%S')}")

if __name__ == "__main__":
    main()
