import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Data from the JSON
file_distribution = [
    {"category": "Application Code", "count": 3, "description": "Core Flask backend, Streamlit frontend, DB init"},
    {"category": "Sample Data", "count": 15, "description": "Enterprise logs from 6 utility systems"},
    {"category": "Configuration", "count": 4, "description": "Docker, requirements, environment"},
    {"category": "Scripts", "count": 3, "description": "Deployment and testing automation"},
    {"category": "Documentation", "count": 2, "description": "README and project overview"}
]

# Convert to DataFrame
df = pd.DataFrame(file_distribution)

# Abbreviate category names to fit 15 character limit
df['short_category'] = [
    'App Code',
    'Sample Data', 
    'Config',
    'Scripts',
    'Docs'
]

# Create pie chart
fig = go.Figure(data=[go.Pie(
    labels=df['short_category'],
    values=df['count'],
    hovertemplate='<b>%{label}</b><br>Files: %{value}<br>%{percent}<extra></extra>',
    textinfo='label+value',
    textposition='inside'
)])

# Update layout following strict instructions
fig.update_layout(
    title='SCE Log Analysis System Files',
    uniformtext_minsize=14, 
    uniformtext_mode='hide',
    legend=dict(
        orientation='h', 
        yanchor='bottom', 
        y=1.05, 
        xanchor='center', 
        x=0.5
    )
)

# Save the chart
fig.write_image('sce_system_overview.png')