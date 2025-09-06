import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from twilio.rest import Client
from datetime import datetime
import logging
import requests
import json
from typing import Dict, List, Optional

class NotificationService:
    def __init__(self, config):
        self.config = config
        self.twilio_client = None
        self.logger = logging.getLogger(__name__)
        
        # Initialize Twilio client if credentials are provided
        if config.TWILIO_ACCOUNT_SID and config.TWILIO_AUTH_TOKEN:
            try:
                self.twilio_client = Client(config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)
                self.logger.info("Twilio client initialized successfully")
            except Exception as e:
                self.logger.error(f"Failed to initialize Twilio client: {e}")
    
    def send_sms_alert(self, phone_number, message, risk_level='moderate'):
        """Send SMS alert to user"""
        if not self.twilio_client:
            self.logger.warning("Twilio client not available - SMS not sent")
            return False
        
        try:
            # Format message based on risk level
            formatted_message = self._format_sms_message(message, risk_level)
            
            message = self.twilio_client.messages.create(
                body=formatted_message,
                from_=self.config.TWILIO_PHONE_NUMBER,
                to=phone_number
            )
            
            self.logger.info(f"SMS sent successfully to {phone_number}: {message.sid}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send SMS to {phone_number}: {e}")
            return False
    
    def send_emergency_sms(self, phone_number, location, risk_level):
        """Send emergency SMS with location and risk information"""
        if not self.twilio_client:
            return False
        
        try:
            emergency_message = self._create_emergency_message(location, risk_level)
            
            message = self.twilio_client.messages.create(
                body=emergency_message,
                from_=self.config.TWILIO_PHONE_NUMBER,
                to=phone_number
            )
            
            self.logger.info(f"Emergency SMS sent to {phone_number}: {message.sid}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send emergency SMS: {e}")
            return False
    
    def notify_emergency_services(self, location, risk_level, user_contact, weather_data=None):
        """Notify emergency services about the situation"""
        if not self.config.EMERGENCY_NOTIFICATION_ENABLED:
            self.logger.info("Emergency notifications disabled")
            return False
        
        try:
            emergency_data = {
                'timestamp': datetime.now().isoformat(),
                'location': location,
                'risk_level': risk_level,
                'user_contact': user_contact,
                'coordinates': f"{location.get('latitude', 'N/A')}, {location.get('longitude', 'N/A')}",
                'weather_conditions': weather_data,
                'flood_risk': weather_data.get('flood_risk', {}) if weather_data else {},
                'evacuation_centers': self._get_nearby_evacuation_centers(location)
            }
            
            # Notify all emergency response teams
            notification_results = []
            
            for team_name, team_info in self.config.EMERGENCY_RESPONSE_TEAMS.items():
                result = self._notify_emergency_team(team_name, team_info, emergency_data)
                notification_results.append({
                    'team': team_name,
                    'success': result,
                    'contact': team_info['phone']
                })
            
            # Send consolidated emergency email
            email_sent = self._send_emergency_email(emergency_data)
            
            # Log the emergency notification
            self.logger.critical(f"EMERGENCY NOTIFICATION: {emergency_data}")
            
            return {
                'overall_success': any(r['success'] for r in notification_results),
                'team_notifications': notification_results,
                'email_sent': email_sent
            }
            
        except Exception as e:
            self.logger.error(f"Failed to notify emergency services: {e}")
            return False
    
    def send_bulk_alerts(self, phone_numbers, message, risk_level):
        """Send alerts to multiple phone numbers"""
        results = []
        
        for phone_number in phone_numbers:
            result = self.send_sms_alert(phone_number, message, risk_level)
            results.append({
                'phone_number': phone_number,
                'success': result
            })
        
        return results
    
    def _format_sms_message(self, message, risk_level):
        """Format SMS message based on risk level"""
        risk_prefixes = {
            'extreme': '🚨 EXTREME ALERT',
            'severe': '⚠️ SEVERE WARNING',
            'moderate': '🌧️ WEATHER ALERT',
            'low': '🌤️ WEATHER UPDATE'
        }
        
        prefix = risk_prefixes.get(risk_level, '📱 WEATHER ALERT')
        timestamp = datetime.now().strftime('%H:%M')
        
        formatted_message = f"{prefix} [{timestamp}]\n\n{message}\n\nStay safe and monitor weather updates."
        
        # Ensure message is within SMS length limits
        if len(formatted_message) > 160:
            formatted_message = formatted_message[:157] + "..."
        
        return formatted_message
    
    def _create_emergency_message(self, location, risk_level):
        """Create emergency SMS message with location"""
        lat = location.get('latitude', 'N/A')
        lon = location.get('longitude', 'N/A')
        
        message = f"""🚨 EMERGENCY WEATHER ALERT

Risk Level: {risk_level.upper()}
Location: {lat}, {lon}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Severe weather conditions detected. Immediate assistance may be required.

Google Maps: https://maps.google.com/?q={lat},{lon}

This is an automated alert from CloudBurst Weather Safety System."""
        
        return message
    
    def _send_emergency_email(self, emergency_data):
        """Send email notification to emergency services"""
        try:
            # Email configuration (you would set these in environment variables)
            smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
            smtp_port = int(os.getenv('SMTP_PORT', '587'))
            email_user = os.getenv('EMAIL_USER', '')
            email_password = os.getenv('EMAIL_PASSWORD', '')
            
            if not email_user or not email_password:
                self.logger.warning("Email credentials not configured")
                return False
            
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = email_user
            msg['To'] = self.config.EMERGENCY_EMAIL
            msg['Subject'] = f"EMERGENCY WEATHER ALERT - {emergency_data['risk_level'].upper()}"
            
            # Email body
            body = f"""
EMERGENCY WEATHER ALERT NOTIFICATION

Timestamp: {emergency_data['timestamp']}
Risk Level: {emergency_data['risk_level'].upper()}
Location Coordinates: {emergency_data['coordinates']}
User Contact: {emergency_data['user_contact']}

Google Maps Link: https://maps.google.com/?q={emergency_data['location'].get('latitude', 'N/A')},{emergency_data['location'].get('longitude', 'N/A')}

This is an automated alert from the CloudBurst Weather Safety System.
Immediate attention may be required for the affected area.

System Details:
- Alert generated at: {emergency_data['timestamp']}
- Weather monitoring system: CloudBurst Predictor
- Alert type: Automated emergency notification

Please verify the situation and take appropriate action if necessary.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(email_user, email_password)
            text = msg.as_string()
            server.sendmail(email_user, self.config.EMERGENCY_EMAIL, text)
            server.quit()
            
            self.logger.info(f"Emergency email sent to {self.config.EMERGENCY_EMAIL}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send emergency email: {e}")
            return False
    
    def test_notification_system(self):
        """Test the notification system components"""
        results = {
            'twilio_available': self.twilio_client is not None,
            'emergency_email_configured': bool(self.config.EMERGENCY_EMAIL),
            'emergency_notifications_enabled': self.config.EMERGENCY_NOTIFICATION_ENABLED
        }
        
        self.logger.info(f"Notification system test results: {results}")
        return results
    
    def _notify_emergency_team(self, team_name: str, team_info: Dict, emergency_data: Dict) -> bool:
        """Notify specific emergency response team"""
        try:
            # Send SMS to emergency team if phone number available
            if team_info.get('phone') and self.twilio_client:
                emergency_message = self._create_team_emergency_message(team_name, emergency_data)
                sms_sent = self.send_sms_alert(team_info['phone'], emergency_message, 'extreme')
                
                if sms_sent:
                    self.logger.info(f"Emergency SMS sent to {team_name}")
            
            # Send email to emergency team
            if team_info.get('email'):
                email_sent = self._send_team_emergency_email(team_name, team_info['email'], emergency_data)
                if email_sent:
                    self.logger.info(f"Emergency email sent to {team_name}")
            
            # Call API endpoint if available
            if team_info.get('api_endpoint'):
                api_called = self._call_emergency_api(team_info['api_endpoint'], emergency_data)
                if api_called:
                    self.logger.info(f"Emergency API called for {team_name}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to notify {team_name}: {e}")
            return False
    
    def _create_team_emergency_message(self, team_name: str, emergency_data: Dict) -> str:
        """Create emergency message for specific team"""
        location = emergency_data['location']
        risk_level = emergency_data['risk_level']
        
        team_specific_messages = {
            'fire_department': f"🚨 FIRE DEPT ALERT: Severe weather emergency at {location.get('latitude', 'N/A')}, {location.get('longitude', 'N/A')}. Risk: {risk_level.upper()}. Potential flooding/storm damage.",
            'ambulance_service': f"🚨 MEDICAL ALERT: Weather emergency requiring potential medical assistance at {location.get('latitude', 'N/A')}, {location.get('longitude', 'N/A')}. Risk: {risk_level.upper()}.",
            'police': f"🚨 POLICE ALERT: Severe weather emergency requiring traffic/evacuation assistance at {location.get('latitude', 'N/A')}, {location.get('longitude', 'N/A')}. Risk: {risk_level.upper()}.",
            'disaster_management': f"🚨 DISASTER ALERT: Cloudburst/flood emergency at {location.get('latitude', 'N/A')}, {location.get('longitude', 'N/A')}. Risk: {risk_level.upper()}. Immediate response required."
        }
        
        base_message = team_specific_messages.get(team_name, f"🚨 EMERGENCY: Severe weather at {location.get('latitude', 'N/A')}, {location.get('longitude', 'N/A')}")
        
        return f"{base_message}\n\nTime: {emergency_data['timestamp']}\nMaps: https://maps.google.com/?q={location.get('latitude', 'N/A')},{location.get('longitude', 'N/A')}"
    
    def _send_team_emergency_email(self, team_name: str, team_email: str, emergency_data: Dict) -> bool:
        """Send emergency email to specific team"""
        try:
            smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
            smtp_port = int(os.getenv('SMTP_PORT', '587'))
            email_user = os.getenv('EMAIL_USER', '')
            email_password = os.getenv('EMAIL_PASSWORD', '')
            
            if not email_user or not email_password:
                return False
            
            msg = MIMEMultipart()
            msg['From'] = email_user
            msg['To'] = team_email
            msg['Subject'] = f"URGENT: {team_name.upper()} EMERGENCY RESPONSE REQUIRED"
            
            body = f"""
URGENT EMERGENCY RESPONSE REQUIRED

Team: {team_name.upper()}
Timestamp: {emergency_data['timestamp']}
Risk Level: {emergency_data['risk_level'].upper()}
Location: {emergency_data['coordinates']}
User Contact: {emergency_data['user_contact']}

WEATHER CONDITIONS:
{json.dumps(emergency_data.get('weather_conditions', {}), indent=2)}

FLOOD RISK ASSESSMENT:
{json.dumps(emergency_data.get('flood_risk', {}), indent=2)}

NEARBY EVACUATION CENTERS:
{json.dumps(emergency_data.get('evacuation_centers', []), indent=2)}

Google Maps: https://maps.google.com/?q={emergency_data['location'].get('latitude', 'N/A')},{emergency_data['location'].get('longitude', 'N/A')}

This is an automated alert from CloudBurst Weather Safety System.
Immediate response may be required.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(email_user, email_password)
            server.sendmail(email_user, team_email, msg.as_string())
            server.quit()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send email to {team_name}: {e}")
            return False
    
    def _call_emergency_api(self, api_endpoint: str, emergency_data: Dict) -> bool:
        """Call emergency service API endpoint"""
        try:
            if not api_endpoint:
                return False
            
            payload = {
                'alert_type': 'weather_emergency',
                'severity': emergency_data['risk_level'],
                'location': emergency_data['location'],
                'timestamp': emergency_data['timestamp'],
                'contact': emergency_data['user_contact'],
                'weather_data': emergency_data.get('weather_conditions', {}),
                'source': 'CloudBurst Weather Safety System'
            }
            
            response = requests.post(
                api_endpoint,
                json=payload,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code in [200, 201, 202]:
                self.logger.info(f"Emergency API call successful: {response.status_code}")
                return True
            else:
                self.logger.warning(f"Emergency API call failed: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"Emergency API call error: {e}")
            return False
    
    def _get_nearby_evacuation_centers(self, location: Dict) -> List[Dict]:
        """Get nearby evacuation centers for the location"""
        lat = location.get('latitude')
        lon = location.get('longitude')
        
        if not lat or not lon:
            return []
        
        evacuation_centers = []
        
        for area_name, area_info in self.config.FLOOD_PRONE_AREAS.items():
            for center in area_info.get('evacuation_centers', []):
                distance = self._calculate_distance(lat, lon, center['lat'], center['lon'])
                if distance <= 50:  # Within 50km
                    evacuation_centers.append({
                        'name': center['name'],
                        'distance_km': round(distance, 1),
                        'coordinates': {'lat': center['lat'], 'lon': center['lon']},
                        'area': area_name
                    })
        
        # Sort by distance
        evacuation_centers.sort(key=lambda x: x['distance_km'])
        return evacuation_centers[:10]  # Return top 10
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between coordinates in kilometers"""
        import math
        
        R = 6371  # Earth's radius in km
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c
    
    def send_evacuation_alert(self, phone_numbers: List[str], location: Dict, evacuation_centers: List[Dict]) -> Dict:
        """Send evacuation alerts with nearest safe locations"""
        results = []
        
        for phone_number in phone_numbers:
            message = self._create_evacuation_message(location, evacuation_centers)
            result = self.send_sms_alert(phone_number, message, 'extreme')
            results.append({
                'phone_number': phone_number,
                'success': result
            })
        
        return {
            'total_sent': len([r for r in results if r['success']]),
            'total_failed': len([r for r in results if not r['success']]),
            'details': results
        }
    
    def _create_evacuation_message(self, location: Dict, evacuation_centers: List[Dict]) -> str:
        """Create evacuation alert message"""
        message = f"🚨 EVACUATION ALERT\n\nImmediate evacuation recommended due to severe weather conditions.\n\n"
        
        if evacuation_centers:
            nearest_center = evacuation_centers[0]
            message += f"NEAREST SAFE LOCATION:\n{nearest_center['name']} ({nearest_center['distance_km']}km away)\n"
            message += f"Location: https://maps.google.com/?q={nearest_center['coordinates']['lat']},{nearest_center['coordinates']['lon']}\n\n"
        
        message += "Follow local emergency instructions. Stay safe!"
        
        return message
    
    def get_emergency_contact_info(self) -> Dict:
        """Get comprehensive emergency contact information"""
        return {
            'emergency_numbers': self.config.EMERGENCY_CONTACTS,
            'response_teams': {
                team: {
                    'phone': info['phone'],
                    'email': info['email'],
                    'api_available': bool(info.get('api_endpoint'))
                }
                for team, info in self.config.EMERGENCY_RESPONSE_TEAMS.items()
            },
            'notification_capabilities': {
                'sms_enabled': self.twilio_client is not None,
                'email_enabled': bool(os.getenv('EMAIL_USER')),
                'api_integration': any(
                    bool(info.get('api_endpoint')) 
                    for info in self.config.EMERGENCY_RESPONSE_TEAMS.values()
                )
            }
        }
