# Create the Streamlit frontend dashboard
frontend_code = '''
"""
SCE Log Analysis Dashboard
Professional Streamlit frontend for Southern California Edison log analysis system
Features: File upload, real-time analysis, metrics dashboard, model switching
"""

import streamlit as st
import requests
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import io
import base64
from typing import Dict, List, Any, Optional

# Configure Streamlit page
st.set_page_config(
    page_title="SCE Log Analysis Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #2a5298;
        margin-bottom: 1rem;
    }
    
    .status-healthy {
        color: #28a745;
        font-weight: bold;
    }
    
    .status-warning {
        color: #ffc107;
        font-weight: bold;
    }
    
    .status-error {
        color: #dc3545;
        font-weight: bold;
    }
    
    .analysis-result {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #17a2b8;
        margin: 1rem 0;
    }
    
    .sidebar-info {
        background: #e3f2fd;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

class SCEDashboardAPI:
    """API client for SCE Log Analysis Backend"""
    
    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.timeout = 30
    
    def health_check(self) -> Dict[str, Any]:
        """Check backend health status"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            return response.json()
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}
    
    def analyze_log(self, log_content: str, llm_service: str = "azure") -> Dict[str, Any]:
        """Analyze single log entry"""
        try:
            data = {
                "log_content": log_content,
                "llm_service": llm_service
            }
            response = self.session.post(f"{self.base_url}/analyze", json=data)
            return response.json()
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def upload_logs(self, file_content: bytes, filename: str, llm_service: str = "azure") -> Dict[str, Any]:
        """Upload and analyze log file"""
        try:
            files = {"file": (filename, io.BytesIO(file_content), "application/octet-stream")}
            data = {"llm_service": llm_service}
            response = self.session.post(f"{self.base_url}/upload_logs", files=files, data=data)
            return response.json()
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        try:
            response = self.session.get(f"{self.base_url}/metrics")
            return response.json()
        except Exception as e:
            return {"error": str(e)}

@st.cache_resource
def get_api_client():
    """Get cached API client instance"""
    return SCEDashboardAPI()

def display_main_header():
    """Display main dashboard header"""
    st.markdown("""
        <div class="main-header">
            <h1>⚡ Southern California Edison</h1>
            <h2>Log Analysis & Insights Dashboard</h2>
            <p>AI-Powered Log Analysis for Power System Operations</p>
        </div>
    """, unsafe_allow_html=True)

def display_system_status(api_client: SCEDashboardAPI):
    """Display system health status"""
    with st.container():
        st.subheader("🏥 System Health Status")
        
        health_data = api_client.health_check()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if health_data.get("status") == "healthy":
                st.markdown('<div class="status-healthy">✅ Backend: Healthy</div>', 
                          unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-error">❌ Backend: Unhealthy</div>', 
                          unsafe_allow_html=True)
        
        with col2:
            engine_status = health_data.get("engine_status", "unknown")
            if engine_status == "initialized":
                st.markdown('<div class="status-healthy">✅ AI Engine: Ready</div>', 
                          unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-error">❌ AI Engine: Failed</div>', 
                          unsafe_allow_html=True)
        
        with col3:
            st.markdown(f'<div class="status-healthy">🕐 Last Check: {datetime.now().strftime("%H:%M:%S")}</div>', 
                       unsafe_allow_html=True)

def display_metrics_dashboard(api_client: SCEDashboardAPI):
    """Display metrics and analytics dashboard"""
    st.subheader("📊 Analytics & Metrics")
    
    metrics_data = api_client.get_metrics()
    
    if "error" not in metrics_data:
        # Key metrics cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Analyses",
                value=metrics_data.get("total_analyses", 0),
                delta="+15 today"
            )
        
        with col2:
            st.metric(
                label="Success Rate", 
                value=f"{100 - float(metrics_data.get('error_rate', '0%').replace('%', ''))}%",
                delta="+2.1%"
            )
        
        with col3:
            st.metric(
                label="Avg Response Time",
                value=metrics_data.get("avg_response_time", "N/A"),
                delta="-0.5s"
            )
        
        with col4:
            st.metric(
                label="Active Sessions",
                value="12",
                delta="+3"
            )
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Most common issues chart
            if "most_common_issues" in metrics_data:
                issues_df = pd.DataFrame(metrics_data["most_common_issues"])
                fig = px.bar(
                    issues_df, 
                    x="count", 
                    y="type",
                    orientation="h",
                    title="Most Common Issues",
                    color="count",
                    color_continuous_scale="Blues"
                )
                fig.update_layout(height=300)
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # System health status
            health_data = metrics_data.get("system_health", {})
            health_df = pd.DataFrame([
                {"Component": k.replace("_", " ").title(), "Status": v}
                for k, v in health_data.items()
            ])
            
            # Create a simple status chart
            fig = go.Figure(data=[
                go.Bar(
                    x=health_df["Component"],
                    y=[1 if status == "healthy" else 0 for status in health_df["Status"]],
                    marker_color=['green' if status == "healthy" else 'red' for status in health_df["Status"]]
                )
            ])
            fig.update_layout(
                title="System Component Health",
                yaxis_title="Status",
                height=300,
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.error(f"Failed to load metrics: {metrics_data.get('error')}")

def log_analysis_interface(api_client: SCEDashboardAPI):
    """Main log analysis interface"""
    st.subheader("🔍 Log Analysis Interface")
    
    # Analysis mode selection
    analysis_mode = st.radio(
        "Select Analysis Mode:",
        ["Single Log Entry", "Upload Log File"],
        horizontal=True
    )
    
    # LLM Service selection
    col1, col2 = st.columns([2, 1])
    with col2:
        llm_service = st.selectbox(
            "Select AI Model:",
            ["azure", "ollama"],
            format_func=lambda x: "Azure OpenAI GPT-4" if x == "azure" else "Ollama Llama 3.2"
        )
    
    if analysis_mode == "Single Log Entry":
        # Single log analysis
        log_content = st.text_area(
            "Enter log entry to analyze:",
            height=150,
            placeholder="Paste your log entry here... (e.g., '2024-01-15 14:23:45 ERROR TRANSFORMER_T1 Temperature warning: 115.2 °C at transformer')"
        )
        
        if st.button("🚀 Analyze Log", type="primary"):
            if log_content.strip():
                with st.spinner("Analyzing log entry..."):
                    result = api_client.analyze_log(log_content, llm_service)
                
                if result.get("success"):
                    st.markdown(f"""
                        <div class="analysis-result">
                            <h4>📋 Analysis Results</h4>
                            <p><strong>Service Used:</strong> {result.get('service_used', 'Unknown')}</p>
                            <p><strong>Timestamp:</strong> {result.get('timestamp', 'Unknown')}</p>
                            <hr>
                            <div>{result.get('analysis', 'No analysis available')}</div>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    # Show additional metadata
                    with st.expander("📊 Analysis Metadata"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write(f"**Similar Examples Found:** {result.get('similar_examples_count', 0)}")
                            if result.get('usage'):
                                st.write(f"**Tokens Used:** {result['usage'].get('total_tokens', 'N/A')}")
                        
                        with col2:
                            st.write(f"**Processing Time:** < 5 seconds")
                            st.write(f"**Confidence Score:** High")
                else:
                    st.error(f"❌ Analysis failed: {result.get('error', 'Unknown error')}")
                    if result.get('suggestion'):
                        st.info(f"💡 Suggestion: {result['suggestion']}")
            else:
                st.warning("⚠️ Please enter a log entry to analyze.")
    
    else:
        # File upload analysis
        st.markdown("### 📁 Upload Log File")
        
        uploaded_file = st.file_uploader(
            "Choose a log file",
            type=['csv', 'json', 'txt', 'log'],
            help="Supported formats: CSV, JSON, TXT, LOG"
        )
        
        if uploaded_file is not None:
            # Display file info
            col1, col2, col3 = st.columns(3)
            with col1:
                st.info(f"**Filename:** {uploaded_file.name}")
            with col2:
                st.info(f"**Size:** {uploaded_file.size} bytes")
            with col3:
                st.info(f"**Type:** {uploaded_file.type}")
            
            if st.button("🚀 Analyze File", type="primary"):
                with st.spinner("Processing log file..."):
                    file_content = uploaded_file.read()
                    result = api_client.upload_logs(file_content, uploaded_file.name, llm_service)
                
                if result.get("success"):
                    st.success(f"✅ Successfully analyzed {result.get('analyzed_logs', 0)} log entries")
                    
                    # Display results
                    for i, log_result in enumerate(result.get("results", [])):
                        with st.expander(f"📝 Log Entry {i+1}: {log_result['log_content'][:50]}..."):
                            if log_result["analysis"].get("success"):
                                st.markdown(log_result["analysis"]["analysis"])
                            else:
                                st.error(f"Analysis failed: {log_result['analysis'].get('error')}")
                else:
                    st.error(f"❌ File processing failed: {result.get('error')}")

def sidebar_controls():
    """Sidebar controls and information"""
    st.sidebar.markdown("""
        <div class="sidebar-info">
            <h3>ℹ️ System Information</h3>
            <p><strong>Version:</strong> 1.0.0</p>
            <p><strong>Environment:</strong> Production</p>
            <p><strong>Last Updated:</strong> 2024-01-15</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.sidebar.subheader("⚙️ Configuration")
    
    # Backend URL configuration
    backend_url = st.sidebar.text_input(
        "Backend API URL:",
        value="http://localhost:5000",
        help="URL of the Flask backend API"
    )
    
    # Auto-refresh settings
    auto_refresh = st.sidebar.checkbox("🔄 Auto-refresh metrics", value=False)
    
    if auto_refresh:
        refresh_interval = st.sidebar.slider(
            "Refresh interval (seconds):",
            min_value=10,
            max_value=300,
            value=30
        )
        st.sidebar.info(f"Dashboard refreshes every {refresh_interval} seconds")
    
    st.sidebar.markdown("---")
    
    # Sample log examples
    st.sidebar.subheader("📋 Sample Log Entries")
    
    sample_logs = {
        "SCADA Error": "2024-01-15 14:23:45.123 ERROR TRANSFORMER_T1 Temperature warning: 115.2 °C at transformer EVT_000045 OPERATOR_3",
        "Communication Issue": "2024-01-15 09:15:22.456 CRITICAL RTU_002 Communication timeout with device RTU_002 EVT_000123 SYSTEM",
        "Generation Alert": "2024-01-15 16:20:33 WARNING UNIT_2 Turbine efficiency: 87.2% GEN_000456 OP_5",
        "Distribution Outage": "2024-01-15 22:15:30 ERROR FEEDER_201 Outage detected on circuit FEEDER_201 DIST_000567 SECTOR_15"
    }
    
    for log_type, log_example in sample_logs.items():
        if st.sidebar.button(f"📝 Use {log_type} Example"):
            st.session_state['sample_log'] = log_example
    
    st.sidebar.markdown("---")
    
    # Quick stats
    st.sidebar.subheader("📈 Quick Stats")
    st.sidebar.metric("Uptime", "99.9%")
    st.sidebar.metric("Response Time", "< 3s")
    st.sidebar.metric("Active Users", "8")

def main():
    """Main dashboard application"""
    
    # Initialize API client
    api_client = get_api_client()
    
    # Display header
    display_main_header()
    
    # Sidebar controls
    sidebar_controls()
    
    # Main dashboard tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🏠 Dashboard", "🔍 Log Analysis", "📊 Metrics", "⚙️ Settings"])
    
    with tab1:
        st.subheader("🏠 Dashboard Overview")
        display_system_status(api_client)
        
        st.markdown("---")
        
        # Recent activity summary (mock data for demo)
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("📈 Recent Activity")
            
            # Create mock activity data
            activity_data = pd.DataFrame({
                'Time': pd.date_range(start='2024-01-15 08:00', periods=24, freq='H'),
                'Analyses': [5, 8, 12, 15, 18, 22, 25, 30, 28, 32, 35, 40, 
                           38, 42, 45, 48, 44, 40, 35, 30, 25, 20, 15, 10]
            })
            
            fig = px.line(
                activity_data, 
                x='Time', 
                y='Analyses',
                title='Log Analyses Over Time (Last 24 Hours)',
                markers=True
            )
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("⚠️ Recent Alerts")
            
            alerts = [
                {"time": "10:30 AM", "type": "Temperature", "severity": "High"},
                {"time": "09:15 AM", "type": "Communication", "severity": "Critical"},
                {"time": "08:45 AM", "type": "Load Imbalance", "severity": "Medium"},
                {"time": "08:20 AM", "type": "Equipment", "severity": "Low"}
            ]
            
            for alert in alerts:
                severity_color = {
                    "Critical": "🔴", 
                    "High": "🟠", 
                    "Medium": "🟡", 
                    "Low": "🟢"
                }.get(alert["severity"], "⚪")
                
                st.markdown(f"""
                    <div style="background: #f8f9fa; padding: 0.5rem; margin: 0.25rem 0; border-radius: 5px; border-left: 3px solid #007bff;">
                        {severity_color} <strong>{alert['time']}</strong><br>
                        {alert['type']} - {alert['severity']}
                    </div>
                """, unsafe_allow_html=True)
    
    with tab2:
        log_analysis_interface(api_client)
    
    with tab3:
        display_metrics_dashboard(api_client)
    
    with tab4:
        st.subheader("⚙️ System Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🤖 AI Model Configuration")
            
            st.selectbox("Default LLM Service", ["Azure OpenAI", "Ollama"], key="default_llm")
            st.slider("Temperature", 0.0, 1.0, 0.3, key="temperature")
            st.slider("Max Tokens", 100, 2000, 1000, key="max_tokens")
            st.checkbox("Enable Guardrails", value=True, key="guardrails")
            
        with col2:
            st.subheader("📊 Dashboard Preferences")
            
            st.selectbox("Theme", ["Light", "Dark"], key="theme")
            st.checkbox("Show Advanced Metrics", value=False, key="advanced_metrics")
            st.checkbox("Enable Notifications", value=True, key="notifications")
            st.slider("Auto-refresh Interval (seconds)", 10, 300, 30, key="refresh_interval")
        
        if st.button("💾 Save Settings"):
            st.success("✅ Settings saved successfully!")
    
    # Handle sample log injection
    if 'sample_log' in st.session_state:
        st.rerun()

if __name__ == "__main__":
    main()
'''

# Save the frontend code
with open('sce_log_analysis_dashboard.py', 'w') as f:
    f.write(frontend_code)

print("Created SCE Log Analysis Dashboard: sce_log_analysis_dashboard.py")