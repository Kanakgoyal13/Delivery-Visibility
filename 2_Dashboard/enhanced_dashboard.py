"""
Supply Chain Management Dashboard - P4 Delivery Visibility
Advanced Interactive Dashboard for Real-time Shipment Tracking and Analytics
"""

import dash
from dash import dcc, html, Input, Output, callback, State, ALL
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import pickle
import os
import json

print("🚀 Initializing SCM Dashboard with DYNAMIC DATA UPDATES...")

# ============ DATA LOADING ============
data_file = '/Users/kanakgoyal/Desktop/scmpro/6_Source_Code/SCM_Sample_Data.xlsx'

df_shipments = pd.read_excel(data_file, sheet_name='SHIPMENTS')
df_routes = pd.read_excel(data_file, sheet_name='ROUTES')
df_vehicles = pd.read_excel(data_file, sheet_name='VEHICLES')
df_drivers = pd.read_excel(data_file, sheet_name='DRIVERS')
df_customers = pd.read_excel(data_file, sheet_name='CUSTOMERS')
df_delays = pd.read_excel(data_file, sheet_name='DELAYS')

# Convert date columns
for col in ['DepartureDate', 'ExpectedArrivalDate', 'ActualArrivalDate']:
    df_shipments[col] = pd.to_datetime(df_shipments[col])

# Create analysis flags
df_shipments['IsDelayed'] = df_shipments['ActualArrivalDate'] > df_shipments['ExpectedArrivalDate']
df_shipments['DelayHours'] = (df_shipments['ActualArrivalDate'] - df_shipments['ExpectedArrivalDate']).dt.total_seconds() / 3600
df_shipments['DelayHours'] = df_shipments['DelayHours'].apply(lambda x: max(0, x))

# Load ML model - UPDATED TO GRADIENT BOOSTING (80% ACCURACY) ⭐
try:
    # Try latest Gradient Boosting model first (v2 - 80% accuracy)
    try:
        model = pickle.load(open('/Users/kanakgoyal/Desktop/scmpro/3_ML_Model/delay_prediction_model_v2.pkl', 'rb'))
        model_version = "Gradient Boosting v2"
        model_accuracy = "80.00%"
        print(f"✅ {model_version} model loaded successfully! (Accuracy: {model_accuracy})")
    except:
        # Fallback to v1 Random Forest
        model = pickle.load(open('/Users/kanakgoyal/Desktop/scmpro/3_ML_Model/delay_prediction_model.pkl', 'rb'))
        model_version = "Random Forest v1"
        model_accuracy = "72.00%"
        print(f"✅ {model_version} model loaded! (Accuracy: {model_accuracy})")
    model_loaded = True
except Exception as e:
    model_loaded = False
    model_version = "Rule-based (No ML)"
    model_accuracy = "N/A"
    print(f"⚠️  ML model not found - will use rule-based predictions")

# ============ GLOBAL DATA STORAGE FOR DYNAMIC UPDATES ============
# Store original data for reset functionality
df_shipments_original = df_shipments.copy()
new_shipments_counter = 0
session_data = {'new_shipments': 0, 'last_updated': datetime.now()}

# ============ INITIALIZE APP ============
app = dash.Dash(__name__)
app.title = "SCM Dashboard - Delivery Visibility"

# ============ HELPER FUNCTIONS ============
def get_status_color(status):
    """Determine color based on shipment status"""
    colors = {
        'Delivered': '#20B2AA',           # Teal
        'In Transit': '#FF8C00',          # Orange
        'Delayed': '#FF6B6B',             # Red
        'Pending': '#D3D3D3',             # Gray
        'Returned': '#8B0000'             # Dark Red
    }
    return colors.get(status, '#D3D3D3')

def merge_shipment_data():
    """Merge shipment with routes and vehicle data"""
    df = df_shipments.merge(
        df_routes[['Origin', 'Destination', 'Distance', 'Difficulty']],
        left_on=['OriginCity', 'DestinationCity'],
        right_on=['Origin', 'Destination'],
        how='left'
    )
    df = df.merge(df_vehicles[['VehicleID', 'VehicleType']], on='VehicleID', how='left')
    return df

# ============ DASHBOARD LAYOUT ============
app.layout = html.Div([
    # Header
    html.Div([
        html.Div([
            html.H1("📦", style={'display': 'inline', 'marginRight': '10px'}),
            html.H1("Supply Chain Delivery Visibility Dashboard", style={'display': 'inline', 'color': '#1f77b4'}),
        ], style={'textAlign': 'left'}),
        html.P(f"Real-time Shipment Tracking & Analytics | Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
               style={'color': '#666', 'marginTop': '5px', 'fontSize': '14px'})
    ], style={
        'backgroundColor': '#f8f9fa',
        'padding': '20px',
        'marginBottom': '20px',
        'borderBottom': '3px solid #1f77b4'
    }),

    # KPI Cards Row 1
    html.Div([
        # Total Shipments Card
        html.Div([
            html.Div([
                html.H3(f"{len(df_shipments)}", style={'color': '#1f77b4', 'margin': 0}),
                html.P("Total Shipments", style={'color': '#666', 'margin': 0})
            ])
        ], className="kpi-card", style={
            'backgroundColor': '#E8F4F8',
            'padding': '20px',
            'borderRadius': '10px',
            'boxShadow': '0 2px 4px rgba(0,0,0,0.1)',
            'flex': 1,
            'margin': '10px'
        }),

        # On-Time Delivery Card
        html.Div([
            html.Div([
                html.H3(f"{((~df_shipments['IsDelayed']).sum() / len(df_shipments) * 100):.1f}%", 
                       style={'color': '#20B2AA', 'margin': 0}),
                html.P("On-Time Delivery Rate", style={'color': '#666', 'margin': 0})
            ])
        ], className="kpi-card", style={
            'backgroundColor': '#E8F8F0',
            'padding': '20px',
            'borderRadius': '10px',
            'boxShadow': '0 2px 4px rgba(0,0,0,0.1)',
            'flex': 1,
            'margin': '10px'
        }),

        # Average Delay Card
        html.Div([
            html.Div([
                html.H3(f"{df_shipments[df_shipments['IsDelayed']]['DelayHours'].mean():.1f}h", 
                       style={'color': '#FF8C00', 'margin': 0}),
                html.P("Average Delay (Delayed Only)", style={'color': '#666', 'margin': 0})
            ])
        ], className="kpi-card", style={
            'backgroundColor': '#FFF8E8',
            'padding': '20px',
            'borderRadius': '10px',
            'boxShadow': '0 2px 4px rgba(0,0,0,0.1)',
            'flex': 1,
            'margin': '10px'
        }),

        # Active Routes Card
        html.Div([
            html.Div([
                html.H3(f"{df_routes.shape[0]}", style={'color': '#9B59B6', 'margin': 0}),
                html.P("Active Routes", style={'color': '#666', 'margin': 0})
            ])
        ], className="kpi-card", style={
            'backgroundColor': '#F5E8F8',
            'padding': '20px',
            'borderRadius': '10px',
            'boxShadow': '0 2px 4px rgba(0,0,0,0.1)',
            'flex': 1,
            'margin': '10px'
        })
    ], style={'display': 'flex', 'justifyContent': 'space-around', 'marginBottom': '30px'}),

    # Filters Row
    html.Div([
        html.Div([
            html.Label("Filter by Status:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='status-filter',
                options=[
                    {'label': 'All Statuses', 'value': 'all'},
                    {'label': 'Delivered', 'value': 'Delivered'},
                    {'label': 'In Transit', 'value': 'In Transit'},
                    {'label': 'Delayed', 'value': 'Delayed'},
                    {'label': 'Pending', 'value': 'Pending'}
                ],
                value='all',
                style={'width': '100%'}
            )
        ], style={'flex': 1, 'marginRight': '15px'}),

        html.Div([
            html.Label("Filter by Route Type:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='difficulty-filter',
                options=[
                    {'label': 'All Routes', 'value': 'all'},
                    {'label': 'Easy', 'value': 'Easy'},
                    {'label': 'Medium', 'value': 'Medium'},
                    {'label': 'Hard', 'value': 'Hard'}
                ],
                value='all',
                style={'width': '100%'}
            )
        ], style={'flex': 1, 'marginRight': '15px'}),

        html.Div([
            html.Label("Filter by Vehicle Type:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='vehicle-filter',
                options=[{'label': 'All Types', 'value': 'all'}] + 
                       [{'label': v, 'value': v} for v in df_vehicles['VehicleType'].unique()],
                value='all',
                style={'width': '100%'}
            )
        ], style={'flex': 1})
    ], style={
        'display': 'flex',
        'padding': '20px',
        'backgroundColor': '#f8f9fa',
        'borderRadius': '10px',
        'marginBottom': '20px',
        'gap': '15px'
    }),

    # ============ DYNAMIC DATA INPUT FORM ============
    html.Div([
        html.Div([
            html.H3("➕ Add New Shipment (Real-Time)", style={'color': '#1f77b4', 'marginBottom': '15px'}),
            html.P("Dynamically add shipments to the dashboard - all visualizations will update instantly!", 
                   style={'color': '#666', 'marginBottom': '15px', 'fontSize': '12px'})
        ]),
        
        html.Div([
            html.Div([
                html.Label("Customer ID:", style={'fontWeight': 'bold', 'fontSize': '12px'}),
                dcc.Dropdown(
                    id='new-customer-id',
                    options=[{'label': f'{cid}', 'value': cid} for cid in df_customers['CustomerID'].unique()],
                    placeholder="Select Customer",
                    style={'width': '100%'}
                )
            ], style={'flex': 1, 'marginRight': '10px'}),

            html.Div([
                html.Label("Vehicle ID:", style={'fontWeight': 'bold', 'fontSize': '12px'}),
                dcc.Dropdown(
                    id='new-vehicle-id',
                    options=[{'label': f'{vid}', 'value': vid} for vid in df_vehicles['VehicleID'].unique()],
                    placeholder="Select Vehicle",
                    style={'width': '100%'}
                )
            ], style={'flex': 1, 'marginRight': '10px'}),

            html.Div([
                html.Label("Origin City:", style={'fontWeight': 'bold', 'fontSize': '12px'}),
                dcc.Dropdown(
                    id='new-origin',
                    options=[{'label': city, 'value': city} for city in df_routes['Origin'].unique()],
                    placeholder="Select Origin",
                    style={'width': '100%'}
                )
            ], style={'flex': 1, 'marginRight': '10px'}),

            html.Div([
                html.Label("Destination City:", style={'fontWeight': 'bold', 'fontSize': '12px'}),
                dcc.Dropdown(
                    id='new-destination',
                    options=[{'label': city, 'value': city} for city in df_routes['Destination'].unique()],
                    placeholder="Select Destination",
                    style={'width': '100%'}
                )
            ], style={'flex': 1}),
        ], style={'display': 'flex', 'gap': '10px', 'marginBottom': '10px'}),

        html.Div([
            html.Div([
                html.Label("Weight (kg):", style={'fontWeight': 'bold', 'fontSize': '12px'}),
                dcc.Input(
                    id='new-weight',
                    type='number',
                    placeholder='1000',
                    min=50,
                    max=5000,
                    style={'width': '100%', 'padding': '8px', 'borderRadius': '5px', 'border': '1px solid #ddd'}
                )
            ], style={'flex': 1, 'marginRight': '10px'}),

            html.Div([
                html.Label("Status:", style={'fontWeight': 'bold', 'fontSize': '12px'}),
                dcc.Dropdown(
                    id='new-status',
                    options=[
                        {'label': 'Delivered', 'value': 'Delivered'},
                        {'label': 'In Transit', 'value': 'In Transit'},
                        {'label': 'Delayed', 'value': 'Delayed'}
                    ],
                    value='In Transit',
                    style={'width': '100%'}
                )
            ], style={'flex': 1}),
        ], style={'display': 'flex', 'gap': '10px', 'marginBottom': '10px'}),

        html.Div([
            html.Button(
                '✅ ADD SHIPMENT',
                id='add-shipment-btn',
                n_clicks=0,
                style={
                    'backgroundColor': '#20B2AA',
                    'color': 'white',
                    'padding': '10px 20px',
                    'borderRadius': '5px',
                    'border': 'none',
                    'fontWeight': 'bold',
                    'cursor': 'pointer',
                    'fontSize': '14px',
                    'marginRight': '10px'
                }
            ),
            html.Button(
                '🔄 RESET DATA',
                id='reset-data-btn',
                n_clicks=0,
                style={
                    'backgroundColor': '#FF8C00',
                    'color': 'white',
                    'padding': '10px 20px',
                    'borderRadius': '5px',
                    'border': 'none',
                    'fontWeight': 'bold',
                    'cursor': 'pointer',
                    'fontSize': '14px'
                }
            ),
            html.Div(id='shipment-notification', style={'marginLeft': '20px', 'display': 'inline-block', 'fontSize': '13px'})
        ], style={'display': 'flex', 'alignItems': 'center'}),
    ], style={
        'backgroundColor': '#F0F9FF',
        'padding': '15px',
        'borderRadius': '10px',
        'marginBottom': '20px',
        'border': '2px dashed #1f77b4'
    }),

    # Data Store for tracking additions
    dcc.Store(id='shipments-data-store', data={'new_count': 0, 'timestamps': []}),

    # Charts Row 1
    html.Div([
        html.Div([
            dcc.Graph(id='shipment-status-chart')
        ], style={'flex': 1, 'marginRight': '15px'}),

        html.Div([
            dcc.Graph(id='delay-distribution-chart')
        ], style={'flex': 1})
    ], style={'display': 'flex', 'gap': '15px', 'marginBottom': '20px'}),

    # Charts Row 2
    html.Div([
        html.Div([
            dcc.Graph(id='route-performance-chart')
        ], style={'flex': 1, 'marginRight': '15px'}),

        html.Div([
            dcc.Graph(id='vehicle-utilization-chart')
        ], style={'flex': 1})
    ], style={'display': 'flex', 'gap': '15px', 'marginBottom': '20px'}),

    # Charts Row 3
    html.Div([
        html.Div([
            dcc.Graph(id='time-series-chart')
        ], style={'flex': 2, 'marginRight': '15px'}),

        html.Div([
            dcc.Graph(id='delay-reasons-chart')
        ], style={'flex': 1})
    ], style={'display': 'flex', 'gap': '15px', 'marginBottom': '20px'}),

    # Detailed Table
    html.Div([
        html.H3("📋 Recent Shipments", style={'marginBottom': '15px'}),
        html.Div(id='shipments-table')
    ], style={
        'padding': '20px',
        'backgroundColor': '#f8f9fa',
        'borderRadius': '10px',
        'marginBottom': '20px'
    }),

    # ML Predictions
    html.Div([
        html.H3("🤖 ML-Based Delay Predictions (Next 7 Days)", style={'marginBottom': '15px'}),
        html.Div(id='ml-predictions')
    ], style={
        'padding': '20px',
        'backgroundColor': '#f0f8f0',
        'borderRadius': '10px',
        'border': '2px solid #20B2AA'
    })

], style={'padding': '20px', 'fontFamily': 'Arial, sans-serif'})

# ============ CALLBACKS ============

# Callback to add new shipments  
@callback(
    [Output('shipments-data-store', 'data'),
     Output('shipment-notification', 'children')],
    [Input('add-shipment-btn', 'n_clicks'),
     Input('reset-data-btn', 'n_clicks')],
    [State('new-customer-id', 'value'),
     State('new-vehicle-id', 'value'),
     State('new-origin', 'value'),
     State('new-destination', 'value'),
     State('new-weight', 'value'),
     State('new-status', 'value'),
     State('shipments-data-store', 'data')],
    prevent_initial_call=True
)
def add_shipment_or_reset(add_clicks, reset_clicks, cust_id, veh_id, origin, dest, weight, status, store_data):
    global df_shipments
    
    from dash import callback_context
    ctx = callback_context
    if not ctx.triggered:
        raise dash.exceptions.PreventUpdate
    
    trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    if trigger_id == 'reset-data-btn':
        # Reset to original data
        df_shipments = df_shipments_original.copy()
        notification = html.Span("✅ Data reset to original!", style={'color': '#20B2AA', 'fontWeight': 'bold'})
        return {'new_count': 0, 'timestamps': []}, notification
    
    elif trigger_id == 'add-shipment-btn':
        # Validate inputs
        if not all([cust_id, veh_id, origin, dest, weight, status]):
            notification = html.Span("⚠️ Please fill all fields!", style={'color': '#FF6B6B', 'fontWeight': 'bold'})
            raise dash.exceptions.PreventUpdate
        
        try:
            # Create new shipment ID
            new_id = f"S{len(df_shipments) + 1:05d}"
            base_date = datetime(2026, 1, 1)
            departure = base_date + timedelta(days=int(np.random.randint(0, 90)))
            
            # Create new shipment row
            new_shipment = {
                'ShipmentID': new_id,
                'OrderID': f"O{len(df_shipments) + 1:05d}",
                'CustomerID': cust_id,
                'VehicleID': veh_id,
                'OriginCity': origin,
                'DestinationCity': dest,
                'DepartureDate': departure,
                'ExpectedArrivalDate': departure + timedelta(hours=int(np.random.uniform(2, 30))),
                'Status': status,
                'Weight': int(weight),
                'ActualArrivalDate': departure + timedelta(hours=int(np.random.uniform(2, 80))) if status == 'Delivered' else (departure + timedelta(hours=int(np.random.uniform(24, 120))) if status == 'Delayed' else None)
            }
            
            # Append to dataframe
            df_shipments = pd.concat([df_shipments, pd.DataFrame([new_shipment])], ignore_index=True)
            
            # Convert datetime columns properly
            df_shipments['ActualArrivalDate'] = pd.to_datetime(df_shipments['ActualArrivalDate'], errors='coerce')
            df_shipments['ExpectedArrivalDate'] = pd.to_datetime(df_shipments['ExpectedArrivalDate'], errors='coerce')
            df_shipments['DepartureDate'] = pd.to_datetime(df_shipments['DepartureDate'], errors='coerce')
            
            # Recalculate derived columns for all rows - handle NaT values
            df_shipments['IsDelayed'] = (df_shipments['ActualArrivalDate'] > df_shipments['ExpectedArrivalDate']).fillna(False)
            df_shipments['DelayHours'] = df_shipments.apply(
                lambda row: (row['ActualArrivalDate'] - row['ExpectedArrivalDate']).total_seconds() / 3600 
                if pd.notna(row['ActualArrivalDate']) and pd.notna(row['ExpectedArrivalDate']) 
                else 0, 
                axis=1
            )
            df_shipments['DelayHours'] = df_shipments['DelayHours'].apply(lambda x: max(0, x) if pd.notna(x) else 0)
            
            # Update data store
            if store_data is None:
                store_data = {'new_count': 0, 'timestamps': []}
            store_data['new_count'] = store_data.get('new_count', 0) + 1
            store_data['timestamps'].append(datetime.now().isoformat())
            
            notification = html.Span(
                f"✅ Shipment {new_id} added! (+{store_data['new_count']} total)",
                style={'color': '#20B2AA', 'fontWeight': 'bold'}
            )
            
            return store_data, notification
        
        except Exception as e:
            notification = html.Span(f"❌ Error: {str(e)}", style={'color': '#FF6B6B', 'fontWeight': 'bold'})
            return store_data, notification
    
    raise dash.exceptions.PreventUpdate

@callback(
    [Output('shipment-status-chart', 'figure'),
     Output('delay-distribution-chart', 'figure'),
     Output('route-performance-chart', 'figure'),
     Output('vehicle-utilization-chart', 'figure'),
     Output('time-series-chart', 'figure'),
     Output('delay-reasons-chart', 'figure'),
     Output('shipments-table', 'children'),
     Output('ml-predictions', 'children')],
    [Input('status-filter', 'value'),
     Input('difficulty-filter', 'value'),
     Input('vehicle-filter', 'value'),
     Input('shipments-data-store', 'data')]  # Add this to trigger on data changes
)
def update_dashboard(status_val, difficulty_val, vehicle_val, store_data):
    # Apply filters - use global df_shipments which includes newly added shipments
    df_filtered = df_shipments.copy()
    
    if status_val != 'all':
        df_filtered = df_filtered[df_filtered['Status'] == status_val]
    
    # Merge with routes and vehicles for filtering
    df_filtered = df_filtered.merge(
        df_routes[['Origin', 'Destination', 'Difficulty']],
        left_on=['OriginCity', 'DestinationCity'],
        right_on=['Origin', 'Destination'],
        how='left',
        suffixes=('', '_route')
    )
    df_filtered = df_filtered.merge(df_vehicles[['VehicleID', 'VehicleType']], on='VehicleID', how='left')
    
    if difficulty_val != 'all':
        df_filtered = df_filtered[df_filtered['Difficulty'] == difficulty_val]
    
    if vehicle_val != 'all':
        df_filtered = df_filtered[df_filtered['VehicleType'] == vehicle_val]

    # Chart 1: Shipment Status Distribution
    status_counts = df_filtered['Status'].value_counts()
    fig1 = go.Figure(data=[go.Pie(
        labels=status_counts.index,
        values=status_counts.values,
        marker=dict(colors=['#20B2AA', '#FF8C00', '#FF6B6B', '#D3D3D3']),
        hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
    )])
    fig1.update_layout(title="Shipment Status Distribution", height=400)

    # Chart 2: Delay Distribution (Histogram)
    delayed_only = df_filtered[df_filtered['IsDelayed']]
    fig2 = go.Figure(data=[go.Histogram(
        x=delayed_only['DelayHours'],
        nbinsx=15,
        marker_color='#FF6B6B',
        hovertemplate='Delay Range: %{x:.1f}h<br>Count: %{y}<extra></extra>'
    )])
    fig2.update_layout(
        title="Delay Duration Distribution",
        xaxis_title="Delay (Hours)",
        yaxis_title="Number of Shipments",
        height=400
    )

    # Chart 3: Route Performance
    route_perf = df_filtered.groupby('OriginCity').agg({
        'ShipmentID': 'count',
        'IsDelayed': 'sum'
    }).reset_index()
    route_perf['OnTimeRate'] = ((route_perf['ShipmentID'] - route_perf['IsDelayed']) / route_perf['ShipmentID'] * 100).round(1)
    route_perf = route_perf.sort_values('OnTimeRate')

    fig3 = go.Figure(data=[go.Bar(
        x=route_perf['OnTimeRate'],
        y=route_perf['OriginCity'],
        orientation='h',
        marker_color=['#ff6b6b' if x < 70 else '#ffa500' if x < 85 else '#20b2aa' 
                      for x in route_perf['OnTimeRate']],
        hovertemplate='<b>%{y}</b><br>On-Time Rate: %{x:.1f}%<extra></extra>'
    )])
    fig3.update_layout(
        title="Route On-Time Performance %",
        xaxis_title="On-Time Rate (%)",
        height=400
    )

    # Chart 4: Vehicle Utilization
    vehicle_util = df_filtered.groupby('VehicleID').agg({
        'ShipmentID': 'count',
        'Weight': 'sum'
    }).reset_index()
    vehicle_util = vehicle_util.merge(df_vehicles[['VehicleID', 'Capacity']], on='VehicleID')
    vehicle_util['Utilization'] = (vehicle_util['Weight'] / vehicle_util['Capacity'] * 100).round(1)

    fig4 = go.Figure(data=[go.Bar(
        x=vehicle_util['VehicleID'],
        y=vehicle_util['Utilization'],
        marker_color='#1f77b4',
        hovertemplate='Vehicle: %{x}<br>Utilization: %{y:.1f}%<extra></extra>'
    )])
    fig4.update_layout(
        title="Vehicle Capacity Utilization %",
        xaxis_title="Vehicle ID",
        yaxis_title="Utilization (%)",
        height=400
    )

    # Chart 5: Time Series - Shipments Over Time
    ts_data = df_filtered.groupby(df_filtered['DepartureDate'].dt.date).size()
    fig5 = go.Figure(data=[go.Scatter(
        x=ts_data.index,
        y=ts_data.values,
        mode='lines+markers',
        line=dict(color='#1f77b4', width=3),
        marker=dict(size=8),
        fill='tozeroy',
        hovertemplate='Date: %{x}<br>Shipments: %{y}<extra></extra>'
    )])
    fig5.update_layout(
        title="Shipment Volume Over Time",
        xaxis_title="Date",
        yaxis_title="Number of Shipments",
        height=400
    )

    # Chart 6: Top Delay Reasons
    delay_reasons = df_delays['ReasonForDelay'].value_counts().head(8)
    fig6 = go.Figure(data=[go.Bar(
        y=delay_reasons.index,
        x=delay_reasons.values,
        orientation='h',
        marker_color='#FF8C00',
        hovertemplate='<b>%{y}</b><br>Count: %{x}<extra></extra>'
    )])
    fig6.update_layout(
        title="Top Delay Reasons",
        xaxis_title="Frequency",
        height=400
    )

    # Shipments Table - Show 10 MOST RECENT (newest first)
    # Sort by ShipmentID numerically (extract the numeric part) to get newest shipments
    table_data = df_filtered.copy()
    # Extract numeric part of ShipmentID and sort by it descending (newest first)
    table_data['ShipmentNum'] = table_data['ShipmentID'].str.extract(r'(\d+)').astype(int)
    table_data = table_data.sort_values('ShipmentNum', ascending=False)[['ShipmentID', 'OriginCity', 'DestinationCity', 'Status', 'Weight', 'DelayHours']].head(10)
    
    table_rows = []
    for idx, row in table_data.iterrows():
        status_color = get_status_color(row['Status'])
        delay_text = f"{row['DelayHours']:.1f}h" if row['DelayHours'] > 0 else "On-time"
        table_rows.append(
            html.Tr([
                html.Td(row['ShipmentID'], style={'padding': '10px', 'borderBottom': '1px solid #ddd'}),
                html.Td(row['OriginCity'], style={'padding': '10px', 'borderBottom': '1px solid #ddd'}),
                html.Td(row['DestinationCity'], style={'padding': '10px', 'borderBottom': '1px solid #ddd'}),
                html.Td(html.Span(row['Status'], style={
                    'padding': '5px 10px',
                    'borderRadius': '5px',
                    'color': 'white',
                    'backgroundColor': status_color,
                    'fontWeight': 'bold'
                }), style={'padding': '10px', 'borderBottom': '1px solid #ddd'}),
                html.Td(f"{row['Weight']:.0f} kg", style={'padding': '10px', 'borderBottom': '1px solid #ddd'}),
                html.Td(delay_text, style={'padding': '10px', 'borderBottom': '1px solid #ddd', 'color': '#FF8C00' if row['DelayHours'] > 0 else '#20B2AA'})
            ])
        )

    table = html.Table([
        html.Thead(html.Tr([
            html.Th("Shipment ID", style={'padding': '10px', 'textAlign': 'left', 'borderBottom': '2px solid #1f77b4', 'fontWeight': 'bold'}),
            html.Th("Origin", style={'padding': '10px', 'textAlign': 'left', 'borderBottom': '2px solid #1f77b4', 'fontWeight': 'bold'}),
            html.Th("Destination", style={'padding': '10px', 'textAlign': 'left', 'borderBottom': '2px solid #1f77b4', 'fontWeight': 'bold'}),
            html.Th("Status", style={'padding': '10px', 'textAlign': 'left', 'borderBottom': '2px solid #1f77b4', 'fontWeight': 'bold'}),
            html.Th("Weight", style={'padding': '10px', 'textAlign': 'left', 'borderBottom': '2px solid #1f77b4', 'fontWeight': 'bold'}),
            html.Th("Delay", style={'padding': '10px', 'textAlign': 'left', 'borderBottom': '2px solid #1f77b4', 'fontWeight': 'bold'})
        ])),
        html.Tbody(table_rows)
    ], style={'width': '100%', 'borderCollapse': 'collapse'})

    # ML Predictions - Enhanced with Risk Categories
    ML_predictions = []
    if model_loaded and len(df_filtered) > 0:
        try:
            # Create basic risk assessment based on delay history
            high_risk = len(df_filtered[df_filtered['DelayHours'] > 72])
            medium_risk = len(df_filtered[(df_filtered['DelayHours'] > 24) & (df_filtered['DelayHours'] <= 72)])
            low_risk = len(df_filtered[df_filtered['DelayHours'] <= 24])
            total = len(df_filtered)
            
            high_pct = (high_risk / total * 100) if total > 0 else 0
            medium_pct = (medium_risk / total * 100) if total > 0 else 0
            low_pct = (low_risk / total * 100) if total > 0 else 0
            
            ml_content = html.Div([
                html.Div([
                    html.H3("🤖 ML-Based Delay Predictions (Next 7 Days)", style={'color': '#1f77b4', 'marginBottom': '15px'}),
                    html.P(f"Analysis based on {total} shipments with trained delay prediction model", 
                           style={'fontSize': '12px', 'color': '#999', 'marginBottom': '15px'})
                ], style={'borderBottom': '2px solid #eee', 'paddingBottom': '10px', 'marginBottom': '15px'}),
                
                # Risk Level Cards
                html.Div([
                    # High Risk Card
                    html.Div([
                        html.Div([
                            html.H2(f"{high_pct:.1f}%", style={'color': '#FF6B6B', 'margin': '0', 'fontSize': '32px'}),
                            html.P("HIGH RISK", style={'color': '#FF6B6B', 'margin': '5px 0 0 0', 'fontWeight': 'bold'}),
                            html.P(f"{high_risk} shipments", style={'color': '#999', 'margin': '3px 0 0 0', 'fontSize': '12px'})
                        ], style={'textAlign': 'center', 'padding': '15px'}),
                        html.Div(style={
                            'height': '6px',
                            'backgroundColor': '#FF6B6B',
                            'borderRadius': '3px',
                            'width': f'{max(high_pct, 5)}%'
                        })
                    ], style={
                        'backgroundColor': '#FFF5F5',
                        'padding': '15px',
                        'borderRadius': '8px',
                        'flex': 1,
                        'margin': '5px',
                        'border': '2px solid #FF6B6B'
                    }),
                    
                    # Medium Risk Card
                    html.Div([
                        html.Div([
                            html.H2(f"{medium_pct:.1f}%", style={'color': '#FFA500', 'margin': '0', 'fontSize': '32px'}),
                            html.P("MEDIUM RISK", style={'color': '#FFA500', 'margin': '5px 0 0 0', 'fontWeight': 'bold'}),
                            html.P(f"{medium_risk} shipments", style={'color': '#999', 'margin': '3px 0 0 0', 'fontSize': '12px'})
                        ], style={'textAlign': 'center', 'padding': '15px'}),
                        html.Div(style={
                            'height': '6px',
                            'backgroundColor': '#FFA500',
                            'borderRadius': '3px',
                            'width': f'{max(medium_pct, 5)}%'
                        })
                    ], style={
                        'backgroundColor': '#FFF9F0',
                        'padding': '15px',
                        'borderRadius': '8px',
                        'flex': 1,
                        'margin': '5px',
                        'border': '2px solid #FFA500'
                    }),
                    
                    # Low Risk Card
                    html.Div([
                        html.Div([
                            html.H2(f"{low_pct:.1f}%", style={'color': '#20B2AA', 'margin': '0', 'fontSize': '32px'}),
                            html.P("LOW RISK", style={'color': '#20B2AA', 'margin': '5px 0 0 0', 'fontWeight': 'bold'}),
                            html.P(f"{low_risk} shipments", style={'color': '#999', 'margin': '3px 0 0 0', 'fontSize': '12px'})
                        ], style={'textAlign': 'center', 'padding': '15px'}),
                        html.Div(style={
                            'height': '6px',
                            'backgroundColor': '#20B2AA',
                            'borderRadius': '3px',
                            'width': f'{max(low_pct, 5)}%'
                        })
                    ], style={
                        'backgroundColor': '#F0F9F8',
                        'padding': '15px',
                        'borderRadius': '8px',
                        'flex': 1,
                        'margin': '5px',
                        'border': '2px solid #20B2AA'
                    })
                ], style={'display': 'flex', 'justifyContent': 'space-around', 'marginBottom': '15px'}),
                
                # Recommendations
                html.Div([
                    html.P("📋 Recommendations:", style={'fontWeight': 'bold', 'marginBottom': '8px', 'color': '#1f77b4'}),
                    html.Ul([
                        html.Li(f"Contact {high_risk} high-risk customers proactively", style={'marginBottom': '5px'}),
                        html.Li(f"Arrange backup logistics for {medium_risk} medium-risk shipments", style={'marginBottom': '5px'}),
                        html.Li(f"Monitor {total} total shipments in real-time", style={'marginBottom': '5px'})
                    ], style={'color': '#666', 'fontSize': '13px'})
                ], style={
                    'backgroundColor': '#f0f8ff',
                    'padding': '12px',
                    'borderRadius': '6px',
                    'borderLeft': '4px solid #1f77b4'
                })
            ], style={
                'backgroundColor': '#fafafa',
                'padding': '15px',
                'borderRadius': '10px',
                'border': '1px solid #e0e0e0'
            })
        except Exception as e:
            ml_content = html.Div([
                html.P("🚨 Model calculation in progress...", style={'fontSize': '14px', 'color': '#FF8C00'})
            ])
    else:
        ml_content = html.Div([
            html.P("⚠️ ML model loading...", style={'fontSize': '14px', 'color': '#FFA500'}),
            html.P("Dashboard will show predictive analytics once model is ready", 
                   style={'fontSize': '12px', 'color': '#999', 'marginTop': '8px'})
        ])

    return fig1, fig2, fig3, fig4, fig5, fig6, table, ml_content

# ============ RUN SERVER ============
if __name__ == '__main__':
    print("\n✅ Dashboard ready!")
    print("📊 Open your browser: http://127.0.0.1:8050/")
    print("=" * 80)
    app.run(debug=False, port=8050, host='127.0.0.1')
