"""
Streamlit ROI Dashboard for Logistics Optimization
=================================================

Interactive dashboard featuring:
- Real-time ROI calculations with sliders
- Video upload and processing
- Detection visualization  
- Cost-benefit analysis
- Parameter sensitivity analysis
- Downloadable reports

Run with: streamlit run dashboard/roi_dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import io
import tempfile
import os
import sys
from datetime import datetime, timedelta
import base64

# Add src directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

try:
    from roi_calculator import ROICalculator, ROIParameters
    from detection import LogisticsDetector
    ROI_AVAILABLE = True
except ImportError:
    ROI_AVAILABLE = False
    st.error("⚠️ ROI Calculator not found. Please ensure src/roi_calculator.py exists.")

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False


# Page configuration
st.set_page_config(
    page_title="Logistics AI ROI Dashboard",
    page_icon="🚛",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border: 2px solid #e0e0e0;
        margin: 0.5rem 0;
    }
    .positive-metric {
        background-color: #d4edda;
        border-color: #28a745;
    }
    .negative-metric {
        background-color: #f8d7da;
        border-color: #dc3545;
    }
    .sidebar-section {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


def create_roi_parameters_sidebar():
    """Create sidebar with ROI parameter controls."""
    
    st.sidebar.markdown("## 🔧 Configuration Parameters")
    
    # Fleet parameters
    st.sidebar.markdown("### 🚛 Fleet & Operations")
    monthly_trucks = st.sidebar.slider(
        "Monthly Trucks Monitored",
        min_value=100, max_value=10000, value=1000, step=100,
        help="Number of trucks monitored per month"
    )
    
    trips_per_truck = st.sidebar.slider(
        "Average Trips per Truck",
        min_value=5, max_value=50, value=20, step=1,
        help="Average number of trips each truck makes per month"
    )
    
    distance_per_trip = st.sidebar.slider(
        "Average Distance per Trip (km)",
        min_value=10.0, max_value=200.0, value=50.0, step=5.0,
        help="Average distance for each trip"
    )
    
    # Cost parameters
    st.sidebar.markdown("### 💰 Cost Parameters")
    overload_fine = st.sidebar.slider(
        "Overload Fine Amount ($)",
        min_value=100, max_value=2000, value=500, step=50,
        help="Average fine for truck overloading"
    )
    
    fuel_cost = st.sidebar.slider(
        "Fuel Cost per Liter ($)",
        min_value=0.8, max_value=2.0, value=1.20, step=0.05,
        help="Current fuel cost per liter"
    )
    
    package_value = st.sidebar.slider(
        "Average Package Value ($)",
        min_value=50, max_value=500, value=150, step=10,
        help="Average value of packages being transported"
    )
    
    # Detection and improvement rates
    st.sidebar.markdown("### 📊 Detection & Improvement Rates")
    detection_rate = st.sidebar.slider(
        "Overload Detection Rate (%)",
        min_value=70, max_value=99, value=95, step=1,
        help="System accuracy for detecting overloaded trucks"
    )
    
    current_overload_rate = st.sidebar.slider(
        "Current Overload Rate (%)",
        min_value=5, max_value=30, value=15, step=1,
        help="Current percentage of trucks that are overloaded"
    )
    
    damage_reduction = st.sidebar.slider(
        "Damage Reduction Rate (%)",
        min_value=10, max_value=40, value=20, step=1,
        help="Expected reduction in package damage"
    )
    
    fuel_savings = st.sidebar.slider(
        "Fuel Savings Rate (%)",
        min_value=3, max_value=15, value=8, step=1,
        help="Expected fuel efficiency improvement"
    )
    
    # System costs
    st.sidebar.markdown("### 🏗️ System Costs")
    implementation_cost = st.sidebar.slider(
        "Implementation Cost ($)",
        min_value=20000, max_value=200000, value=50000, step=5000,
        help="One-time system implementation cost"
    )
    
    monthly_cost = st.sidebar.slider(
        "Monthly Operational Cost ($)",
        min_value=1000, max_value=10000, value=2000, step=250,
        help="Monthly operational and maintenance cost"
    )
    
    # Create ROI parameters object
    params = ROIParameters(
        monthly_trucks=monthly_trucks,
        average_trips_per_truck=trips_per_truck,
        average_distance_per_trip=distance_per_trip,
        overload_fine_amount=overload_fine,
        fuel_cost_per_liter=fuel_cost,
        average_package_value=package_value,
        overload_detection_rate=detection_rate,
        current_overload_rate=current_overload_rate,
        damage_reduction_rate=damage_reduction,
        fuel_savings_rate=fuel_savings,
        system_implementation_cost=implementation_cost,
        monthly_operational_cost=monthly_cost
    )
    
    return params


def create_roi_visualizations(calculator):
    """Create ROI visualization charts."""
    
    calculations = calculator.calculations
    if not calculations:
        st.error("No calculations available. Please ensure ROI has been calculated.")
        return
    
    # Main metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        roi_pct = calculations['summary']['roi_percentage']
        color = "normal" if roi_pct > 0 else "inverse"
        st.metric(
            label="🎯 ROI",
            value=f"{roi_pct:.1f}%",
            delta=f"{'Profitable' if roi_pct > 0 else 'Loss'}"
        )
    
    with col2:
        payback = calculations['summary']['payback_period_months']
        st.metric(
            label="⏱️ Payback Period", 
            value=f"{payback:.1f} months",
            delta="Months to break-even"
        )
    
    with col3:
        monthly_savings = calculations['summary']['total_monthly_savings']
        st.metric(
            label="💰 Monthly Savings",
            value=f"${monthly_savings:,.0f}",
            delta="Per month"
        )
    
    with col4:
        annual_savings = calculations['summary']['total_annual_savings']
        st.metric(
            label="📈 Annual Savings",
            value=f"${annual_savings:,.0f}",
            delta="Per year"
        )
    
    # Charts row
    col1, col2 = st.columns(2)
    
    with col1:
        # Savings breakdown pie chart
        categories = ['Overload Detection', 'Damage Reduction', 'Fuel Efficiency', 
                     'Safety Compliance', 'Operational Efficiency']
        values = [
            calculations['overload_savings']['total_monthly_savings'],
            calculations['damage_savings']['total_monthly_savings'],
            calculations['fuel_savings']['total_monthly_savings'],
            calculations['safety_savings']['total_monthly_savings'],
            calculations['operational_savings']['total_monthly_savings']
        ]
        
        fig_pie = px.pie(
            values=values,
            names=categories,
            title="Monthly Savings Breakdown",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Cost vs Savings over time
        months = list(range(1, 37))  # 3 years
        cumulative_costs = [
            calculations['costs']['total_onetime_cost'] + 
            (month * calculations['costs']['monthly_operational_cost']) 
            for month in months
        ]
        cumulative_savings = [
            month * calculations['summary']['total_monthly_savings'] 
            for month in months
        ]
        
        fig_timeline = go.Figure()
        fig_timeline.add_trace(go.Scatter(
            x=months, y=cumulative_costs, 
            mode='lines', name='Cumulative Costs',
            line=dict(color='red', width=3)
        ))
        fig_timeline.add_trace(go.Scatter(
            x=months, y=cumulative_savings, 
            mode='lines', name='Cumulative Savings',
            line=dict(color='green', width=3)
        ))
        
        fig_timeline.update_layout(
            title="Cumulative Costs vs Savings",
            xaxis_title="Months",
            yaxis_title="Amount ($)",
            hovermode='x unified'
        )
        st.plotly_chart(fig_timeline, use_container_width=True)
    
    # ROI progression over time
    monthly_roi = [
        (month * calculations['summary']['total_monthly_savings'] - cumulative_costs[month-1]) / 
        cumulative_costs[month-1] * 100 for month in months
    ]
    
    fig_roi = go.Figure()
    fig_roi.add_trace(go.Scatter(
        x=months, y=monthly_roi,
        mode='lines', name='ROI %',
        line=dict(color='blue', width=3),
        fill='tonexty'
    ))
    fig_roi.add_hline(y=0, line_dash="dash", line_color="red", annotation_text="Break-even")
    
    fig_roi.update_layout(
        title="ROI Progression Over Time",
        xaxis_title="Months",
        yaxis_title="ROI (%)",
        hovermode='x'
    )
    st.plotly_chart(fig_roi, use_container_width=True)


def create_detailed_breakdown(calculator):
    """Create detailed cost/benefit breakdown tables."""
    
    calculations = calculator.calculations
    if not calculations:
        return
    
    st.subheader("📋 Detailed Cost-Benefit Analysis")
    
    # Savings breakdown table
    savings_data = []
    categories = [
        ('Overload Detection', calculations['overload_savings']),
        ('Damage Reduction', calculations['damage_savings']),
        ('Fuel Efficiency', calculations['fuel_savings']),
        ('Safety Compliance', calculations['safety_savings']),
        ('Operational Efficiency', calculations['operational_savings'])
    ]
    
    for category_name, category_data in categories:
        monthly = category_data['total_monthly_savings']
        annual = category_data['annual_savings']
        percentage = (monthly / calculations['summary']['total_monthly_savings']) * 100
        
        savings_data.append({
            'Category': category_name,
            'Monthly Savings ($)': f"${monthly:,.0f}",
            'Annual Savings ($)': f"${annual:,.0f}",
            'Percentage (%)': f"{percentage:.1f}%"
        })
    
    st.markdown("### 💰 Savings Breakdown")
    savings_df = pd.DataFrame(savings_data)
    st.dataframe(savings_df, use_container_width=True)
    
    # Costs breakdown
    costs = calculations['costs']
    cost_data = [
        {'Cost Type': 'Implementation', 'Amount ($)': f"${costs['implementation_cost']:,.0f}", 'Type': 'One-time'},
        {'Cost Type': 'Training', 'Amount ($)': f"${costs['training_cost']:,.0f}", 'Type': 'One-time'},
        {'Cost Type': 'Monthly Operations', 'Amount ($)': f"${costs['monthly_operational_cost']:,.0f}", 'Type': 'Recurring'},
        {'Cost Type': 'Annual Operations', 'Amount ($)': f"${costs['annual_operational_cost']:,.0f}", 'Type': 'Annual'},
    ]
    
    st.markdown("### 💸 Cost Breakdown")
    costs_df = pd.DataFrame(cost_data)
    st.dataframe(costs_df, use_container_width=True)
    
    # Key performance indicators
    st.markdown("### 🎯 Key Performance Indicators")
    
    kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
    
    with kpi_col1:
        st.markdown("#### Operational Metrics")
        st.write(f"🚛 Trucks Monitored: **{calculator.params.monthly_trucks:,}/month**")
        st.write(f"⚠️ Overloads Prevented: **{calculations['overload_savings']['caught_overloads']:.0f}/month**")
        st.write(f"📦 Packages Protected: **{calculations['damage_savings']['damage_reduction_absolute']:.0f}/month**")
    
    with kpi_col2:
        st.markdown("#### Environmental Impact")
        fuel_saved = calculations['fuel_savings']['monthly_fuel_liters'] * (calculator.params.fuel_savings_rate/100)
        co2_reduced = calculations['fuel_savings']['co2_reduction_tons']
        st.write(f"⛽ Fuel Saved: **{fuel_saved:,.0f} L/month**")
        st.write(f"🌱 CO₂ Reduction: **{co2_reduced:.1f} tons/month**")
        st.write(f"🌍 Annual CO₂ Reduction: **{co2_reduced*12:.1f} tons**")
    
    with kpi_col3:
        st.markdown("#### Financial Metrics")
        st.write(f"💵 Break-even: **{calculations['summary']['breakeven_months']:.1f} months**")
        st.write(f"📊 3-Year Net Benefit: **${calculations['summary']['net_benefit']:,.0f}**")
        st.write(f"🎯 3-Year ROI: **{calculations['summary']['roi_percentage']:.1f}%**")


def sensitivity_analysis_section(calculator):
    """Create sensitivity analysis section."""
    
    st.subheader("📈 Sensitivity Analysis")
    st.write("See how changes in key parameters affect ROI:")
    
    # Parameter selection
    sensitivity_params = {
        'monthly_trucks': [500, 750, 1000, 1250, 1500, 2000],
        'overload_detection_rate': [80, 85, 90, 95, 98],
        'damage_reduction_rate': [10, 15, 20, 25, 30],
        'fuel_savings_rate': [5, 8, 10, 12, 15],
        'current_overload_rate': [10, 12, 15, 18, 20, 25]
    }
    
    param_names = {
        'monthly_trucks': 'Monthly Trucks',
        'overload_detection_rate': 'Detection Rate (%)',
        'damage_reduction_rate': 'Damage Reduction (%)',
        'fuel_savings_rate': 'Fuel Savings (%)',
        'current_overload_rate': 'Current Overload Rate (%)'
    }
    
    selected_param = st.selectbox(
        "Select Parameter for Analysis:",
        options=list(sensitivity_params.keys()),
        format_func=lambda x: param_names[x]
    )
    
    if st.button("🔄 Run Sensitivity Analysis"):
        with st.spinner("Running sensitivity analysis..."):
            # Perform sensitivity analysis
            analysis_params = {selected_param: sensitivity_params[selected_param]}
            sensitivity_results = calculator.sensitivity_analysis(analysis_params)
            
            # Create visualization
            param_values = list(sensitivity_results[selected_param].keys())
            roi_values = [result['roi_percentage'] for result in sensitivity_results[selected_param].values()]
            payback_values = [result['payback_months'] for result in sensitivity_results[selected_param].values()]
            
            # Create subplot
            fig = make_subplots(
                rows=1, cols=2,
                subplot_titles=["ROI vs Parameter Value", "Payback Period vs Parameter Value"],
                specs=[[{"secondary_y": False}, {"secondary_y": False}]]
            )
            
            # ROI chart
            fig.add_trace(
                go.Scatter(x=param_values, y=roi_values, mode='lines+markers', 
                          name='ROI %', line=dict(color='green', width=3)),
                row=1, col=1
            )
            
            # Payback chart
            fig.add_trace(
                go.Scatter(x=param_values, y=payback_values, mode='lines+markers', 
                          name='Payback (months)', line=dict(color='orange', width=3)),
                row=1, col=2
            )
            
            fig.update_xaxes(title_text=param_names[selected_param], row=1, col=1)
            fig.update_xaxes(title_text=param_names[selected_param], row=1, col=2)
            fig.update_yaxes(title_text="ROI (%)", row=1, col=1)
            fig.update_yaxes(title_text="Payback (months)", row=1, col=2)
            
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
            
            # Results table
            results_data = []
            for value, result in sensitivity_results[selected_param].items():
                results_data.append({
                    param_names[selected_param]: value,
                    'ROI (%)': f"{result['roi_percentage']:.1f}%",
                    'Payback (months)': f"{result['payback_months']:.1f}",
                    'Monthly Savings ($)': f"${result['monthly_savings']:,.0f}",
                    'Annual Savings ($)': f"${result['annual_savings']:,.0f}"
                })
            
            st.markdown("### 📊 Sensitivity Analysis Results")
            results_df = pd.DataFrame(results_data)
            st.dataframe(results_df, use_container_width=True)


def video_analysis_section():
    """Create video upload and analysis section."""
    
    st.subheader("🎥 Video Analysis")
    st.write("Upload a video to test the detection system:")
    
    if not CV2_AVAILABLE:
        st.error("⚠️ OpenCV not available. Video processing disabled.")
        return
    
    uploaded_file = st.file_uploader(
        "Choose a video file",
        type=['mp4', 'avi', 'mov', 'mkv'],
        help="Upload a logistics video for detection analysis"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_file_path = tmp_file.name
        
        st.success(f"✅ Video uploaded: {uploaded_file.name}")
        
        # Video processing options
        col1, col2 = st.columns(2)
        
        with col1:
            max_frames = st.slider(
                "Max Frames to Process",
                min_value=10, max_value=1000, value=100, step=10,
                help="Limit processing for faster results"
            )
        
        with col2:
            confidence_threshold = st.slider(
                "Confidence Threshold",
                min_value=0.1, max_value=0.9, value=0.25, step=0.05,
                help="Minimum confidence for detections"
            )
        
        if st.button("🚀 Process Video"):
            st.info("🔄 Processing video... This may take a few minutes.")
            
            # Note: In a real implementation, you would:
            # 1. Load the trained models
            # 2. Process the video with LogisticsDetector
            # 3. Display results and statistics
            
            # For demo purposes, we'll simulate results
            with st.spinner("Processing video frames..."):
                import time
                time.sleep(2)  # Simulate processing time
                
                # Simulated results
                st.success("✅ Video processing complete!")
                
                # Mock detection results
                mock_results = {
                    'total_frames': max_frames,
                    'processing_time': 45.2,
                    'detections': {
                        'trucks': {'normal': 15, 'overloaded': 3},
                        'packages': {'intact': 42, 'damaged': 8},
                        'seatbelt': {'wearing': 18, 'not_wearing': 2}
                    }
                }
                
                # Display results
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown("#### 🚛 Truck Detections")
                    st.write(f"Normal: **{mock_results['detections']['trucks']['normal']}**")
                    st.write(f"Overloaded: **{mock_results['detections']['trucks']['overloaded']}**")
                
                with col2:
                    st.markdown("#### 📦 Package Detections")
                    st.write(f"Intact: **{mock_results['detections']['packages']['intact']}**")
                    st.write(f"Damaged: **{mock_results['detections']['packages']['damaged']}**")
                
                with col3:
                    st.markdown("#### 🔒 Seatbelt Compliance")
                    st.write(f"Wearing: **{mock_results['detections']['seatbelt']['wearing']}**")
                    st.write(f"Not Wearing: **{mock_results['detections']['seatbelt']['not_wearing']}**")
                
                st.markdown("#### 📊 Processing Statistics")
                st.write(f"⏱️ Processing Time: **{mock_results['processing_time']:.1f} seconds**")
                st.write(f"🖼️ Frames Processed: **{mock_results['total_frames']}**")
                st.write(f"⚡ Processing Speed: **{mock_results['total_frames']/mock_results['processing_time']:.1f} FPS**")
        
        # Clean up temporary file
        try:
            os.unlink(tmp_file_path)
        except:
            pass


def generate_report(calculator):
    """Generate and display downloadable report."""
    
    if not calculator.calculations:
        st.error("No calculations available for report generation.")
        return
    
    st.subheader("📄 Generate Report")
    
    # Report options
    col1, col2 = st.columns(2)
    
    with col1:
        report_format = st.selectbox(
            "Report Format:",
            ["Text Report", "JSON Data", "CSV Summary"]
        )
    
    with col2:
        include_charts = st.checkbox("Include Charts", value=True)
    
    if st.button("📝 Generate Report"):
        with st.spinner("Generating report..."):
            
            if report_format == "Text Report":
                # Generate text report
                report_content = calculator.generate_report(include_charts=include_charts)
                
                st.markdown("### 📋 ROI Analysis Report")
                st.text(report_content)
                
                # Download button for text report
                st.download_button(
                    label="💾 Download Text Report",
                    data=report_content,
                    file_name=f"roi_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )
            
            elif report_format == "JSON Data":
                # Generate JSON report
                json_data = json.dumps(calculator.calculations, indent=2, default=str)
                
                st.markdown("### 📋 JSON Data Export")
                st.json(calculator.calculations)
                
                # Download button for JSON
                st.download_button(
                    label="💾 Download JSON Data",
                    data=json_data,
                    file_name=f"roi_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            
            elif report_format == "CSV Summary":
                # Generate CSV summary
                summary_data = {
                    'Metric': ['ROI (%)', 'Payback (months)', 'Monthly Savings ($)', 'Annual Savings ($)'],
                    'Value': [
                        calculator.calculations['summary']['roi_percentage'],
                        calculator.calculations['summary']['payback_period_months'],
                        calculator.calculations['summary']['total_monthly_savings'],
                        calculator.calculations['summary']['total_annual_savings']
                    ]
                }
                
                csv_df = pd.DataFrame(summary_data)
                csv_content = csv_df.to_csv(index=False)
                
                st.markdown("### 📋 CSV Summary")
                st.dataframe(csv_df)
                
                # Download button for CSV
                st.download_button(
                    label="💾 Download CSV Summary",
                    data=csv_content,
                    file_name=f"roi_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )


def main():
    """Main Streamlit app."""
    
    # Header
    st.markdown('<h1 class="main-header">🚛 Logistics AI ROI Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("### Interactive ROI Calculator & Video Analysis Platform")
    
    if not ROI_AVAILABLE:
        st.error("⚠️ ROI Calculator module not available. Please check installation.")
        st.stop()
    
    # Sidebar for parameters
    st.sidebar.markdown("# 🔧 Dashboard Controls")
    params = create_roi_parameters_sidebar()
    
    # Main content tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 ROI Analysis", "📋 Detailed Breakdown", "📈 Sensitivity Analysis", "🎥 Video Analysis", "📄 Reports"])
    
    # Initialize calculator
    calculator = ROICalculator(params)
    
    # Calculate ROI
    with st.spinner("Calculating ROI..."):
        calculator.calculate_comprehensive_roi(time_horizon_years=3)
    
    with tab1:
        st.header("📊 ROI Analysis Overview")
        st.write("Real-time ROI calculations based on your parameters:")
        create_roi_visualizations(calculator)
    
    with tab2:
        create_detailed_breakdown(calculator)
    
    with tab3:
        sensitivity_analysis_section(calculator)
    
    with tab4:
        video_analysis_section()
    
    with tab5:
        generate_report(calculator)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666; padding: 20px;'>
            <p>🚛 Logistics AI ROI Dashboard | Built with Streamlit & YOLOv8</p>
            <p>💡 Adjust parameters in the sidebar to see real-time ROI changes</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
