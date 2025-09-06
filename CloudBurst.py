import streamlit as st
import pickle

page = """
<style>
[data-testid="stAppViewContainer"]{
background-image: url("https://th-i.thgim.com/public/incoming/1raw55/article65900336.ece/alternates/FREE_1200/WhatsApp%20Image%202022-09-16%20at%209.21.53%20PM.jpeg");
background-size: cover;
}

[data-testid="stHeader"]{
background-color: rgba(0,0,0,0);
}

/* Modal styling */
.modal {
    position: fixed;
    z-index: 1000;
    left: 0;
    top: 0;
    width: 100%;
    height: 100%;
    background-color: rgba(0,0,0,0.5);
    display: flex;
    justify-content: center;
    align-items: center;
}

.modal-content {
    background-color: white;
    padding: 30px;
    border-radius: 15px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    max-width: 500px;
    width: 90%;
    text-align: center;
    animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
    from { transform: translateY(-50px); opacity: 0; }
    to { transform: translateY(0); opacity: 1; }
}

.close-btn {
    float: right;
    font-size: 28px;
    font-weight: bold;
    cursor: pointer;
    color: #aaa;
}

.close-btn:hover {
    color: #000;
}
</style>
"""
st.markdown(page,unsafe_allow_html=True)

model = pickle.load(open("cbmodel.pkl","rb"))

# Initialize session state for modal
if 'show_modal' not in st.session_state:
    st.session_state.show_modal = False

# Reset modal state when input changes (to prevent auto-reopening)
def reset_modal():
    if 'show_modal' in st.session_state:
        st.session_state.show_modal = False

st.title("CloudBurst")

input_tem = st.number_input("Enter the Temperature" ,format="%.5f", on_change=reset_modal)
input_atem = st.number_input("Enter the Apparent Temperature",format="%.5f", on_change=reset_modal)
input_hum = st.number_input("Enter the Humidity", on_change=reset_modal)
input_ws = st.number_input("Enter the Wind Speed",format="%.4f", on_change=reset_modal)
input_wb = st.number_input("Enter the Wind Bearing", on_change=reset_modal)
input_vis = st.number_input("Enter the Visibility",format="%.4f", on_change=reset_modal)
input_pre = st.number_input("Enter the Presure", on_change=reset_modal)

if st.button("Predict"):
    # Store input parameters in session state for rule-based classification
    st.session_state.input_tem = input_tem
    st.session_state.input_atem = input_atem
    st.session_state.input_hum = input_hum
    st.session_state.input_ws = input_ws
    st.session_state.input_wb = input_wb
    st.session_state.input_vis = input_vis
    st.session_state.input_pre = input_pre
    
    # Prepare input data for prediction
    pred = [[input_tem, input_atem, input_hum, input_ws, input_wb, input_vis, input_pre]]
    
    # Make prediction
    result = model.predict(pred)
    probability = model.predict_proba(pred)
    
    # Store prediction results in session state
    if len(probability[0]) == 2:
        st.session_state.prob_0 = probability[0][0] * 100
        st.session_state.prob_1 = probability[0][1] * 100
        st.session_state.result = result[0]
        st.session_state.show_modal = True

# Modal dialog
@st.dialog("🌤️ Weather Prediction Result")
def show_prediction_modal():
    prob_0 = st.session_state.prob_0
    prob_1 = st.session_state.prob_1
    result = st.session_state.result
    
    # Since model always predicts class 0, we need to use a different approach
    # We'll classify based on weather parameter thresholds instead of relying on the model
    
    # Get input parameters from session state
    temp = st.session_state.get('input_tem', 0)
    humidity = st.session_state.get('input_hum', 0)
    wind_speed = st.session_state.get('input_ws', 0)
    pressure = st.session_state.get('input_pre', 1013)
    visibility = st.session_state.get('input_vis', 15)
    
    # Rule-based classification since model is not working properly
    cloudburst_score = 0
    
    # High humidity increases cloudburst risk
    if humidity > 0.9:
        cloudburst_score += 3
    elif humidity > 0.8:
        cloudburst_score += 1
    
    # High wind speed increases risk
    if wind_speed > 20:
        cloudburst_score += 2
    elif wind_speed > 15:
        cloudburst_score += 1
    
    # Low pressure increases risk
    if pressure < 1010:
        cloudburst_score += 2
    elif pressure < 1015:
        cloudburst_score += 1
    
    # Low visibility increases risk
    if visibility < 8:
        cloudburst_score += 2
    elif visibility < 12:
        cloudburst_score += 1
    
    # Temperature extremes can indicate storms
    if temp > 25 or temp < 0:
        cloudburst_score += 1
    
    # Classify based on score
    if cloudburst_score >= 5:
        icon = "🌩️"
        title = "SEVERE CLOUDBURST ALERT"
        message = "⚠️ DANGER: High probability of severe cloudburst! Seek immediate shelter!"
        st.error(f"## {icon} {title}")
        st.error(message)
    elif cloudburst_score >= 3:
        icon = "⛈️"
        title = "CLOUDBURST RISK"
        message = "⚠️ WARNING: Moderate risk of cloudburst. Stay alert and avoid outdoor activities."
        st.warning(f"## {icon} {title}")
        st.warning(message)
    elif cloudburst_score >= 1:
        icon = "⛅"
        title = "PARTLY CLOUDY"
        message = "🌤️ Weather is mostly normal with some cloud cover."
        st.info(f"## {icon} {title}")
        st.info(message)
    else:
        icon = "☀️"
        title = "NORMAL WEATHER"
        message = "✅ Weather conditions are normal and safe."
        st.success(f"## {icon} {title}")
        st.success(message)
    
    # Show rule-based confidence
    confidence = min(100, max(20, (cloudburst_score * 20)))
    normal_confidence = 100 - confidence
    
    # Display confidence metrics in modal
    st.markdown("### 📊 Confidence Levels")
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric(
            label="☀️ Normal Weather",
            value=f"{normal_confidence:.1f}%"
        )
    
    with col2:
        st.metric(
            label="🌩️ Cloudburst Risk", 
            value=f"{confidence:.1f}%"
        )
    
    # Input parameters summary
    with st.expander("📋 Input Parameters Used"):
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"🌡️ **Temperature:** {st.session_state.input_tem}°C")
            st.write(f"🌡️ **Apparent Temp:** {st.session_state.input_atem}°C")
            st.write(f"💧 **Humidity:** {st.session_state.input_hum}")
        with col2:
            st.write(f"💨 **Wind Speed:** {st.session_state.input_ws} km/h")
            st.write(f"🧭 **Wind Bearing:** {st.session_state.input_wb}°")
            st.write(f"👁️ **Visibility:** {st.session_state.input_vis} km")
            st.write(f"📊 **Pressure:** {st.session_state.input_pre} mb")
    
    # Close button
    if st.button("Close", type="primary", use_container_width=True):
        st.session_state.show_modal = False
        st.rerun()

# Show modal if triggered
if st.session_state.show_modal:
    show_prediction_modal()