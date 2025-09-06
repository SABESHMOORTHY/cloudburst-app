# CloudBurst Weather Safety System

A comprehensive real-time weather monitoring and cloudburst detection web application focused on user safety and emergency preparedness.

## 🌟 Features

### Core Functionality
- **Real-time Weather Monitoring**: Continuous weather data fetching from OpenWeather API
- **Cloudburst Prediction**: Advanced ML-based prediction system with rule-based enhancements
- **Location Tracking**: GPS-based user location monitoring with privacy controls
- **Emergency Alerts**: Instant notifications for severe weather conditions
- **Emergency Services Integration**: Direct contact with ambulance, fire, police, and disaster management

### User Safety Features
- **Color-coded Risk Indicators**: Visual severity levels (Normal, Moderate, Severe, Extreme)
- **Real-time Notifications**: Browser notifications and SMS alerts
- **Emergency Contacts**: One-click access to emergency services
- **Location Sharing**: Quick location sharing with emergency contacts
- **Safety Guidelines**: Context-aware safety tips based on current conditions

### Technical Features
- **WebSocket Communication**: Real-time updates using Flask-SocketIO
- **Responsive Design**: Mobile-friendly interface optimized for emergency use
- **Offline Capability**: Basic functionality works without internet
- **Map Integration**: Google Maps integration for location visualization
- **Background Monitoring**: Continuous weather monitoring even when app is minimized

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- OpenWeather API key (free at openweathermap.org)
- Optional: Twilio account for SMS notifications
- Optional: Google Maps API key for enhanced mapping

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd CloudBurst-Predictor-main
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env file with your API keys
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the application**
   Open your browser and navigate to `http://localhost:5000`

## ⚙️ Configuration

### Required Configuration
Create a `.env` file with the following variables:

```env
# Required: OpenWeather API Key
OPENWEATHER_API_KEY=your_openweather_api_key_here

# Optional: SMS Notifications
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# Optional: Enhanced Mapping
GOOGLE_MAPS_API_KEY=your_google_maps_api_key

# Flask Configuration
SECRET_KEY=your_secret_key_here
FLASK_ENV=development
```

### API Keys Setup

#### OpenWeather API (Required)
1. Visit [OpenWeatherMap](https://openweathermap.org/api)
2. Sign up for a free account
3. Generate an API key
4. Add to your `.env` file

#### Twilio SMS (Optional)
1. Create account at [Twilio](https://www.twilio.com/)
2. Get Account SID and Auth Token
3. Purchase a phone number
4. Add credentials to `.env` file

#### Google Maps (Optional)
1. Visit [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Maps JavaScript API
3. Create API key
4. Add to `.env` file

## 📱 Usage

### First Time Setup
1. **Location Permission**: Allow location access when prompted
2. **Notification Permission**: Enable browser notifications for alerts
3. **Emergency Contacts**: Review and customize emergency contact numbers

### Daily Use
1. **Monitor Dashboard**: Check current weather and risk levels
2. **Stay Alert**: Watch for color-coded risk indicators
3. **Emergency Response**: Use one-click emergency features if needed

### Risk Levels
- **🟢 Normal (Low Risk)**: Safe weather conditions
- **🟡 Moderate Risk**: Stay alert, monitor conditions
- **🟠 Severe Risk**: Avoid outdoor activities, seek shelter
- **🔴 Extreme Risk**: Emergency situation, contact authorities

## 🛡️ Emergency Features

### Automatic Alerts
- **Extreme Weather**: Immediate browser and SMS notifications
- **Emergency Services**: Automatic notification to relevant authorities
- **Location Sharing**: GPS coordinates shared with emergency contacts

### Manual Emergency Actions
- **One-Click Calling**: Direct dial to emergency services
- **Location Broadcasting**: Share precise location with contacts
- **Emergency Notification**: Alert all emergency services simultaneously

### Emergency Contacts (India)
- **Ambulance**: 102
- **Fire Service**: 101
- **Police**: 100
- **Disaster Helpline**: 1078
- **Women Helpline**: 1091

## 🧪 Testing

### Test the Cloudburst Model
```bash
python test_model.py
```

### Test Cases (from memory)
Use these weather conditions to test different risk scenarios:

**Severe Cloudburst Conditions:**
- Temp: 15.5°C, Humidity: 95%, Wind: 25.5 km/h, Pressure: 1005 mb
- Temp: 18.0°C, Humidity: 98%, Wind: 30.0 km/h, Pressure: 1000 mb

**Normal Weather Conditions:**
- Temp: 9.47°C, Humidity: 89%, Wind: 14.12 km/h, Pressure: 1015.13 mb
- Temp: 18.75°C, Humidity: 65%, Wind: 6.2 km/h, Pressure: 1020.25 mb

## 🏗️ Architecture

### Backend Components
- **Flask Application**: Main web server and API endpoints
- **SocketIO Server**: Real-time communication with clients
- **Weather Monitor**: Continuous weather data processing
- **Notification Service**: SMS and email alert system
- **ML Model**: Cloudburst prediction using scikit-learn

### Frontend Components
- **Responsive Dashboard**: Real-time weather display
- **Location Services**: GPS tracking and mapping
- **Alert System**: Visual and audio notifications
- **Emergency Interface**: Quick access to emergency features

### Data Flow
1. **Location Capture**: GPS coordinates from user device
2. **Weather Fetching**: Real-time data from OpenWeather API
3. **Risk Assessment**: ML model + rule-based analysis
4. **Alert Generation**: Risk-based notification system
5. **Emergency Response**: Automated emergency service notification

## 🔒 Privacy & Security

### Data Protection
- **Location Data**: Stored temporarily, not persisted
- **User Information**: Minimal data collection
- **API Keys**: Secure environment variable storage
- **Communications**: HTTPS encryption for all data transfer

### Privacy Controls
- **Location Permission**: User-controlled GPS access
- **Notification Settings**: Customizable alert preferences
- **Data Retention**: Automatic cleanup of temporary data

## 🚀 Deployment

### Local Development
```bash
python app.py
```

### Production Deployment
1. **Set Environment**: `FLASK_ENV=production`
2. **Configure Security**: Update secret keys and API credentials
3. **Use WSGI Server**: Deploy with Gunicorn or similar
4. **Enable HTTPS**: Use SSL certificates for secure communication
5. **Database Setup**: Configure persistent storage if needed

### Docker Deployment (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### Code Standards
- Follow PEP 8 for Python code
- Use meaningful variable names
- Add comments for complex logic
- Test all emergency features carefully

## 📞 Support

### Emergency Support
- **Life-threatening situations**: Call local emergency services immediately
- **Technical issues during emergency**: Use backup communication methods

### Technical Support
- **GitHub Issues**: Report bugs and feature requests
- **Documentation**: Check README and code comments
- **Community**: Join discussions and share improvements

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This application is designed to assist with weather monitoring and emergency preparedness. It should not be the sole source of weather information during critical situations. Always follow official weather advisories and emergency protocols from local authorities.

## 🙏 Acknowledgments

- **OpenWeatherMap**: Weather data API
- **Indian Meteorological Department**: Weather monitoring standards
- **Emergency Services**: Integration guidelines and protocols
- **Open Source Community**: Libraries and frameworks used

---

**Stay Safe, Stay Informed** 🌦️⚡

# Project Name: CloudBurst Prediction System
# PS Code : 1374

## Team Name: Cloud Titans
- Team Members: Damya K. Shukla
                Vaishnavi V. Chavda
                Hetvi R. Vaghela
                Maitri S. Khatwala
                Alok G. Patel
                Jenil R. Poria
- Contact Email:
9898018499|damyashuk@gmail.com
6352898444|vaishnavichavda1809@gmail.com
9016992671|vaghelahetvi36@gmail.com
7779031535|mskhatwala@gmail.com
9016934682|bp131043@gmail.com
7069557660|poriajenil696@gmail.com

## Project Overview 🚀
The Cloudburst Prediction System is a cutting-edge technological solution designed to address the pressing challenge of predicting and mitigating cloudburst events. Cloudbursts are sudden and intense rainfall events that can lead to devastating flash floods, landslides, and infrastructure damage. The system's primary purpose is to save lives, protect property, and enhance disaster preparedness by accurately forecasting cloudbursts and providing timely warnings.

## Tech Stack 💻

Here are the technologies and tools we used to build our AI solution:


## Project Features and Functionality ✨

Main Features and Functionalities:

Real-time Monitoring: The system continuously monitors meteorological data, including rainfall intensity, humidity, and atmospheric pressure, in real time.

User-Friendly Interface: Offers an intuitive and user-friendly web and mobile app interface accessible to the public and authorities alike.


User Interaction:

Location Selection: Users input their location or use GPS to automatically identify their position.

Customization: Users can customize notification settings and view historical data to stay informed and make informed decisions.


Benefits for Users:

1. Safety: Users gain timely alerts and information about impending cloudburst events, enabling them to take immediate safety precautions or evacuate if necessary.

2. Property Protection: By receiving accurate predictions and warnings, users can safeguard their homes, belongings, and assets from cloudburst-related damage.

## How It Works 🛠️
Provide a high-level overview of how our AI solution works. You can use diagrams or flowcharts to make it easier to understand. Explain the key components, data flow, and the AI/ML techniques utilized.

Start
|
|--> Data Collection --> Data Preprocessing --> Feature Extraction --> Data Fusion --> Machine Learning Model
|                                                      |
|                                                      |
|                                                      v
|                                                  Prediction
|                                                      |
|                                                      v
|                                                  Alert Generation --> Alert Distribution
|                                                      |
|                                                      v
|                                                  Visualization
|                                                      |
|                                                      v
|                                                  Historical Data Access
|                                                      |
|                                                      v
|                                                  User Interaction --> Education and Resources
|
End

## Challenges and Solutions 🧠
Share any challenges our team faced during development and how you overcame them. This can include technical obstacles, data-related issues, or creative roadblocks.

## Future Enhancements 🚧
Detail the future improvements and additional features your plan to implement in our AI project. This could include expanding the model's capabilities, integrating new data sources, or enhancing the user experience.


1. Advanced Data Sources:
   - Explore partnerships with meteorological agencies and research institutions to access the latest data sources, including remote sensing, weather radars, and climate models.

2. Machine Learning Enhancements:
   - Continuously refine and expand machine learning models, incorporating deep learning techniques for improved accuracy in cloudburst prediction.

3. Multi-Modal Prediction:
   - Develop the capability to predict multiple aspects of cloudburst events, including rainfall intensity, duration, and potential for flash floods or landslides.

4. Hydrological Modeling:
   - Integrate hydrological modeling to assess the impact of cloudbursts on local water systems, reservoirs, and rivers, providing more comprehensive risk assessments.


## Screenshots and Demos 📸
Showcase the visual aspects of our AI solution through screenshots or videos. If possible, include a link to a live demo or video demonstration.


## Acknowledgments 🙌

So glad to be a part of such enthusiast team, every member deserves 
## Get In Touch! 📬


| Team Member | LinkedIn | Kaggle | Email |

|Damya K. Shukla|https://www.linkedin.com/in/damya-shukla-95227227a/|---|damyashuk@gmail.com|

|Vaishnavi V. Chavda|---|---|vaishnavichavda1809@gmail.com|

|Hetvi R. Vaghela|https://www.linkedin.com/in/hetvi-vaghela-611804271/|---|vaghelahetvi36@gmail.com|

|Maitri S. Khatwala|https://www.linkedin.com/in/maitri-k-a73594226/|---|mskhatwala@gmail.com|

|Alok G. Patel|https://www.linkedin.com/in/alok-patel-a4b092270/|---|bp131043@gmail.com|

|Jenil R. Poria|https://www.linkedin.com/in/jenil-poria-b34502263/|---|poriajenil696@gmail.com|

| Naqibahmed Kadri | [![LinkedIn](https://img.shields.io/badge/LinkedIn-%230077B5.svg?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/naqibahmed-kadri/) | [![Kaggle](https://img.shields.io/badge/Kaggle-%2320B2AA.svg?style=for-the-badge&logo=kaggle)](https://www.kaggle.com/nakibahmedkadri) | [naqibahmedkadri@gmail.com](mailto:naqibahmedkadri@gmail.com) |



---


[Add any additional sections or content specific to our project here.]
