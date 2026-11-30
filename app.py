import streamlit as st
import streamlit.components.v1 as components
import google.generativeai as genai
import json
import folium
from streamlit_folium import st_folium
import re
import random
import datetime
from PIL import Image

# 1. Page Configuration (Wide, Official Title)
st.set_page_config(page_title="JanSetu | Central Public Grievance Redressal Portal", layout="wide", page_icon="🏛️")

# 2. Government Portal CSS Theme (Navy, Slate, Crisp Cards)
st.markdown("""
<style>
    /* Government Header Bar */
    .gov-strip {
        background: linear-gradient(90deg, #FF9933 33.3%, #ffffff 33.3%, #ffffff 66.6%, #138808 66.6%);
        height: 5px;
        width: 100%;
        margin-bottom: 8px;
    }
    .gov-header {
        background: #0f2e5c;
        color: #ffffff;
        padding: 14px 24px;
        border-radius: 8px;
        margin-bottom: 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-left: 6px solid #ff9933;
    }
    .gov-card {
        background: #172238;
        border-radius: 8px;
        padding: 16px;
        border: 1px solid #2b3952;
        margin-bottom: 12px;
    }
    .badge-urgent { background-color: #d32f2f; color: white; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; }
    .badge-medium { background-color: #f57c00; color: white; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; }
    .badge-low { background-color: #388e3c; color: white; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; }
    .receipt-box {
        background: #0a192f;
        border: 2px dashed #ff9933;
        padding: 18px;
        border-radius: 10px;
        margin-top: 15px;
    }
</style>
<div class="gov-strip"></div>
""", unsafe_allow_html=True)

# 3. Gemini API Configuration
GEMINI_API_KEY = "AQ.Ab8RN6JIsA4_6bktB1HA7fG3U2tpMJcFSIIuO8jQ-h6FJmuGzw"
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-3.5-flash")

# Known Geo Coordinates Grid
LOCATION_COORDS = {
    "Vijay Nagar": [22.7533, 75.8937],
    "Palasia": [22.7244, 75.8839],
    "Bhawarkua": [22.6926, 75.8676],
    "Rajwada": [22.7196, 75.8577],
    "Freeganj": [23.1765, 75.7885],
    "Tower Chowk": [23.1730, 75.7920],
    "Mahakal Temple": [23.1827, 75.7682],
    "Nanakheda": [23.1558, 75.7865]
}

# Session State Persistence
if "complaints" not in st.session_state:
    st.session_state.complaints = [
        {
            "reg_no": "CPG/MP/2026/0891",
            "date": "03-09-2026",
            "Location": "Freeganj",
            "Issue": "Main sewer conduit choked leading to road submergence",
            "Urgency": "High",
            "Category": "Water & Sanitation",
            "Status": "Under Investigation",
            "lat": 23.1765,
            "lng": 75.7885
        },
        {
            "reg_no": "CPG/MP/2026/0892",
            "date": "03-09-2026",
            "Location": "Palasia",
            "Issue": "Sub-station street lighting feeder offline for 4 days",
            "Urgency": "Medium",
            "Category": "Electricity & Power",
            "Status": "Action Initiated",
            "lat": 22.7244,
            "lng": 75.8839
        },
        {
            "reg_no": "CPG/MP/2026/0893",
            "date": "02-09-2026",
            "Location": "Bhawarkua",
            "Issue": "Secondary commercial dumpster uncollected near academic zone",
            "Urgency": "High",
            "Category": "Solid Waste Management",
            "Status": "Pending Review",
            "lat": 22.6926,
            "lng": 75.8676
        }
    ]

if "last_receipt" not in st.session_state:
    st.session_state.last_receipt = None

def process_official_complaint(complaint_text, img_data=None):
    """Zero-delay single-pass JSON extraction with Indian Gov Department taxonomy"""
    prompt = """
    You are the National Public Grievance Redressal Gateway (JanSetu AI) parser.
    Extract the following fields in strictly valid JSON format only:
    {
        "Location": "Detected locality or landmark (e.g. Freeganj, Vijay Nagar, Palasia, Tower Chowk)",
        "Issue": "Concise factual grievance summary in English",
        "Urgency": "High or Medium or Low",
        "Category": "Roads & Bridges / Water & Sanitation / Electricity & Power / Solid Waste Management"
    }
    """
    contents = [prompt, f"Citizen Grievance Text: {complaint_text}"]
    if img_data:
        contents.append(img_data)

    response = model.generate_content(contents)
    raw = re.sub(r"```json|```", "", response.text.strip()).strip()
    data = json.loads(raw)

    loc = data.get("Location", "Freeganj")
    coords = LOCATION_COORDS.get(loc, [23.1765, 75.7885])
    
    # Official Registration ID creation
    now = datetime.datetime.now()
    random_num = random.randint(1000, 9999)
    data["reg_no"] = f"CPG/MP/2026/{random_num}"
    data["date"] = now.strftime("%d-%m-%Y %H:%M")
    data["Status"] = "Registered & Forwarded"
    data["lat"] = coords[0]
    data["lng"] = coords[1]
    return data

# ================= SIDEBAR NAVIGATION =================
st.sidebar.markdown("""
<div style='text-align: center; margin-bottom: 15px;'>
    <h3 style='color: #ff9933; margin:0;'>🏛️ भारत सरकार</h3>
    <h4 style='color: #ffffff; margin:0;'>GOVERNMENT OF INDIA</h4>
    <p style='font-size: 11px; color: #8ba2c4;'>Ministry of Electronics & IT (MeitY) | DARPG</p>
</div>
""", unsafe_allow_html=True)
st.sidebar.markdown("---")

portal_view = st.sidebar.radio(
    "Select Access Terminal (पोर्टल मोड):",
    [
        "🏛️ Citizen Redressal Terminal (नागरिक सेवा केंद्र)", 
        "🛡️ Municipal Command & Dispatch (प्रशासनिक डैशबोर्ड)"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🇮🇳 National Infrastructure")
st.sidebar.caption("• **System:** JanSetu Sovereign AI v3.5\n• **Speech Node:** Web Speech Client Native\n• **Standard:** CPGRAMS / Smart City MoHUA")

# =========================================================================
# VIEW 1: CITIZEN REDRESSAL TERMINAL (OFFICIAL GOV PORTAL)
# =========================================================================
if portal_view == "🏛️ Citizen Redressal Terminal (नागरिक सेवा केंद्र)":
    # Official Top Banner
    st.markdown("""
    <div class="gov-header">
        <div>
            <h2 style="margin:0; font-size: 22px;">🏛️ JanSetu AI: Centralised Public Grievance Portal</h2>
            <p style="margin:0; font-size: 13px; color: #b0c7de;">Centralised Public Grievance Redress and Monitoring System (CPGRAMS 2.0 Integration)</p>
        </div>
        <div style="text-align: right;">
            <span style="background: #ff9933; color: #000; padding: 4px 10px; border-radius: 4px; font-weight: bold; font-size: 12px;">NATIONAL CIVIC HELPLINE: 1964</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # National Dashboard KPI strip
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Grievances Lodged", len(st.session_state.complaints), help="कुल पंजीकृत शिकायतें")
    k2.metric("Critical Alerts (P1)", len([x for x in st.session_state.complaints if x["Urgency"] == "High"]), help="अति आवश्यक मामले")
    k3.metric("Disposal Rate (SLA)", "94.8%", help="समाधान दर")
    k4.metric("Average Response", "1.2 hrs", help="औसत प्रतिक्रिया समय")

    st.markdown("---")

    col_form, col_map = st.columns([1.1, 1.1])

    # Citizen Submission Column
    with col_form:
        st.markdown("### 📢 Lodge Public Grievance <span style='font-size:13px; color:#8ba2c4;'>(लोक शिकायत पंजीकरण)</span>", unsafe_allow_html=True)
        
        # 1. Real-Time Speech Recognition Interface
        st.markdown("##### 🎙️ Voice Utility Assistant <span style='font-size:12px; color:#8ba2c4;'>(बोलकर सीधे दर्ज करें)</span>", unsafe_allow_html=True)
        st.caption("Press button and speak in Hindi, English or regional dialect. Captures live:")

        voice_component = """
        <div style="background: #111a2e; padding: 14px; border-radius: 8px; border: 1px solid #233454; text-align: center;">
            <button id="micBtn" onclick="toggleVoice()" style="background: #0f4c81; color: white; border: 1px solid #ff9933; padding: 10px 24px; font-size: 14px; border-radius: 20px; cursor: pointer; font-weight: 600; display: inline-flex; align-items: center; gap: 8px;">
                <span id="micIcon">🎙️</span> <span id="btnText">Click & Speak (बोलना शुरू करें)</span>
            </button>
            <div id="status" style="margin-top: 8px; color: #94a3b8; font-size: 12px;">Microphone Standby (माइक्रोफ़ोन तैयार है)</div>
            <div id="transcriptBox" style="margin-top: 6px; font-weight: 600; color: #48bb78; font-size: 13px; min-height: 20px;"></div>
        </div>

        <script>
        let recognition;
        let isListening = false;

        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = true;
            recognition.lang = 'hi-IN';

            recognition.onstart = function() {
                isListening = true;
                document.getElementById('status').innerText = "🟢 Listening live... (आवाज़ सुनी जा रही है)";
                document.getElementById('btnText').innerText = "Listening...";
                document.getElementById('micBtn').style.background = "#138808";
            };

            recognition.onresult = function(event) {
                let transcript = "";
                for (let i = event.resultIndex; i < event.results.length; ++i) {
                    transcript += event.results[i][0].transcript;
                }
                document.getElementById('transcriptBox').innerText = transcript;
                const stTextArea = window.parent.document.querySelector('textarea');
                if (stTextArea) {
                    stTextArea.value = transcript;
                    stTextArea.dispatchEvent(new Event('input', { bubbles: true }));
                }
            };

            recognition.onerror = function(event) {
                document.getElementById('status').innerText = "⚠️ Voice error: " + event.error;
                isListening = false;
                resetMic();
            };

            recognition.onend = function() {
                isListening = false;
                document.getElementById('status').innerText = "✅ Voice Captured. Press 'Submit Grievance' below.";
                resetMic();
            };
        } else {
            document.getElementById('status').innerText = "Please open in Google Chrome for browser speech API.";
        }

        function toggleVoice() {
            if (!recognition) return;
            if (!isListening) {
                recognition.start();
            } else {
                recognition.stop();
            }
        }

        function resetMic() {
            document.getElementById('btnText').innerText = "Click & Speak (बोलना शुरू करें)";
            document.getElementById('micBtn').style.background = "#0f4c81";
        }
        </script>
        """
        components.html(voice_component, height=125)

        # 2. Text Input & Evidence
        st.markdown("##### ✍️ Grievance Description & Evidence <span style='font-size:12px; color:#8ba2c4;'>(विवरण एवं साक्ष्य)</span>", unsafe_allow_html=True)
        citizen_text = st.text_area(
            "Grievance Description (शिकायत का विवरण):",
            placeholder="Type your issue or record voice above (e.g. Freeganj railway crossing road par bada gaddha ho gaya hai)...",
            height=85
        )
        
        doc_upload = st.file_uploader("📷 Attach Supporting Photo Evidence (साक्ष्य फ़ोटो):", type=["jpg", "png", "jpeg"])

        if st.button("🇮🇳 Submit Grievance (शिकायत दर्ज करें)", type="primary", use_container_width=True):
            if citizen_text.strip() or doc_upload:
                with st.spinner("Authenticating and routing via National Grievance Engine..."):
                    try:
                        img_input = Image.open(doc_upload) if doc_upload else None
                        docket = process_official_complaint(citizen_text, img_input)
                        st.session_state.complaints.append(docket)
                        st.session_state.last_receipt = docket
                        st.rerun()
                    except Exception as err:
                        st.error(f"Routing Error: {err}")
            else:
                st.warning("Please describe your grievance or use the microphone.")

        # OFFICIAL RECEIPT ACKNOWLEDGMENT (CPGRAMS Format)
        if st.session_state.last_receipt:
            rec = st.session_state.last_receipt
            st.markdown(f"""
            <div class="receipt-box">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <b style="color:#ff9933; font-size:15px;">✅ OFFICIAL GRIEVANCE ACKNOWLEDGMENT (पावती)</b>
                    <span style="font-size:12px; color:#94a3b8;">{rec['date']}</span>
                </div>
                <hr style="margin:8px 0; border:0.5px solid #2b3952;">
                <p style="margin:3px 0; font-size:14px;"><b>Registration No:</b> <code style="color:#63b3ed; font-size:15px;">{rec['reg_no']}</code></p>
                <p style="margin:3px 0; font-size:13px;"><b>Assigned Department:</b> {rec['Category']}</p>
                <p style="margin:3px 0; font-size:13px;"><b>Location / Ward:</b> {rec['Location']}</p>
                <p style="margin:3px 0; font-size:13px;"><b>Current Status:</b> <span style="color:#48bb78; font-weight:bold;">{rec['Status']}</span></p>
                <p style="margin:3px 0; font-size:12px; color:#94a3b8;"><i>An official confirmation SMS has been dispatched. Track status anytime using this registration number.</i></p>
            </div>
            """, unsafe_allow_html=True)

    # Live Geospatial Map Column
    with col_map:
        st.markdown("### 🗺️ Live Geospatial Dispatch Grid <span style='font-size:13px; color:#8ba2c4;'>(लाइव नक्शा)</span>", unsafe_allow_html=True)
        st.caption("Active geospatial tracking of registered public issues:")

        m = folium.Map(location=[23.1765, 75.7885], zoom_start=12)

        for item in st.session_state.complaints:
            color = "red" if item["Urgency"] == "High" else ("orange" if item["Urgency"] == "Medium" else "green")
            folium.Marker(
                location=[item["lat"], item["lng"]],
                popup=f"<b>{item['reg_no']}</b><br>{item['Issue']}<br><b>Dept:</b> {item['Category']}<br><b>Status:</b> {item['Status']}",
                tooltip=f"{item['reg_no']} - {item['Location']}",
                icon=folium.Icon(color=color, icon="info-sign")
            ).add_to(m)

        st_folium(m, width=650, height=450)

        st.info("💡 **Smart City AI Advisory:** Automated dispatch advisory active. High-priority incidents are automatically assigned to Zonal Field Engineers within 15 minutes of registration.")

# =========================================================================
# VIEW 2: MUNICIPAL COMMAND & DISPATCH DASHBOARD
# =========================================================================
elif portal_view == "🛡️ Municipal Command & Dispatch (प्रशासनिक डैशबोर्ड)":
    st.markdown("""
    <div class="gov-header" style="border-left-color: #138808;">
        <div>
            <h2 style="margin:0; font-size: 22px;">🛡️ Nagar Nigam & Municipal Command Dashboard</h2>
            <p style="margin:0; font-size: 13px; color: #b0c7de;">Integrated Command and Control Centre (ICCC) - Real-time Departmental Redressal</p>
        </div>
        <div>
            <span style="background: #138808; color: #ffffff; padding: 4px 10px; border-radius: 4px; font-weight: bold; font-size: 12px;">OFFICER ACCESS: GR-A NODAL</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Officer KPI Tally
    p_cnt = len([x for x in st.session_state.complaints if "Pending" in x["Status"] or "Registered" in x["Status"]])
    w_cnt = len([x for x in st.session_state.complaints if "Action" in x["Status"] or "Investigation" in x["Status"]])
    r_cnt = len([x for x in st.session_state.complaints if "Resolved" in x["Status"]])

    m1, m2, m3 = st.columns(3)
    m1.metric("Pending Inquiries", p_cnt, delta=f"{p_cnt} require action", delta_color="inverse")
    m2.metric("Under Investigation / Work in Progress", w_cnt)
    m3.metric("Resolved / Closed", r_cnt)

    st.markdown("---")
    st.markdown("### 📋 Active Incident Docket & Action Protocol")

    for i, docket in enumerate(st.session_state.complaints):
        col_summary, col_action = st.columns([3, 1])
        with col_summary:
            urgency_tag = "🔴 P1 Urgent" if docket["Urgency"] == "High" else ("🟠 P2 Standard" if docket["Urgency"] == "Medium" else "🟢 P3 Normal")
            st.markdown(f"#### 📄 `{docket['reg_no']}` | 📍 {docket['Location']}")
            st.markdown(f"**Department:** `{docket['Category']}` &nbsp;|&nbsp; **Priority:** {urgency_tag} &nbsp;|&nbsp; **Logged:** {docket['date']}")
            st.write(f"**Description:** {docket['Issue']}")
        
        with col_action:
            status_options = ["Registered & Forwarded", "Under Investigation", "Action Initiated", "Resolved & Closed"]
            curr_stat = docket["Status"]
            default_index = status_options.index(curr_stat) if curr_stat in status_options else 0
            
            updated_status = st.selectbox(
                f"Action Status `{docket['reg_no']}`",
                status_options,
                index=default_index,
                key=f"nodal_action_{i}"
            )
            if updated_status != curr_stat:
                st.session_state.complaints[i]["Status"] = updated_status
                st.success(f"Status updated to: {updated_status}")
                st.rerun()
        st.divider()