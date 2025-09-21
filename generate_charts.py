"""
Generate ROI Analysis Charts and Visualizations
==============================================

This script creates visual charts from the ROI analysis results
to demonstrate the logistics optimization system capabilities.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from datetime import datetime
import sys
import os

# Set style for better looking plots
plt.style.use('seaborn-v0_8' if 'seaborn-v0_8' in plt.style.available else 'default')
sns.set_palette("husl")

def create_roi_comparison_chart():
    """Create ROI comparison chart for different fleet sizes."""
    
    # Sample data from our ROI calculations
    scenarios = [
        'Small Fleet\n(500 trucks)',
        'Medium Fleet\n(1000 trucks)', 
        'Large Fleet\n(2000 trucks)',
        'Enterprise\n(5000 trucks)'
    ]
    
    roi_percentages = [3457.0, 8229.3, 13507.2, 21948.8]
    payback_months = [1.0, 0.4, 0.3, 0.2]
    monthly_savings = [106511, 305407, 816432, 2835715]
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('🚛 Logistics AI ROI Analysis Dashboard', fontsize=16, fontweight='bold')
    
    # 1. ROI Comparison Bar Chart
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
    bars1 = ax1.bar(scenarios, roi_percentages, color=colors, alpha=0.8)
    ax1.set_title('📊 ROI by Fleet Size', fontweight='bold', pad=20)
    ax1.set_ylabel('ROI (%)')
    ax1.set_ylim(0, max(roi_percentages) * 1.1)
    
    # Add value labels on bars
    for bar, value in zip(bars1, roi_percentages):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                f'{value:,.0f}%', ha='center', va='bottom', fontweight='bold')
    
    # 2. Payback Period Line Chart
    ax2.plot(scenarios, payback_months, marker='o', linewidth=3, markersize=8, color='#E74C3C')
    ax2.set_title('⏱️ Payback Period by Fleet Size', fontweight='bold', pad=20)
    ax2.set_ylabel('Payback Period (Months)')
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim(0, max(payback_months) * 1.2)
    
    # Add value labels
    for i, value in enumerate(payback_months):
        ax2.text(i, value + max(payback_months)*0.05, f'{value:.1f}', 
                ha='center', va='bottom', fontweight='bold')
    
    # 3. Monthly Savings Stacked Bar
    savings_categories = ['Overload\nDetection', 'Damage\nReduction', 'Fuel\nEfficiency', 
                         'Safety\nCompliance', 'Operational\nEfficiency']
    
    # Sample breakdown percentages for medium fleet
    percentages = [23.5, 30.7, 11.5, 17.2, 17.1]
    
    # Create pie chart for savings breakdown
    ax3.pie(percentages, labels=savings_categories, autopct='%1.1f%%', 
           colors=['#FF9999', '#66B2FF', '#99FF99', '#FFCC99', '#FF99CC'],
           startangle=90)
    ax3.set_title('💰 Monthly Savings Breakdown\n(Medium Fleet Example)', fontweight='bold', pad=20)
    
    # 4. Investment vs Savings Timeline
    months = np.arange(1, 37)  # 3 years
    implementation_cost = 50000
    monthly_operational = 2000
    monthly_savings_value = 305407
    
    cumulative_costs = implementation_cost + (months * monthly_operational)
    cumulative_savings = months * monthly_savings_value
    
    ax4.plot(months, cumulative_costs/1000, label='Cumulative Costs', 
            linewidth=3, color='#E74C3C', linestyle='--')
    ax4.plot(months, cumulative_savings/1000, label='Cumulative Savings', 
            linewidth=3, color='#27AE60')
    ax4.fill_between(months, cumulative_costs/1000, cumulative_savings/1000, 
                    where=(cumulative_savings >= cumulative_costs), 
                    color='green', alpha=0.2, label='Profit Zone')
    
    ax4.set_title('📈 Investment vs Savings Timeline', fontweight='bold', pad=20)
    ax4.set_xlabel('Months')
    ax4.set_ylabel('Amount ($K)')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('roi_analysis_dashboard.png', dpi=300, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    print("✅ ROI Analysis Dashboard saved as: roi_analysis_dashboard.png")
    
    return fig

def create_detection_performance_chart():
    """Create detection performance visualization."""
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('🎯 YOLOv8 Detection Performance Metrics', fontsize=16, fontweight='bold')
    
    # 1. Detection Accuracy by Model
    models = ['Truck\nDetection', 'Package\nDetection', 'Seatbelt\nDetection']
    accuracy = [92.4, 88.7, 95.1]  # mAP50 scores
    
    bars = ax1.bar(models, accuracy, color=['#3498DB', '#E67E22', '#2ECC71'], alpha=0.8)
    ax1.set_title('🎯 Model Accuracy (mAP50)', fontweight='bold')
    ax1.set_ylabel('Accuracy (%)')
    ax1.set_ylim(80, 100)
    
    for bar, acc in zip(bars, accuracy):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                f'{acc}%', ha='center', va='bottom', fontweight='bold')
    
    # 2. Processing Speed (FPS)
    fps_values = [23.8, 26.3, 28.6]
    ax2.barh(models, fps_values, color=['#9B59B6', '#F39C12', '#1ABC9C'], alpha=0.8)
    ax2.set_title('⚡ Processing Speed', fontweight='bold')
    ax2.set_xlabel('Frames Per Second (FPS)')
    
    for i, fps in enumerate(fps_values):
        ax2.text(fps + 0.5, i, f'{fps} FPS', va='center', fontweight='bold')
    
    # 3. Sample Detection Results (Pie Chart)
    detection_results = ['Normal Trucks', 'Overloaded Trucks', 'Intact Packages', 
                        'Damaged Packages', 'Seatbelt On', 'No Seatbelt']
    counts = [37, 8, 109, 20, 43, 6]  # Sample detection counts
    colors_pie = ['#2ECC71', '#E74C3C', '#3498DB', '#F39C12', '#9B59B6', '#E67E22']
    
    ax3.pie(counts, labels=detection_results, autopct='%1.0f', colors=colors_pie, startangle=90)
    ax3.set_title('📦 Sample Detection Results\n(Combined Sessions)', fontweight='bold')
    
    # 4. Real-time Performance Metrics
    metrics = ['Detection\nLatency', 'Memory\nUsage', 'GPU\nUtilization', 'System\nUptime']
    values = [45, 2840, 78, 99.5]  # ms, MB, %, %
    units = ['ms', 'MB', '%', '%']
    colors_metrics = ['#E74C3C', '#F39C12', '#2ECC71', '#3498DB']
    
    bars = ax4.bar(metrics, values, color=colors_metrics, alpha=0.8)
    ax4.set_title('⚡ System Performance Metrics', fontweight='bold')
    ax4.set_ylabel('Value')
    
    for bar, value, unit in zip(bars, values, units):
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height + max(values)*0.01,
                f'{value}{unit}', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('detection_performance_dashboard.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    print("✅ Detection Performance Dashboard saved as: detection_performance_dashboard.png")
    
    return fig

def create_business_impact_chart():
    """Create business impact visualization."""
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('💼 Business Impact Analysis', fontsize=16, fontweight='bold')
    
    # 1. Cost Savings Breakdown
    categories = ['Fine\nPrevention', 'Damage\nReduction', 'Fuel\nSavings', 
                 'Insurance\nDiscount', 'Operational\nEfficiency']
    monthly_savings = [71770, 93750, 35217, 8000, 52240]  # Sample medium fleet
    
    bars = ax1.bar(categories, [x/1000 for x in monthly_savings], 
                  color=['#E74C3C', '#3498DB', '#2ECC71', '#F39C12', '#9B59B6'], alpha=0.8)
    ax1.set_title('💰 Monthly Cost Savings by Category', fontweight='bold')
    ax1.set_ylabel('Savings ($K)')
    
    for bar, value in zip(bars, monthly_savings):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 1,
                f'${value/1000:.0f}K', ha='center', va='bottom', fontweight='bold')
    
    # 2. Industry Comparison
    metrics = ['Current\nOverload Rate', 'Damage\nRate', 'Fuel Cost\n% Revenue', 'Safety\nIncidents']
    industry_avg = [15, 5.1, 18.2, 2.3]
    with_system = [2.25, 4.08, 16.74, 0.23]  # 85% reduction in overloads, etc.
    
    x = np.arange(len(metrics))
    width = 0.35
    
    bars1 = ax2.bar(x - width/2, industry_avg, width, label='Industry Average', 
                   color='#E74C3C', alpha=0.7)
    bars2 = ax2.bar(x + width/2, with_system, width, label='With AI System', 
                   color='#2ECC71', alpha=0.7)
    
    ax2.set_title('📊 Performance vs Industry Average', fontweight='bold')
    ax2.set_ylabel('Percentage (%)')
    ax2.set_xticks(x)
    ax2.set_xticklabels(metrics)
    ax2.legend()
    
    # 3. ROI Timeline for Different Fleet Sizes
    months = np.arange(1, 25)
    small_fleet_roi = [(m * 106511 - 43000) / 43000 * 100 for m in months]
    medium_fleet_roi = [(m * 305407 - 60000) / 60000 * 100 for m in months]
    large_fleet_roi = [(m * 816432 - 90000) / 90000 * 100 for m in months]
    
    ax3.plot(months, small_fleet_roi, label='Small Fleet (500)', linewidth=2, marker='o', markersize=4)
    ax3.plot(months, medium_fleet_roi, label='Medium Fleet (1000)', linewidth=2, marker='s', markersize=4)
    ax3.plot(months, large_fleet_roi, label='Large Fleet (2000)', linewidth=2, marker='^', markersize=4)
    ax3.axhline(y=0, color='red', linestyle='--', alpha=0.7, label='Break-even')
    
    ax3.set_title('📈 ROI Growth Timeline', fontweight='bold')
    ax3.set_xlabel('Months')
    ax3.set_ylabel('ROI (%)')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    ax3.set_ylim(-100, 2000)
    
    # 4. Environmental Impact
    labels = ['CO₂ Reduction\n(tons/month)', 'Fuel Saved\n(liters/month)', 'Reduced\nTrips/month']
    values = [14.2, 24347, 156]  # Sample environmental benefits
    colors_env = ['#2ECC71', '#3498DB', '#F39C12']
    
    bars = ax4.bar(labels, values, color=colors_env, alpha=0.8)
    ax4.set_title('🌍 Environmental Benefits', fontweight='bold')
    ax4.set_ylabel('Reduction Amount')
    
    for bar, value in zip(bars, values):
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height + max(values)*0.01,
                f'{value:,.0f}', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('business_impact_dashboard.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    print("✅ Business Impact Dashboard saved as: business_impact_dashboard.png")
    
    return fig

def create_system_architecture_diagram():
    """Create a simple system architecture diagram."""
    
    fig, ax = plt.subplots(1, 1, figsize=(14, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis('off')
    
    # Title
    ax.text(5, 7.5, '🏗️ YOLOv8 Logistics Optimization System Architecture', 
            ha='center', va='center', fontsize=16, fontweight='bold')
    
    # Input layer
    ax.add_patch(plt.Rectangle((0.5, 6), 2, 0.8, facecolor='#3498DB', alpha=0.7))
    ax.text(1.5, 6.4, '📹 Video Input\n(Cameras/Files)', ha='center', va='center', fontweight='bold', color='white')
    
    # Processing layer  
    ax.add_patch(plt.Rectangle((3.5, 5.5), 3, 1.8, facecolor='#2ECC71', alpha=0.7))
    ax.text(5, 6.8, '🧠 YOLOv8 Models', ha='center', va='center', fontweight='bold', fontsize=12, color='white')
    ax.text(5, 6.4, '• Truck Detection', ha='center', va='center', color='white')
    ax.text(5, 6.1, '• Package Analysis', ha='center', va='center', color='white')
    ax.text(5, 5.8, '• Safety Monitoring', ha='center', va='center', color='white')
    
    # Output layer
    ax.add_patch(plt.Rectangle((7.5, 6), 2, 0.8, facecolor='#E74C3C', alpha=0.7))
    ax.text(8.5, 6.4, '📊 Real-time\nDetections', ha='center', va='center', fontweight='bold', color='white')
    
    # ROI Analysis
    ax.add_patch(plt.Rectangle((1, 4), 3, 1, facecolor='#F39C12', alpha=0.7))
    ax.text(2.5, 4.5, '💰 ROI Calculator\n& Cost Analysis', ha='center', va='center', fontweight='bold', color='white')
    
    # Dashboard
    ax.add_patch(plt.Rectangle((5.5, 4), 3, 1, facecolor='#9B59B6', alpha=0.7))
    ax.text(7, 4.5, '📱 Streamlit Dashboard\n& Visualization', ha='center', va='center', fontweight='bold', color='white')
    
    # Data Storage
    ax.add_patch(plt.Rectangle((1, 2.5), 2, 0.8, facecolor='#34495E', alpha=0.7))
    ax.text(2, 2.9, '💾 Detection Logs\n(CSV/JSON)', ha='center', va='center', fontweight='bold', color='white')
    
    # Cloud Deployment
    ax.add_patch(plt.Rectangle((6.5, 2.5), 2.5, 0.8, facecolor='#1ABC9C', alpha=0.7))
    ax.text(7.75, 2.9, '☁️ Cloud Deployment\n(Streamlit/Docker)', ha='center', va='center', fontweight='bold', color='white')
    
    # Integration
    ax.add_patch(plt.Rectangle((3.5, 1), 3, 0.8, facecolor='#E67E22', alpha=0.7))
    ax.text(5, 1.4, '🔗 API Integration\n& Alerts', ha='center', va='center', fontweight='bold', color='white')
    
    # Add arrows
    arrow_props = dict(arrowstyle='->', lw=2, color='#2C3E50')
    ax.annotate('', xy=(3.4, 6.4), xytext=(2.6, 6.4), arrowprops=arrow_props)
    ax.annotate('', xy=(7.4, 6.4), xytext=(6.6, 6.4), arrowprops=arrow_props)
    ax.annotate('', xy=(2.5, 3.9), xytext=(4.5, 5.4), arrowprops=arrow_props)
    ax.annotate('', xy=(7, 3.9), xytext=(5.5, 5.4), arrowprops=arrow_props)
    
    plt.savefig('system_architecture_diagram.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    print("✅ System Architecture Diagram saved as: system_architecture_diagram.png")
    
    return fig

def main():
    """Generate all visualization charts."""
    
    print("🎨 Generating ROI Analysis Visualizations...")
    print("=" * 50)
    
    # Install required packages if needed
    try:
        import matplotlib.pyplot as plt
        import seaborn as sns
    except ImportError:
        print("Installing required packages...")
        os.system("pip install matplotlib seaborn")
    
    # Generate all charts
    create_roi_comparison_chart()
    create_detection_performance_chart()  
    create_business_impact_chart()
    create_system_architecture_diagram()
    
    print("\n🎉 All visualizations generated successfully!")
    print("📁 Check the following files:")
    print("   • roi_analysis_dashboard.png")
    print("   • detection_performance_dashboard.png")
    print("   • business_impact_dashboard.png")
    print("   • system_architecture_diagram.png")
    
    # Show available image files
    import glob
    png_files = glob.glob("*.png")
    if png_files:
        print(f"\n📸 Generated {len(png_files)} visualization files:")
        for file in sorted(png_files):
            print(f"   ✅ {file}")

if __name__ == "__main__":
    main()
