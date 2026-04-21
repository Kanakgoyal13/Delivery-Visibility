"""
Supply Chain Management - Sample Data Generator (Enhanced)
Generates realistic sample data for delivery tracking system
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for consistency and reproducibility
random.seed(42)
np.random.seed(42)

print("🔄 Generating SCM Sample Data...\n")

# ===================== CUSTOMERS TABLE =====================
print("📍 Creating CUSTOMERS table...")
customers = {
    'CustomerID': [f'C{i:03d}' for i in range(1, 11)],
    'CustomerName': [
        'Flipkart Mumbai', 'Amazon Delhi', 'Myntra Bengaluru', 'Snapdeal Pune',
        'Swiggy Hyderabad', 'Zomato Chennai', 'Blinkit Kolkata', 'Dunzo Ahmedabad',
        'Delhivery Jaipur', 'eKart Surat'
    ],
    'City': [
        'Mumbai', 'Delhi', 'Bengaluru', 'Pune', 'Hyderabad',
        'Chennai', 'Kolkata', 'Ahmedabad', 'Jaipur', 'Surat'
    ],
    'ContactNumber': [f'9876543{i:03d}' for i in range(1, 11)],
    'Address': [
        'Fort Street, Mumbai', 'Connaught Place, Delhi', 'MG Road, Bengaluru',
        'Aundh, Pune', 'Gachibowli, Hyderabad', 'Marina Beach, Chennai',
        'Park Street, Kolkata', 'Siddharth, Ahmedabad', 'C-Scheme, Jaipur', 'Vesu, Surat'
    ]
}
df_customers = pd.DataFrame(customers)
print(f"   ✓ Created {len(df_customers)} customers\n")

# ===================== DRIVERS TABLE =====================
print("👤 Creating DRIVERS table...")
drivers = {
    'DriverID': [f'D{i:02d}' for i in range(1, 11)],
    'DriverName': [
        'Rajesh Kumar', 'Mohan Singh', 'Priya Sharma', 'Vikram Patel',
        'Anil Gupta', 'Sunita Verma', 'Kamal Nayak', 'Ravi Shankar',
        'Neha Sharma', 'Suresh Reddy'
    ],
    'LicenseNumber': [f'DL{i:02d}AB{i:04d}' for i in range(1, 11)],
    'Experience': [5, 8, 3, 10, 6, 4, 7, 9, 5, 8],
    'PhoneNumber': [f'9876543{i:03d}' for i in range(200, 210)]
}
df_drivers = pd.DataFrame(drivers)
print(f"   ✓ Created {len(df_drivers)} drivers\n")

# ===================== VEHICLES TABLE =====================
print("🚚 Creating VEHICLES table...")
vehicle_types = ['Truck', 'Truck', 'Van', 'Bike', 'Truck', 'Van', 'Bike', 'Truck', 'Van', 'Truck']
capacities = [5000, 5000, 2000, 50, 5000, 2000, 50, 5000, 2000, 5000]

vehicles = {
    'VehicleID': [f'V{i:02d}' for i in range(1, 11)],
    'VehicleType': vehicle_types,
    'RegistrationNumber': [f'KA01AB{1234+i}' for i in range(10)],
    'Capacity': capacities,
    'DriverID': [f'D{i:02d}' for i in range(1, 11)],
    'Status': ['Active'] * 10
}
df_vehicles = pd.DataFrame(vehicles)
print(f"   ✓ Created {len(df_vehicles)} vehicles\n")

# ===================== ROUTES TABLE =====================
print("🗺️  Creating ROUTES table...")
routes = {
    'RouteID': ['R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7', 'R8', 'R9', 'R10'],
    'Origin': [
        'Mumbai', 'Delhi', 'Bengaluru', 'Mumbai', 'Delhi',
        'Pune', 'Chennai', 'Kolkata', 'Hyderabad', 'Ahmedabad'
    ],
    'Destination': [
        'Pune', 'Jaipur', 'Hyderabad', 'Bengaluru', 'Mumbai',
        'Mumbai', 'Bengaluru', 'Delhi', 'Chennai', 'Surat'
    ],
    'Distance': [150, 240, 580, 980, 1400, 100, 350, 1500, 620, 480],
    'AverageTime': [3.5, 5, 10, 18, 24, 2.5, 6, 20, 12, 8],
    'Difficulty': ['Easy', 'Medium', 'Hard', 'Hard', 'Hard', 'Easy', 'Medium', 'Hard', 'Hard', 'Medium']
}
df_routes = pd.DataFrame(routes)
print(f"   ✓ Created {len(df_routes)} routes\n")

# ===================== EXPAND TABLES FOR SCALABILITY =====================
print("📈 Scaling up data for 500+ records...\n")

# Expand CUSTOMERS (20 instead of 10)
print("📍 Expanding CUSTOMERS table...")
additional_customers = {
    'CustomerID': [f'C{i:03d}' for i in range(11, 21)],
    'CustomerName': [
        'Myntra South', 'Amazon North', 'Flipkart East', 'Snapdeal West',
        'Swiggy Metro', 'Zomato Express', 'Blinkit Plus', 'Dunzo Pro',
        'Delhivery Express', 'eKart Premium'
    ],
    'City': [
        'Visakhapatnam', 'Lucknow', 'Indore', 'Nagpur', 'Pune',
        'Coimbatore', 'Chandigarh', 'Bhopal', 'Patna', 'Vadodara'
    ],
    'ContactNumber': [f'9876543{i:03d}' for i in range(11, 21)],
    'Address': [
        'Tech Park, Visakhapatnam', 'IT Center, Lucknow', 'Business Hub, Indore',
        'Commercial Zone, Nagpur', 'Tech Hub, Pune', 'Business District, Coimbatore',
        'Industrial Area, Chandigarh', 'Tech Park, Bhopal', 'Business Center, Patna',
        'Commercial Area, Vadodara'
    ]
}
df_additional_customers = pd.DataFrame(additional_customers)
df_customers = pd.concat([df_customers, df_additional_customers], ignore_index=False)
print(f"   ✓ Expanded to {len(df_customers)} customers\n")

# Expand DRIVERS (50 instead of 10)
print("👤 Expanding DRIVERS table...")
driver_names = ['Rajesh Kumar', 'Mohan Singh', 'Priya Sharma', 'Vikram Patel', 'Anil Gupta',
                'Sunita Verma', 'Kamal Nayak', 'Ravi Shankar', 'Neha Sharma', 'Suresh Reddy',
                'Arjun Singh', 'Divya Patel', 'Harsh Kumar', 'Isha Verma', 'Jatin Sharma',
                'Kavya Nair', 'Laxman Das', 'Manya Reddy', 'Naveen Kumar', 'Opama Singh',
                'Pradeep Rao', 'Qasim Khan', 'Ravi Kumar', 'Sneha Sharma', 'Tushar Patel',
                'Uma Sharma', 'Vikash Singh', 'Wanda Roy', 'Xavier Singh', 'Yash Patel',
                'Zara Khan', 'Aditya Verma', 'Bhavna Singh', 'Chetan Kumar', 'Deepika Sharma',
                'Esha Patel', 'Farhan Khan', 'Gauri Singh', 'Harsh Reddy', 'Ishan Kumar',
                'Jen Sharma', 'Karan Singh', 'Lata Roy', 'Meera Patel', 'Nisha Kumar',
                'Omkar Singh', 'Priya Verma', 'Quincy Roy', 'Raj Patel', 'Saira Khan']

additional_drivers = {
    'DriverID': [f'D{i:02d}' for i in range(11, 51)],
    'DriverName': driver_names[10:50],
    'LicenseNumber': [f'DL{i:02d}AB{i:04d}' for i in range(11, 51)],
    'Experience': [random.randint(1, 15) for _ in range(40)],
    'PhoneNumber': [f'9876543{i:03d}' for i in range(210, 250)]
}
df_additional_drivers = pd.DataFrame(additional_drivers)
df_drivers = pd.concat([df_drivers, df_additional_drivers], ignore_index=False)
print(f"   ✓ Expanded to {len(df_drivers)} drivers\n")

# Expand VEHICLES (50 instead of 10)
print("🚚 Expanding VEHICLES table...")
vehicle_types_expanded = ['Truck', 'Van', 'Bike', 'Truck', 'Van', 'Bike', 'Truck', 'Van', 'Truck', 'Bike'] * 5
capacities_expanded = [5000, 2000, 50, 5000, 2000, 50, 5000, 2000, 5000, 50] * 5

additional_vehicles = {
    'VehicleID': [f'V{i:02d}' for i in range(11, 51)],
    'VehicleType': vehicle_types_expanded[10:50],
    'RegistrationNumber': [f'KA01AB{1234+i}' for i in range(10, 50)],
    'Capacity': capacities_expanded[10:50],
    'DriverID': [f'D{random.randint(1, 50):02d}' for _ in range(40)],
    'Status': ['Active'] * 40
}
df_additional_vehicles = pd.DataFrame(additional_vehicles)
df_vehicles = pd.concat([df_vehicles, df_additional_vehicles], ignore_index=False)
print(f"   ✓ Expanded to {len(df_vehicles)} vehicles\n")

# Expand ROUTES (30 instead of 10)
print("🗺️  Expanding ROUTES table...")
cities = ['Mumbai', 'Delhi', 'Bengaluru', 'Pune', 'Hyderabad', 'Chennai', 'Kolkata', 'Ahmedabad',
          'Jaipur', 'Surat', 'Nagpur', 'Indore', 'Lucknow', 'Chandigarh', 'Vadodara',
          'Visakhapatnam', 'Coimbatore', 'Bhopal', 'Patna', 'Pune']

additional_routes = {
    'RouteID': [f'R{i:02d}' for i in range(11, 31)],
    'Origin': random.choices(cities[:-5], k=20),
    'Destination': random.choices(cities[5:], k=20),
    'Distance': [random.randint(100, 2500) for _ in range(20)],
    'AverageTime': [random.uniform(2, 30) for _ in range(20)],
    'Difficulty': random.choices(['Easy', 'Medium', 'Hard'], k=20)
}
df_additional_routes = pd.DataFrame(additional_routes)
df_routes = pd.concat([df_routes, df_additional_routes], ignore_index=False)
print(f"   ✓ Expanded to {len(df_routes)} routes\n")

# ===================== SHIPMENTS TABLE (500+ records) =====================
print("📦 Creating SHIPMENTS table (500+ records)...")

# Base shipment data
base_date = datetime(2026, 1, 1)
total_shipments = 500

shipments = {
    'ShipmentID': [f'S{i:05d}' for i in range(1, total_shipments + 1)],
    'OrderID': [f'O{i:05d}' for i in range(1, total_shipments + 1)],
    'CustomerID': [f'C{random.randint(1, 20):03d}' for _ in range(total_shipments)],
    'VehicleID': [f'V{random.randint(1, 50):02d}' for _ in range(total_shipments)],
}

# Randomly select origins and destinations
origins = []
destinations = []
for _ in range(total_shipments):
    route = df_routes.sample(1).iloc[0]
    origins.append(route['Origin'])
    destinations.append(route['Destination'])

shipments['OriginCity'] = origins
shipments['DestinationCity'] = destinations
shipments['DepartureDate'] = [base_date + timedelta(days=random.randint(0, 90)) for _ in range(total_shipments)]

# Calculate expected arrival dates based on distance
expected_arrivals = []
departure_dates = shipments['DepartureDate']

for i, departure in enumerate(departure_dates):
    origin = shipments['OriginCity'][i]
    destination = shipments['DestinationCity'][i]
    
    # Find matching route
    route_data = df_routes[
        (df_routes['Origin'] == origin) & (df_routes['Destination'] == destination)
    ]
    
    if len(route_data) > 0:
        avg_time = route_data.iloc[0]['AverageTime']
        expected_arrival = departure + timedelta(hours=avg_time + random.uniform(-2, 2))
    else:
        expected_arrival = departure + timedelta(days=random.randint(2, 10))
    
    expected_arrivals.append(expected_arrival)

shipments['ExpectedArrivalDate'] = expected_arrivals

# Generate status with weighted distribution
statuses = random.choices(['Delivered', 'Delayed', 'In Transit'], k=total_shipments, weights=[60, 25, 15])
shipments['Status'] = statuses
shipments['Weight'] = [random.randint(50, 5000) for _ in range(total_shipments)]

# Calculate actual arrival dates based on status
actual_arrivals = []
for i, status in enumerate(statuses):
    if status == 'Delivered':
        actual = expected_arrivals[i] + timedelta(hours=random.uniform(-2, 6))
    elif status == 'Delayed':
        actual = expected_arrivals[i] + timedelta(hours=random.uniform(12, 120))
    else:  # In Transit
        actual = None
    actual_arrivals.append(actual)

shipments['ActualArrivalDate'] = actual_arrivals

df_shipments = pd.DataFrame(shipments)
print(f"   ✓ Created {len(df_shipments)} shipments\n")

# ===================== DELAYS TABLE =====================
print("⏰ Creating DELAYS table...")
reasons = ['Traffic Congestion', 'Vehicle Breakdown', 'Bad Weather', 'Customs Clearance', 
           'Mechanical Issues', 'High Volume', 'Road Accident', 'Fuel Issues']

delays_list = []
delay_counter = 1

for idx, row in df_shipments[df_shipments['Status'] == 'Delayed'].iterrows():
    delay_hours = int((row['ActualArrivalDate'] - row['ExpectedArrivalDate']).total_seconds() / 3600)
    delays_list.append({
        'DelayID': f'D{delay_counter:03d}',
        'ShipmentID': row['ShipmentID'],
        'ReasonForDelay': random.choice(reasons),
        'DelayHours': max(delay_hours, 12),  # At least 12 hours
        'Date': row['ActualArrivalDate'].date() if row['ActualArrivalDate'] else None
    })
    delay_counter += 1

df_delays = pd.DataFrame(delays_list)
print(f"   ✓ Created {len(df_delays)} delay records\n")

# ===================== SAVE TO EXCEL =====================
print("💾 Saving data to Excel (SCM_Sample_Data.xlsx)...")

try:
    with pd.ExcelWriter('SCM_Sample_Data.xlsx', engine='openpyxl') as writer:
        df_customers.to_excel(writer, sheet_name='CUSTOMERS', index=False)
        df_drivers.to_excel(writer, sheet_name='DRIVERS', index=False)
        df_vehicles.to_excel(writer, sheet_name='VEHICLES', index=False)
        df_routes.to_excel(writer, sheet_name='ROUTES', index=False)
        df_shipments.to_excel(writer, sheet_name='SHIPMENTS', index=False)
        df_delays.to_excel(writer, sheet_name='DELAYS', index=False)
    
    print("   ✓ File saved successfully!\n")
    
    # ===================== STATISTICS =====================
    print("=" * 50)
    print("📊 DATA SUMMARY")
    print("=" * 50)
    print(f"Total Customers:        {len(df_customers)}")
    print(f"Total Drivers:          {len(df_drivers)}")
    print(f"Total Vehicles:         {len(df_vehicles)}")
    print(f"Total Routes:           {len(df_routes)}")
    print(f"Total Shipments:        {len(df_shipments)}")
    print(f"Total Delays:           {len(df_delays)}")
    print()
    print("Shipment Status Distribution:")
    print(df_shipments['Status'].value_counts().to_string())
    print()
    print("On-Time Delivery Rate:  {:.1f}%".format(
        (len(df_shipments[df_shipments['Status'] == 'Delivered']) / len(df_shipments)) * 100
    ))
    print("=" * 50)
    print("\n✅ Data generation complete!")
    
except Exception as e:
    print(f"❌ Error saving file: {e}")
    raise
