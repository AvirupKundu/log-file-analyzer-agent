import plotly.express as px
import pandas as pd

# Sample data distribution - using exact counts from provided data
# Note: Using counts rather than percentages since the provided percentages don't match the counts
data = [
    {"system": "SCADA Logs", "count": 200},
    {"system": "Generation Logs", "count": 150},
    {"system": "Distribution Logs", "count": 180},
    {"system": "OMS Logs", "count": 100},
    {"system": "DMS Logs", "count": 120},
    {"system": "EMS Logs", "count": 90},
    {"system": "Historian Logs", "count": 150},
    {"system": "Security Logs", "count": 80}
]

df = pd.DataFrame(data)

# Use brand colors as specified in prior instructions (must follow prior instructions)
colors = ['#1FB8CD', '#DB4545', '#2E8B57', '#5D878F', '#D2BA4C', '#B4413C', '#964325', '#944454']

# Create pie chart with accurate data
fig = px.pie(df, 
             values='count', 
             names='system',
             title='SCE Log Analysis System Overview',
             color_discrete_sequence=colors)

# Update layout for professional appearance and proper legend placement
fig.update_layout(
    uniformtext_minsize=14, 
    uniformtext_mode='hide',
    font=dict(size=13),
    legend=dict(
        orientation="v",
        yanchor="middle",
        y=0.5,
        xanchor="left",
        x=1.02
    )
)

# Update traces for accurate display with proper formatting
fig.update_traces(
    textposition='inside',
    textinfo='percent',
    textfont_size=13,
    hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percent: %{percent}<br>Total: 1,070 logs<extra></extra>',
    marker=dict(line=dict(color='white', width=2))
)

# Save the chart
fig.write_image('sce_log_system_chart.png')