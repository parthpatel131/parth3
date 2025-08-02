import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import random
import time
import json
import io
from datetime import datetime, timedelta
import math

# Page configuration
st.set_page_config(
    page_title="Battery Cell Simulation System",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
    }
    
    .cell-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 8px 20px rgba(0,0,0,0.1);
        border: 1px solid #e2e8f0;
        margin-bottom: 1rem;
        transition: transform 0.3s ease;
    }
    
    .cell-card:hover {
        transform: translateY(-5px);
    }
    
    .metric-container {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        border-left: 4px solid #3b82f6;
    }
    
    .task-card {
        background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    
    .status-running {
        background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
        color: #065f46;
        padding: 0.5rem;
        border-radius: 20px;
        text-align: center;
        font-weight: bold;
    }
    
    .status-idle {
        background: linear-gradient(135deg, #d299c2 0%, #fef9d7 100%);
        color: #374151;
        padding: 0.5rem;
        border-radius: 20px;
        text-align: center;
        font-weight: bold;
    }
    
    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1rem;
        margin: 1rem 0;
    }
    
    .stSelectbox > div > div {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    if 'cells_data' not in st.session_state:
        st.session_state.cells_data = {}
    if 'task_dict' not in st.session_state:
        st.session_state.task_dict = {}
    if 'simulation_data' not in st.session_state:
        st.session_state.simulation_data = []
    if 'is_simulation_running' not in st.session_state:
        st.session_state.is_simulation_running = False
    if 'simulation_time' not in st.session_state:
        st.session_state.simulation_time = 0
    if 'cell_counter' not in st.session_state:
        st.session_state.cell_counter = 0
    if 'task_counter' not in st.session_state:
        st.session_state.task_counter = 0

init_session_state()

# Cell configuration based on your original code
CELL_TYPES = {
    'lfp': {
        'name': 'LFP (Lithium Iron Phosphate)',
        'voltage': 3.2,
        'min_voltage': 2.8,
        'max_voltage': 3.6,
        'color': '#10b981',
        'capacity_range': (90, 100)
    },
    'li-ion': {
        'name': 'Li-ion (Lithium Ion)',
        'voltage': 3.6,
        'min_voltage': 3.2,
        'max_voltage': 4.0,
        'color': '#3b82f6',
        'capacity_range': (85, 100)
    },
    'nmc': {
        'name': 'NMC (Nickel Manganese Cobalt)',
        'voltage': 3.7,
        'min_voltage': 3.0,
        'max_voltage': 4.2,
        'color': '#8b5cf6',
        'capacity_range': (88, 100)
    },
    'lto': {
        'name': 'LTO (Lithium Titanate)',
        'voltage': 2.4,
        'min_voltage': 1.5,
        'max_voltage': 2.7,
        'color': '#f59e0b',
        'capacity_range': (85, 95)
    }
}

def create_cell(cell_type):
    """Create a new cell following your original structure"""
    st.session_state.cell_counter += 1
    cell_key = f"cell_{st.session_state.cell_counter}_{cell_type}"
    
    config = CELL_TYPES[cell_type]
    voltage = config['voltage']
    min_voltage = config['min_voltage']
    max_voltage = config['max_voltage']
    current = 0.0
    temp = round(random.uniform(25, 40), 1)
    capacity = round(voltage * current, 2) if current > 0 else round(random.uniform(*config['capacity_range']), 1)
    
    cell_data = {
        "type": cell_type,
        "voltage": voltage,
        "current": current,
        "temp": temp,
        "capacity": capacity,
        "min_voltage": min_voltage,
        "max_voltage": max_voltage,
        "status": "idle",
        "active_task": None,
        "task_start_time": None,
        "color": config['color']
    }
    
    st.session_state.cells_data[cell_key] = cell_data
    return cell_key

def create_task(task_type, parameters):
    """Create a task following your original structure"""
    st.session_state.task_counter += 1
    task_key = f"task_{st.session_state.task_counter}"
    
    task_data = {"task_type": task_type, **parameters}
    st.session_state.task_dict[task_key] = task_data
    return task_key

def simulate_cell_behavior(cell_key, cell_data, task_data, elapsed_time):
    """Simulate realistic battery behavior"""
    if not task_data:
        return cell_data
    
    task_type = task_data["task_type"]
    duration = task_data.get("time_seconds", 300)
    
    # Calculate progress (0 to 1)
    progress = min(elapsed_time / duration, 1.0)
    
    if task_type == "CC_CV":
        # Charging simulation with CC and CV phases
        current_val = task_data.get("current", 1.0)
        cv_voltage = task_data.get("cv_voltage", cell_data["max_voltage"])
        
        if progress < 0.7:  # CC phase (first 70% of time)
            # Constant current, rising voltage
            cell_data["current"] = current_val
            voltage_rise = (cv_voltage - cell_data["voltage"]) * 0.01
            cell_data["voltage"] = min(cell_data["voltage"] + voltage_rise, cv_voltage)
            cell_data["temp"] = min(cell_data["temp"] + 0.05, 45)
            cell_data["capacity"] = min(cell_data["capacity"] + 0.1, 100)
        else:  # CV phase (last 30% of time)
            # Constant voltage, tapering current
            cell_data["voltage"] = cv_voltage
            cell_data["current"] = current_val * (1 - (progress - 0.7) / 0.3)
            cell_data["temp"] = max(cell_data["temp"] - 0.02, 25)
        
        cell_data["status"] = "charging"
        
    elif task_type == "CC_CD":
        # Discharging simulation
        current_val = task_data.get("current", 1.0) if "current" in task_data else 1.0
        
        # Extract current from cc_cp field if needed
        if "cc_cp" in task_data:
            cc_cp = task_data["cc_cp"]
            if 'A' in str(cc_cp):
                current_val = float(str(cc_cp).replace('A', ''))
            elif 'W' in str(cc_cp):
                power = float(str(cc_cp).replace('W', ''))
                current_val = power / cell_data["voltage"]
        
        cell_data["current"] = -current_val  # Negative for discharge
        
        # Voltage drops during discharge
        voltage_drop = (cell_data["voltage"] - cell_data["min_voltage"]) * 0.008
        cell_data["voltage"] = max(cell_data["voltage"] - voltage_drop, cell_data["min_voltage"])
        
        # Temperature rise and capacity decrease
        cell_data["temp"] = min(cell_data["temp"] + 0.03, 40)
        cell_data["capacity"] = max(cell_data["capacity"] - 0.08, 0)
        cell_data["status"] = "discharging"
        
    elif task_type == "IDLE":
        # Rest simulation - parameters stabilize
        cell_data["current"] = 0.0
        cell_data["voltage"] += random.uniform(-0.005, 0.005)  # Small voltage fluctuation
        cell_data["temp"] = 25 + (cell_data["temp"] - 25) * 0.98  # Cooling to ambient
        cell_data["status"] = "idle"
    
    return cell_data

def run_simulation_step():
    """Run one simulation step for all cells"""
    if not st.session_state.is_simulation_running:
        return
    
    st.session_state.simulation_time += 1
    current_time = st.session_state.simulation_time
    
    # Record data point
    data_point = {"time": current_time}
    
    for cell_key, cell_data in st.session_state.cells_data.items():
        # Check if cell has an active task
        if cell_data.get("active_task"):
            task_key = cell_data["active_task"]
            task_data = st.session_state.task_dict.get(task_key)
            
            if task_data:
                # Calculate elapsed time for this task
                start_time = cell_data.get("task_start_time", current_time)
                elapsed_time = current_time - start_time
                
                # Simulate cell behavior
                cell_data = simulate_cell_behavior(cell_key, cell_data, task_data, elapsed_time)
                
                # Check if task is complete
                duration = task_data.get("time_seconds", 300)
                if elapsed_time >= duration:
                    cell_data["active_task"] = None
                    cell_data["task_start_time"] = None
                    cell_data["status"] = "idle"
                    cell_data["current"] = 0.0
        
        # Record cell data
        data_point[f"{cell_key}_voltage"] = cell_data["voltage"]
        data_point[f"{cell_key}_current"] = cell_data["current"]
        data_point[f"{cell_key}_temp"] = cell_data["temp"]
        data_point[f"{cell_key}_capacity"] = cell_data["capacity"]
        
        # Update session state
        st.session_state.cells_data[cell_key] = cell_data
    
    # Add data point to simulation history
    st.session_state.simulation_data.append(data_point)

# Main App Header
st.markdown("""
<div class="main-header">
    <h1>🔋 Advanced Battery Cell Simulation System</h1>
    <p>Professional Battery Testing & Analysis Platform</p>
    <p>Real-time Simulation • Multi-Cell Management • Advanced Analytics</p>
</div>
""", unsafe_allow_html=True)

# Sidebar Controls
with st.sidebar:
    st.header("⚙️ Simulation Control Center")
    
    # Time and status display
    minutes = st.session_state.simulation_time // 60
    seconds = st.session_state.simulation_time % 60
    st.metric("🕐 Simulation Time", f"{minutes:02d}:{seconds:02d}")
    
    status_color = "🟢" if st.session_state.is_simulation_running else "🔴"
    st.metric("📊 Status", f"{status_color} {'Running' if st.session_state.is_simulation_running else 'Stopped'}")
    
    # Control buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("▶️ Start" if not st.session_state.is_simulation_running else "⏸️ Pause", 
                    type="primary", use_container_width=True):
            st.session_state.is_simulation_running = not st.session_state.is_simulation_running
    
    with col2:
        if st.button("⏹️ Reset", use_container_width=True):
            st.session_state.is_simulation_running = False
            st.session_state.simulation_time = 0
            st.session_state.simulation_data = []
            # Reset all cells
            for cell_key in st.session_state.cells_data:
                st.session_state.cells_data[cell_key]["active_task"] = None
                st.session_state.cells_data[cell_key]["task_start_time"] = None
                st.session_state.cells_data[cell_key]["status"] = "idle"
                st.session_state.cells_data[cell_key]["current"] = 0.0
            st.success("Simulation reset!")
    
    st.divider()
    
    # Quick Stats
    st.subheader("📈 Quick Stats")
    total_cells = len(st.session_state.cells_data)
    active_tasks = sum(1 for cell in st.session_state.cells_data.values() if cell.get("active_task"))
    data_points = len(st.session_state.simulation_data)
    
    st.metric("Total Cells", total_cells)
    st.metric("Active Tasks", active_tasks)
    st.metric("Data Points", data_points)

# Main content tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🔋 Cell Configuration", 
    "⚡ Task Management", 
    "📊 Real-time Monitoring", 
    "📈 Data Analysis", 
    "💾 Export & Settings"
])

with tab1:
    st.header("🔋 Cell Configuration")
    
    # Add cells section
    st.subheader("Add New Cells")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Multiple cell creation
        st.write("**Quick Cell Creation:**")
        cell_type_quick = st.selectbox(
            "Select Cell Type",
            options=list(CELL_TYPES.keys()),
            format_func=lambda x: CELL_TYPES[x]['name'],
            key="quick_cell_type"
        )
        
        col_a, col_b = st.columns(2)
        with col_a:
            num_cells = st.number_input("Number of cells to add", min_value=1, max_value=10, value=1)
        with col_b:
            if st.button("➕ Add Cells", type="primary"):
                for i in range(num_cells):
                    cell_key = create_cell(cell_type_quick)
                st.success(f"Added {num_cells} {CELL_TYPES[cell_type_quick]['name']} cell(s)")
                st.rerun()
    
    with col2:
        st.write("**Individual Cell Types:**")
        for cell_type, config in CELL_TYPES.items():
            if st.button(f"Add {config['name']}", key=f"add_{cell_type}", use_container_width=True):
                cell_key = create_cell(cell_type)
                st.success(f"Added {config['name']}")
                st.rerun()
    
    st.divider()
    
    # Display existing cells
    if st.session_state.cells_data:
        st.subheader("🔧 Manage Existing Cells")
        
        # Create grid layout for cells
        cells_per_row = 3
        cell_keys = list(st.session_state.cells_data.keys())
        
        for i in range(0, len(cell_keys), cells_per_row):
            cols = st.columns(cells_per_row)
            
            for j, col in enumerate(cols):
                if i + j < len(cell_keys):
                    cell_key = cell_keys[i + j]
                    cell_data = st.session_state.cells_data[cell_key]
                    
                    with col:
                        # Cell card
                        cell_type = cell_data['type']
                        config = CELL_TYPES[cell_type]
                        
                        st.markdown(f"""
                        <div class="cell-card">
                            <h4 style="color: {config['color']}; margin-bottom: 1rem;">
                                🔋 {cell_key}
                            </h4>
                            <div style="background: white; padding: 1rem; border-radius: 10px; margin-bottom: 1rem;">
                                <p><strong>Type:</strong> {config['name']}</p>
                                <p><strong>Status:</strong> <span style="color: {config['color']};">{cell_data['status'].upper()}</span></p>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Cell metrics in grid
                        metric_col1, metric_col2 = st.columns(2)
                        with metric_col1:
                            st.metric("⚡ Voltage", f"{cell_data['voltage']:.2f}V")
                            st.metric("🌡️ Temperature", f"{cell_data['temp']:.1f}°C")
                        
                        with metric_col2:
                            st.metric("🔌 Current", f"{cell_data['current']:.2f}A")
                            st.metric("🔋 Capacity", f"{cell_data['capacity']:.1f}%")
                        
                        # Control buttons
                        button_col1, button_col2 = st.columns(2)
                        with button_col1:
                            if st.button("🎲 Randomize", key=f"rand_{cell_key}"):
                                # Randomize cell parameters
                                cell_data['voltage'] = config['voltage'] + random.uniform(-0.2, 0.2)
                                cell_data['temp'] = round(random.uniform(25, 40), 1)
                                cell_data['capacity'] = round(random.uniform(*config['capacity_range']), 1)
                                st.success("Parameters randomized!")
                                st.rerun()
                        
                        with button_col2:
                            if st.button("🗑️ Remove", key=f"remove_{cell_key}"):
                                del st.session_state.cells_data[cell_key]
                                st.success("Cell removed!")
                                st.rerun()
    else:
        st.info("No cells configured. Add cells using the options above.")

with tab2:
    st.header("⚡ Task Management")
    
    if not st.session_state.cells_data:
        st.warning("Please add cells first before creating tasks.")
    else:
        # Task creation form
        st.subheader("Create New Task")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            selected_cell = st.selectbox(
                "Select Cell for Task",
                options=list(st.session_state.cells_data.keys()),
                format_func=lambda x: f"{x} ({CELL_TYPES[st.session_state.cells_data[x]['type']]['name']})"
            )
            
            task_type = st.selectbox(
                "Task Type",
                options=["CC_CV", "CC_CD", "IDLE"],
                help="CC_CV: Charging, CC_CD: Discharging, IDLE: Rest period"
            )
        
        with col2:
            duration = st.number_input("Duration (seconds)", min_value=10, max_value=3600, value=300)
            
            if task_type in ["CC_CV", "CC_CD"]:
                current_input = st.text_input(
                    "Current/Power",
                    value="5A",
                    help="Enter current (e.g., '5A') or power (e.g., '10W')"
                )
                
                if task_type == "CC_CV":
                    cv_voltage = st.number_input(
                        "CV Voltage (V)",
                        min_value=3.0,
                        max_value=4.5,
                        value=4.0,
                        step=0.1
                    )
        
        # Create task button
        if st.button("🚀 Create Task", type="primary"):
            task_params = {"time_seconds": duration}
            
            if task_type == "CC_CV":
                task_params.update({
                    "cc_cp": current_input,
                    "cv_voltage": cv_voltage,
                    "current": float(current_input.replace('A', '').replace('W', '')) if current_input.replace('A', '').replace('W', '').replace('.', '').isdigit() else 5.0
                })
            elif task_type == "CC_CD":
                task_params.update({
                    "cc_cp": current_input,
                    "current": float(current_input.replace('A', '').replace('W', '')) if current_input.replace('A', '').replace('W', '').replace('.', '').isdigit() else 5.0
                })
            
            task_key = create_task(task_type, task_params)
            
            # Assign task to cell
            if not st.session_state.cells_data[selected_cell].get("active_task"):
                st.session_state.cells_data[selected_cell]["active_task"] = task_key
                st.session_state.cells_data[selected_cell]["task_start_time"] = st.session_state.simulation_time
                st.success(f"Task {task_key} assigned to {selected_cell}")
            else:
                st.warning(f"Cell {selected_cell} already has an active task!")
        
        st.divider()
        
        # Display active tasks
        st.subheader("🎯 Active Tasks Overview")
        
        active_tasks_data = []
        for cell_key, cell_data in st.session_state.cells_data.items():
            if cell_data.get("active_task"):
                task_key = cell_data["active_task"]
                task_data = st.session_state.task_dict.get(task_key, {})
                
                # Calculate progress
                start_time = cell_data.get("task_start_time", 0)
                elapsed = st.session_state.simulation_time - start_time
                duration = task_data.get("time_seconds", 300)
                progress = min(elapsed / duration * 100, 100)
                
                active_tasks_data.append({
                    "Cell": cell_key,
                    "Task": task_key,
                    "Type": task_data.get("task_type", "Unknown"),
                    "Progress": f"{progress:.1f}%",
                    "Elapsed": f"{elapsed}s",
                    "Duration": f"{duration}s",
                    "Status": cell_data["status"]
                })
        
        if active_tasks_data:
            df_tasks = pd.DataFrame(active_tasks_data)
            st.dataframe(df_tasks, use_container_width=True)
            
            # Task control buttons
            col1, col2 = st.columns(2)
            with col1:
                if st.button("⏹️ Stop All Tasks"):
                    for cell_key in st.session_state.cells_data:
                        st.session_state.cells_data[cell_key]["active_task"] = None
                        st.session_state.cells_data[cell_key]["task_start_time"] = None
                        st.session_state.cells_data[cell_key]["status"] = "idle"
                        st.session_state.cells_data[cell_key]["current"] = 0.0
                    st.success("All tasks stopped!")
                    st.rerun()
        else:
            st.info("No active tasks. Create tasks above to get started.")
        
        # All tasks history
        if st.session_state.task_dict:
            st.subheader("📋 Task History")
            
            tasks_history = []
            for task_key, task_data in st.session_state.task_dict.items():
                tasks_history.append({
                    "Task ID": task_key,
                    "Type": task_data.get("task_type", "Unknown"),
                    "Duration": f"{task_data.get('time_seconds', 0)}s",
                    "Parameters": str({k: v for k, v in task_data.items() if k != "task_type"})
                })
            
            df_history = pd.DataFrame(tasks_history)
            st.dataframe(df_history, use_container_width=True)

with tab3:
    st.header("📊 Real-time Monitoring")
    
    if st.session_state.simulation_data and st.session_state.cells_data:
        # Create comprehensive real-time charts
        recent_data = st.session_state.simulation_data[-100:]  # Last 100 data points
        df = pd.DataFrame(recent_data)
        
        if not df.empty:
            # Multi-parameter dashboard
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('🔋 Voltage Trends', '⚡ Current Trends', '🌡️ Temperature Trends', '📊 Capacity Trends'),
                specs=[[{"secondary_y": False}, {"secondary_y": False}],
                       [{"secondary_y": False}, {"secondary_y": False}]]
            )
            
            # Plot data for each cell
            for cell_key, cell_data in st.session_state.cells_data.items():
                color = cell_data['color']
                cell_type = CELL_TYPES[cell_data['type']]['name']
                
                # Voltage plot
                if f"{cell_key}_voltage" in df.columns:
                    fig.add_trace(
                        go.Scatter(
                            x=df['time'], 
                            y=df[f"{cell_key}_voltage"],
                            name=f"{cell_key}",
                            line=dict(color=color, width=3),
                            hovertemplate=f"<b>{cell_key}</b><br>Time: %{{x}}s<br>Voltage: %{{y:.2f}}V<extra></extra>"
                        ),
                        row=1, col=1
                    )
                
                # Current plot
                if f"{cell_key}_current" in df.columns:
                    fig.add_trace(
                        go.Scatter(
                            x=df['time'], 
                            y=df[f"{cell_key}_current"],
                            name=f"{cell_key}",
                            line=dict(color=color, width=3),
                            showlegend=False,
                            hovertemplate=f"<b>{cell_key}</b><br>Time: %{{x}}s<br>Current: %{{y:.2f}}A<extra></extra>"
                        ),
                        row=1, col=2
                    )
                
                # Temperature plot
                if f"{cell_key}_temp" in df.columns:
                    fig.add_trace(
                        go.Scatter(
                            x=df['time'], 
                            y=df[f"{cell_key}_temp"],
                            name=f"{cell_key}",
                            line=dict(color=color, width=3),
                            showlegend=False,
                            hovertemplate=f"<b>{cell_key}</b><br>Time: %{{x}}s<br>Temperature: %{{y:.1f}}°C<extra></extra>"
                        ),
                        row=2, col=1
                    )
                
                # Capacity plot
                if f"{cell_key}_capacity" in df.columns:
                    fig.add_trace(
                        go.Scatter(
                            x=df['time'], 
                            y=df[f"{cell_key}_capacity"],
                            name=f"{cell_key}",
                            line=dict(color=color, width=3),
                            showlegend=False,
                            hovertemplate=f"<b>{cell_key}</b><br>Time: %{{x}}s<br>Capacity: %{{y:.1f}}%<extra></extra>"
                        ),
                        row=2, col=2
                    )
            
            # Update layout
            fig.update_layout(
                height=700,
                title_text="🔋 Real-time Battery Parameters Dashboard",
                title_x=0.5,
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                template="plotly_white"
            )
            
            # Update axes
            fig.update_xaxes(title_text="Time (seconds)", row=1, col=1)
            fig.update_xaxes(title_text="Time (seconds)", row=1, col=2)
            fig.update_xaxes(title_text="Time (seconds)", row=2, col=1)
            fig.update_xaxes(title_text="Time (seconds)", row=2, col=2)
            
            fig.update_yaxes(title_text="Voltage (V)", row=1, col=1)
            fig.update_yaxes(title_text="Current (A)", row=1, col=2)
            fig.update_yaxes(title_text="Temperature (°C)", row=2, col=1)
            fig.update_yaxes(title_text="Capacity (%)", row=2, col=2)
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Real-time metrics cards
            st.subheader("📊 Current Status Overview")
            
            # Create metrics grid
            cols = st.columns(len(st.session_state.cells_data))
            for i, (cell_key, cell_data) in enumerate(st.session_state.cells_data.items()):
                with cols[i]:
                    cell_type = CELL_TYPES[cell_data['type']]['name']
                    status_emoji = "🔄" if cell_data['status'] == 'charging' else "⬇️" if cell_data['status'] == 'discharging' else "⏸️"
                    
                    st.markdown(f"""
                    <div class="metric-container">
                        <h4 style="color: {cell_data['color']}; margin-bottom: 1rem;">
                            {status_emoji} {cell_key}
                        </h4>
                        <p><strong>Type:</strong> {cell_type}</p>
                        <p><strong>Status:</strong> {cell_data['status'].upper()}</p>
                        <hr>
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; text-align: left;">
                            <div><strong>⚡ Voltage:</strong><br>{cell_data['voltage']:.2f}V</div>
                            <div><strong>🔌 Current:</strong><br>{cell_data['current']:.2f}A</div>
                            <div><strong>🌡️ Temp:</strong><br>{cell_data['temp']:.1f}°C</div>
                            <div><strong>🔋 Capacity:</strong><br>{cell_data['capacity']:.1f}%</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        
        # Auto-refresh for real-time updates
        if st.session_state.is_simulation_running:
            run_simulation_step()
            time.sleep(0.5)  # 0.5 second delay for smoother animation
            st.rerun()
    
    else:
        st.info("🚀 Start the simulation to see real-time monitoring data!")
        if st.button("▶️ Quick Start Demo", type="primary"):
            # Create demo cells and tasks
            demo_cell1 = create_cell('lfp')
            demo_cell2 = create_cell('li-ion')
            
            # Create demo tasks
            task1 = create_task('CC_CV', {
                'time_seconds': 300,
                'cc_cp': '3A',
                'cv_voltage': 3.6,
                'current': 3.0
            })
            
            task2 = create_task('CC_CD', {
                'time_seconds': 200,
                'cc_cp': '2A',
                'current': 2.0
            })
            
            # Assign tasks
            st.session_state.cells_data[demo_cell1]['active_task'] = task1
            st.session_state.cells_data[demo_cell1]['task_start_time'] = 0
            
            st.session_state.cells_data[demo_cell2]['active_task'] = task2
            st.session_state.cells_data[demo_cell2]['task_start_time'] = 0
            
            st.session_state.is_simulation_running = True
            st.success("Demo started! Check the real-time monitoring.")
            st.rerun()

with tab4:
    st.header("📈 Advanced Data Analysis")
    
    if st.session_state.simulation_data and len(st.session_state.simulation_data) > 1:
        df_full = pd.DataFrame(st.session_state.simulation_data)
        
        # Analysis overview
        st.subheader("🎯 Simulation Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📊 Total Runtime", f"{st.session_state.simulation_time}s")
        with col2:
            st.metric("📈 Data Points", len(st.session_state.simulation_data))
        with col3:
            total_energy = 0
            for cell_key, cell_data in st.session_state.cells_data.items():
                total_energy += abs(cell_data['voltage'] * cell_data['current'])
            st.metric("⚡ Total Power", f"{total_energy:.2f}W")
        with col4:
            avg_temp = np.mean([cell_data['temp'] for cell_data in st.session_state.cells_data.values()])
            st.metric("🌡️ Avg Temperature", f"{avg_temp:.1f}°C")
        
        st.divider()
        
        # Comparative analysis
        st.subheader("🔬 Comparative Cell Analysis")
        
        # Cell comparison charts
        comparison_metrics = st.selectbox(
            "Select metrics to compare",
            ["All Parameters", "Voltage", "Current", "Temperature", "Capacity"]
        )
        
        if comparison_metrics == "All Parameters":
            # Multi-metric comparison
            fig_comparison = make_subplots(
                rows=2, cols=2,
                subplot_titles=('Voltage Comparison', 'Current Comparison', 'Temperature Comparison', 'Capacity Comparison')
            )
            
            cell_names = []
            voltages = []
            currents = []
            temperatures = []
            capacities = []
            colors = []
            
            for cell_key, cell_data in st.session_state.cells_data.items():
                cell_names.append(cell_key)
                voltages.append(cell_data['voltage'])
                currents.append(cell_data['current'])
                temperatures.append(cell_data['temp'])
                capacities.append(cell_data['capacity'])
                colors.append(cell_data['color'])
            
            # Voltage bars
            fig_comparison.add_trace(
                go.Bar(x=cell_names, y=voltages, name="Voltage", marker_color=colors, showlegend=False),
                row=1, col=1
            )
            
            # Current bars
            fig_comparison.add_trace(
                go.Bar(x=cell_names, y=currents, name="Current", marker_color=colors, showlegend=False),
                row=1, col=2
            )
            
            # Temperature bars
            fig_comparison.add_trace(
                go.Bar(x=cell_names, y=temperatures, name="Temperature", marker_color=colors, showlegend=False),
                row=2, col=1
            )
            
            # Capacity bars
            fig_comparison.add_trace(
                go.Bar(x=cell_names, y=capacities, name="Capacity", marker_color=colors, showlegend=False),
                row=2, col=2
            )
            
            fig_comparison.update_layout(height=600, title_text="📊 Multi-Parameter Cell Comparison")
            fig_comparison.update_yaxes(title_text="Voltage (V)", row=1, col=1)
            fig_comparison.update_yaxes(title_text="Current (A)", row=1, col=2)
            fig_comparison.update_yaxes(title_text="Temperature (°C)", row=2, col=1)
            fig_comparison.update_yaxes(title_text="Capacity (%)", row=2, col=2)
            
            st.plotly_chart(fig_comparison, use_container_width=True)
        
        # Statistical analysis
        st.subheader("📊 Statistical Analysis")
        
        # Create statistics table
        stats_data = []
        for cell_key, cell_data in st.session_state.cells_data.items():
            # Calculate statistics from historical data
            cell_voltage_data = [point.get(f"{cell_key}_voltage", 0) for point in st.session_state.simulation_data]
            cell_current_data = [point.get(f"{cell_key}_current", 0) for point in st.session_state.simulation_data]
            cell_temp_data = [point.get(f"{cell_key}_temp", 0) for point in st.session_state.simulation_data]
            cell_capacity_data = [point.get(f"{cell_key}_capacity", 0) for point in st.session_state.simulation_data]
            
            stats_data.append({
                "Cell ID": cell_key,
                "Type": CELL_TYPES[cell_data['type']]['name'],
                "Current Status": cell_data['status'],
                "Voltage (Min/Max/Avg)": f"{min(cell_voltage_data):.2f} / {max(cell_voltage_data):.2f} / {np.mean(cell_voltage_data):.2f}",
                "Current (Min/Max/Avg)": f"{min(cell_current_data):.2f} / {max(cell_current_data):.2f} / {np.mean(cell_current_data):.2f}",
                "Temperature (Min/Max/Avg)": f"{min(cell_temp_data):.1f} / {max(cell_temp_data):.1f} / {np.mean(cell_temp_data):.1f}",
                "Capacity (Min/Max/Avg)": f"{min(cell_capacity_data):.1f} / {max(cell_capacity_data):.1f} / {np.mean(cell_capacity_data):.1f}",
                "Energy (Wh)": f"{np.trapz([v*abs(c) for v,c in zip(cell_voltage_data, cell_current_data)]) / 3600:.2f}"
            })
        
        df_stats = pd.DataFrame(stats_data)
        st.dataframe(df_stats, use_container_width=True)
        
        # Distribution analysis
        st.subheader("📈 Parameter Distribution Analysis")
        
        selected_param = st.selectbox(
            "Select parameter for distribution analysis",
            ["voltage", "current", "temp", "capacity"]
        )
        
        # Create distribution plot
        fig_dist = go.Figure()
        
        for cell_key, cell_data in st.session_state.cells_data.items():
            param_data = [point.get(f"{cell_key}_{selected_param}", 0) for point in st.session_state.simulation_data]
            
            fig_dist.add_trace(go.Histogram(
                x=param_data,
                name=cell_key,
                opacity=0.7,
                marker_color=cell_data['color']
            ))
        
        fig_dist.update_layout(
            title=f"📊 {selected_param.title()} Distribution Across All Cells",
            xaxis_title=f"{selected_param.title()} Value",
            yaxis_title="Frequency",
            barmode='overlay'
        )
        
        st.plotly_chart(fig_dist, use_container_width=True)
        
        # Performance metrics
        st.subheader("⚡ Performance Metrics")
        
        perf_col1, perf_col2 = st.columns(2)
        
        with perf_col1:
            # Efficiency analysis
            st.write("**Energy Efficiency Analysis**")
            efficiency_data = []
            
            for cell_key, cell_data in st.session_state.cells_data.items():
                cell_voltage_data = [point.get(f"{cell_key}_voltage", 0) for point in st.session_state.simulation_data]
                cell_current_data = [point.get(f"{cell_key}_current", 0) for point in st.session_state.simulation_data]
                
                # Calculate energy in/out
                energy_in = sum([v*c for v,c in zip(cell_voltage_data, cell_current_data) if c > 0])
                energy_out = sum([v*abs(c) for v,c in zip(cell_voltage_data, cell_current_data) if c < 0])
                efficiency = (energy_out / energy_in * 100) if energy_in > 0 else 0
                
                efficiency_data.append({
                    "Cell": cell_key,
                    "Energy In (Wh)": f"{energy_in / 3600:.2f}",
                    "Energy Out (Wh)": f"{energy_out / 3600:.2f}",
                    "Efficiency (%)": f"{efficiency:.1f}"
                })
            
            df_efficiency = pd.DataFrame(efficiency_data)
            st.dataframe(df_efficiency, use_container_width=True)
        
        with perf_col2:
            # Thermal analysis
            st.write("**Thermal Performance Analysis**")
            thermal_data = []
            
            for cell_key, cell_data in st.session_state.cells_data.items():
                cell_temp_data = [point.get(f"{cell_key}_temp", 0) for point in st.session_state.simulation_data]
                
                thermal_data.append({
                    "Cell": cell_key,
                    "Min Temp (°C)": f"{min(cell_temp_data):.1f}",
                    "Max Temp (°C)": f"{max(cell_temp_data):.1f}",
                    "Temp Range (°C)": f"{max(cell_temp_data) - min(cell_temp_data):.1f}",
                    "Avg Temp (°C)": f"{np.mean(cell_temp_data):.1f}"
                })
            
            df_thermal = pd.DataFrame(thermal_data)
            st.dataframe(df_thermal, use_container_width=True)
        
        # Trend analysis
        st.subheader("📈 Trend Analysis")
        
        trend_param = st.selectbox(
            "Select parameter for trend analysis",
            ["voltage", "current", "temp", "capacity"],
            key="trend_param"
        )
        
        # Create trend plot with moving averages
        fig_trend = go.Figure()
        
        for cell_key, cell_data in st.session_state.cells_data.items():
            param_data = [point.get(f"{cell_key}_{trend_param}", 0) for point in st.session_state.simulation_data]
            time_data = [point.get("time", 0) for point in st.session_state.simulation_data]
            
            # Calculate moving average
            window_size = min(10, len(param_data))
            if len(param_data) >= window_size:
                moving_avg = pd.Series(param_data).rolling(window=window_size).mean()
                
                # Raw data
                fig_trend.add_trace(go.Scatter(
                    x=time_data,
                    y=param_data,
                    mode='lines',
                    name=f"{cell_key} (Raw)",
                    line=dict(color=cell_data['color'], width=1),
                    opacity=0.3
                ))
                
                # Moving average
                fig_trend.add_trace(go.Scatter(
                    x=time_data,
                    y=moving_avg,
                    mode='lines',
                    name=f"{cell_key} (Trend)",
                    line=dict(color=cell_data['color'], width=3)
                ))
        
        fig_trend.update_layout(
            title=f"📈 {trend_param.title()} Trend Analysis with Moving Averages",
            xaxis_title="Time (seconds)",
            yaxis_title=f"{trend_param.title()} Value",
            height=500
        )
        
        st.plotly_chart(fig_trend, use_container_width=True)
    
    else:
        st.info("📊 Run simulation to generate data for analysis!")

with tab5:
    st.header("💾 Export & Settings")
    
    # Export section
    st.subheader("📤 Data Export")
    
    if st.session_state.simulation_data:
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**📊 Simulation Data Export**")
            
            export_format = st.selectbox(
                "Choose export format",
                ["CSV", "JSON", "Excel (Advanced)"]
            )
            
            # Time range selection
            max_time = st.session_state.simulation_time
            time_range = st.slider(
                "Select time range to export",
                0, max_time,
                (0, max_time),
                disabled=(max_time == 0)
            )
            
            # Column selection for CSV
            if export_format == "CSV":
                available_columns = ["time"]
                for cell_key in st.session_state.cells_data.keys():
                    available_columns.extend([
                        f"{cell_key}_voltage",
                        f"{cell_key}_current", 
                        f"{cell_key}_temp",
                        f"{cell_key}_capacity"
                    ])
                
                selected_columns = st.multiselect(
                    "Select columns to export",
                    available_columns,
                    default=available_columns
                )
            
            if st.button("📥 Generate Export File", type="primary"):
                # Filter data by time range
                filtered_data = [
                    point for point in st.session_state.simulation_data 
                    if time_range[0] <= point.get("time", 0) <= time_range[1]
                ]
                
                if not filtered_data:
                    st.error("No data in selected time range!")
                else:
                    df_export = pd.DataFrame(filtered_data)
                    
                    if export_format == "CSV":
                        if selected_columns:
                            df_export = df_export[selected_columns]
                        csv_data = df_export.to_csv(index=False)
                        
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv_data,
                            file_name=f"battery_simulation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv"
                        )
                    
                    elif export_format == "JSON":
                        export_dict = {
                            "metadata": {
                                "export_time": datetime.now().isoformat(),
                                "simulation_duration": st.session_state.simulation_time,
                                "total_cells": len(st.session_state.cells_data),
                                "data_points": len(filtered_data)
                            },
                            "cell_configuration": st.session_state.cells_data,
                            "task_configuration": st.session_state.task_dict,
                            "simulation_data": filtered_data
                        }
                        
                        json_data = json.dumps(export_dict, indent=2)
                        
                        st.download_button(
                            label="📥 Download JSON",
                            data=json_data,
                            file_name=f"battery_simulation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                    
                    elif export_format == "Excel (Advanced)":
                        # Create Excel file with multiple sheets
                        buffer = io.BytesIO()
                        
                        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                            # Main data sheet
                            df_export.to_excel(writer, sheet_name='Simulation Data', index=False)
                            
                            # Cell configuration sheet
                            cells_config = []
                            for cell_key, cell_data in st.session_state.cells_data.items():
                                cells_config.append({
                                    "Cell ID": cell_key,
                                    "Type": cell_data['type'],
                                    "Initial Voltage": CELL_TYPES[cell_data['type']]['voltage'],
                                    "Min Voltage": cell_data['min_voltage'],
                                    "Max Voltage": cell_data['max_voltage'],
                                    "Current Voltage": cell_data['voltage'],
                                    "Current Temperature": cell_data['temp'],
                                    "Current Capacity": cell_data['capacity'],
                                    "Status": cell_data['status']
                                })
                            
                            pd.DataFrame(cells_config).to_excel(writer, sheet_name='Cell Configuration', index=False)
                            
                            # Task configuration sheet
                            tasks_config = []
                            for task_key, task_data in st.session_state.task_dict.items():
                                tasks_config.append({
                                    "Task ID": task_key,
                                    "Type": task_data.get('task_type', 'Unknown'),
                                    "Duration": task_data.get('time_seconds', 0),
                                    "Parameters": str(task_data)
                                })
                            
                            pd.DataFrame(tasks_config).to_excel(writer, sheet_name='Task Configuration', index=False)
                            
                            # Summary statistics sheet
                            summary_stats = []
                            for cell_key, cell_data in st.session_state.cells_data.items():
                                cell_voltage_data = [point.get(f"{cell_key}_voltage", 0) for point in filtered_data]
                                cell_current_data = [point.get(f"{cell_key}_current", 0) for point in filtered_data]
                                cell_temp_data = [point.get(f"{cell_key}_temp", 0) for point in filtered_data]
                                cell_capacity_data = [point.get(f"{cell_key}_capacity", 0) for point in filtered_data]
                                
                                summary_stats.append({
                                    "Cell ID": cell_key,
                                    "Cell Type": CELL_TYPES[cell_data['type']]['name'],
                                    "Avg Voltage": np.mean(cell_voltage_data),
                                    "Max Voltage": max(cell_voltage_data),
                                    "Min Voltage": min(cell_voltage_data),
                                    "Avg Current": np.mean(cell_current_data),
                                    "Max Current": max(cell_current_data),
                                    "Min Current": min(cell_current_data),
                                    "Avg Temperature": np.mean(cell_temp_data),
                                    "Max Temperature": max(cell_temp_data),
                                    "Min Temperature": min(cell_temp_data),
                                    "Final Capacity": cell_capacity_data[-1] if cell_capacity_data else 0,
                                    "Energy (Wh)": np.trapz([v*abs(c) for v,c in zip(cell_voltage_data, cell_current_data)]) / 3600
                                })
                            
                            pd.DataFrame(summary_stats).to_excel(writer, sheet_name='Summary Statistics', index=False)
                        
                        st.download_button(
                            label="📥 Download Excel",
                            data=buffer.getvalue(),
                            file_name=f"battery_simulation_advanced_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
        
        with col2:
            st.write("**📊 Export Preview**")
            
            if st.session_state.simulation_data:
                preview_df = pd.DataFrame(st.session_state.simulation_data[-10:])  # Last 10 rows
                st.write("Last 10 data points:")
                st.dataframe(preview_df, use_container_width=True)
                
                st.metric("Total Data Points", len(st.session_state.simulation_data))
                st.metric("File Size Estimate", f"{len(str(st.session_state.simulation_data)) / 1024:.1f} KB")
    
    else:
        st.info("No simulation data available for export. Run a simulation first!")
    
    st.divider()
    
    # Configuration management
    st.subheader("⚙️ Configuration Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**💾 Save Configuration**")
        
        config_name = st.text_input("Configuration name", "my_battery_config")
        
        if st.button("💾 Save Current Configuration"):
            config_data = {
                "cells_data": st.session_state.cells_data,
                "task_dict": st.session_state.task_dict,
                "saved_at": datetime.now().isoformat(),
                "cell_counter": st.session_state.cell_counter,
                "task_counter": st.session_state.task_counter
            }
            
            config_json = json.dumps(config_data, indent=2)
            
            st.download_button(
                label="📥 Download Configuration",
                data=config_json,
                file_name=f"{config_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    with col2:
        st.write("**📁 Load Configuration**")
        
        uploaded_config = st.file_uploader(
            "Upload configuration file",
            type=['json'],
            help="Upload a previously saved configuration file"
        )
        
        if uploaded_config is not None:
            try:
                config_data = json.load(uploaded_config)
                
                if st.button("🔄 Load Configuration"):
                    st.session_state.cells_data = config_data.get("cells_data", {})
                    st.session_state.task_dict = config_data.get("task_dict", {})
                    st.session_state.cell_counter = config_data.get("cell_counter", 0)
                    st.session_state.task_counter = config_data.get("task_counter", 0)
                    
                    # Reset simulation state
                    st.session_state.is_simulation_running = False
                    st.session_state.simulation_time = 0
                    st.session_state.simulation_data = []
                    
                    st.success("Configuration loaded successfully!")
                    st.rerun()
                    
            except Exception as e:
                st.error(f"Error loading configuration: {str(e)}")
    
    st.divider()
    
    # System settings
    st.subheader("🔧 System Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**🎛️ Simulation Settings**")
        
        # These would typically be stored in session state
        simulation_speed = st.slider(
            "Simulation speed multiplier",
            0.1, 5.0, 1.0, 0.1,
            help="Adjust simulation speed (higher = faster)"
        )
        
        auto_export = st.checkbox(
            "Auto-export data every 100 points",
            help="Automatically export data periodically"
        )
        
        max_data_points = st.number_input(
            "Maximum data points to store",
            1000, 50000, 10000,
            help="Limit data points to prevent memory issues"
        )
    
    with col2:
        st.write("**🗑️ System Cleanup**")
        
        if st.button("🗑️ Clear All Data", type="secondary"):
            st.session_state.cells_data = {}
            st.session_state.task_dict = {}
            st.session_state.simulation_data = []
            st.session_state.is_simulation_running = False
            st.session_state.simulation_time = 0
            st.session_state.cell_counter = 0
            st.session_state.task_counter = 0
            st.success("All data cleared!")
            st.rerun()
        
        if st.button("🔄 Reset Simulation Only"):
            st.session_state.simulation_data = []
            st.session_state.is_simulation_running = False
            st.session_state.simulation_time = 0
            # Reset cell states
            for cell_key in st.session_state.cells_data:
                st.session_state.cells_data[cell_key]["active_task"] = None
                st.session_state.cells_data[cell_key]["task_start_time"] = None
                st.session_state.cells_data[cell_key]["status"] = "idle"
                st.session_state.cells_data[cell_key]["current"] = 0.0
            st.success("Simulation reset!")
            st.rerun()
        
        st.info(f"💾 Memory usage: {len(str(st.session_state.simulation_data)) / 1024:.1f} KB")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p>🔋 <strong>Advanced Battery Cell Simulation System</strong></p>
    <p>Professional battery testing and analysis platform with real-time monitoring</p>
    <p>Developed with Streamlit • Real-time Simulation • Multi-cell Management • Advanced Analytics</p>
</div>
""", unsafe_allow_html=True)

# Auto-refresh mechanism for real-time updates
if st.session_state.is_simulation_running:
    time.sleep(1)
    st.rerun()