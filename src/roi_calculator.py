"""
ROI Calculator for Logistics Optimization
=========================================

This module provides comprehensive ROI calculations for logistics optimization scenarios:
- Cost savings from overload detection
- Damage reduction benefits
- Safety compliance improvements
- Fuel efficiency gains
- Insurance cost reductions

Features:
- Configurable calculation parameters
- Multiple scenario modeling
- Detailed cost breakdown
- Export to various formats
- Sensitivity analysis
"""

import json
import pandas as pd
from typing import Dict, List, Optional, Tuple, Union
from datetime import datetime, timedelta
from dataclasses import dataclass
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


@dataclass
class ROIParameters:
    """Parameters for ROI calculations."""
    
    # Fleet and operation parameters
    monthly_trucks: int = 1000
    average_trips_per_truck: int = 20
    average_distance_per_trip: float = 50.0  # km
    
    # Cost parameters (in USD)
    overload_fine_amount: float = 500.0
    fuel_cost_per_liter: float = 1.20
    fuel_consumption_per_km: float = 0.35  # liters/km
    driver_hourly_wage: float = 25.0
    insurance_monthly_cost: float = 800.0
    
    # Detection and improvement rates (as percentages)
    overload_detection_rate: float = 95.0
    current_overload_rate: float = 15.0  # % of trucks currently overloaded
    damage_reduction_rate: float = 20.0
    fuel_savings_rate: float = 8.0
    insurance_discount_rate: float = 10.0
    safety_compliance_rate: float = 90.0
    
    # Package and damage costs
    average_package_value: float = 150.0
    damage_rate_current: float = 5.0  # % of packages damaged
    packages_per_truck: int = 50
    
    # Maintenance and operational improvements
    maintenance_cost_reduction: float = 12.0  # % reduction
    monthly_maintenance_cost: float = 2000.0
    route_optimization_savings: float = 5.0  # % time savings
    
    # System costs
    system_implementation_cost: float = 50000.0
    monthly_operational_cost: float = 2000.0
    training_cost: float = 10000.0


class ROICalculator:
    """
    Comprehensive ROI calculator for logistics optimization systems.
    
    Calculates returns from various improvement scenarios including:
    - Overload detection and prevention
    - Package damage reduction
    - Safety compliance improvements
    - Fuel efficiency gains
    - Operational optimizations
    """
    
    def __init__(self, parameters: Optional[ROIParameters] = None):
        """
        Initialize ROI calculator with parameters.
        
        Args:
            parameters: ROI calculation parameters. Uses defaults if None.
        """
        self.params = parameters or ROIParameters()
        self.calculations = {}
        
    def calculate_overload_savings(self) -> Dict[str, float]:
        """Calculate savings from overload detection and prevention."""
        
        # Monthly overloaded trucks without system
        monthly_overloaded = self.params.monthly_trucks * (self.params.current_overload_rate / 100)
        
        # Overload trucks caught by system
        caught_overloads = monthly_overloaded * (self.params.overload_detection_rate / 100)
        
        # Fine savings (prevented fines)
        fine_savings = caught_overloads * self.params.overload_fine_amount
        
        # Additional fuel costs from overloading (assume 15% extra fuel consumption)
        extra_fuel_per_overload = (
            self.params.average_distance_per_trip * 
            self.params.fuel_consumption_per_km * 
            0.15 *  # 15% extra consumption
            self.params.fuel_cost_per_liter
        )
        
        fuel_savings_from_overload_prevention = caught_overloads * extra_fuel_per_overload
        
        # Maintenance savings (overloaded trucks cause 25% more wear)
        maintenance_savings_overload = (
            caught_overloads * 
            (self.params.monthly_maintenance_cost / self.params.monthly_trucks) * 
            0.25
        )
        
        total_monthly_savings = fine_savings + fuel_savings_from_overload_prevention + maintenance_savings_overload
        
        return {
            'monthly_overloaded_trucks': monthly_overloaded,
            'caught_overloads': caught_overloads,
            'fine_savings': fine_savings,
            'fuel_savings_overload': fuel_savings_from_overload_prevention,
            'maintenance_savings_overload': maintenance_savings_overload,
            'total_monthly_savings': total_monthly_savings,
            'annual_savings': total_monthly_savings * 12
        }
        
    def calculate_damage_reduction_savings(self) -> Dict[str, float]:
        """Calculate savings from package damage reduction."""
        
        # Total packages per month
        monthly_packages = self.params.monthly_trucks * self.params.packages_per_truck
        
        # Current damaged packages
        current_damaged = monthly_packages * (self.params.damage_rate_current / 100)
        
        # Reduced damaged packages with system
        damage_reduction_absolute = current_damaged * (self.params.damage_reduction_rate / 100)
        
        # Cost savings from reduced damage
        damage_cost_savings = damage_reduction_absolute * self.params.average_package_value
        
        # Customer satisfaction improvements (estimated value)
        customer_retention_value = damage_reduction_absolute * self.params.average_package_value * 0.1
        
        # Insurance claim reductions
        insurance_claim_reduction = damage_reduction_absolute * self.params.average_package_value * 0.15
        
        total_monthly_savings = damage_cost_savings + customer_retention_value + insurance_claim_reduction
        
        return {
            'monthly_packages': monthly_packages,
            'current_damaged_packages': current_damaged,
            'damage_reduction_absolute': damage_reduction_absolute,
            'damage_cost_savings': damage_cost_savings,
            'customer_retention_value': customer_retention_value,
            'insurance_claim_reduction': insurance_claim_reduction,
            'total_monthly_savings': total_monthly_savings,
            'annual_savings': total_monthly_savings * 12
        }
        
    def calculate_fuel_efficiency_savings(self) -> Dict[str, float]:
        """Calculate savings from improved fuel efficiency."""
        
        # Total monthly fuel consumption
        monthly_distance = (
            self.params.monthly_trucks * 
            self.params.average_trips_per_truck * 
            self.params.average_distance_per_trip
        )
        
        monthly_fuel_liters = monthly_distance * self.params.fuel_consumption_per_km
        monthly_fuel_cost = monthly_fuel_liters * self.params.fuel_cost_per_liter
        
        # Fuel savings from optimization
        fuel_savings = monthly_fuel_cost * (self.params.fuel_savings_rate / 100)
        
        # CO2 reduction value (estimated at $25/ton CO2)
        co2_reduction_tons = (monthly_fuel_liters * (self.params.fuel_savings_rate / 100)) * 2.31 / 1000
        co2_value = co2_reduction_tons * 25
        
        total_monthly_savings = fuel_savings + co2_value
        
        return {
            'monthly_distance_km': monthly_distance,
            'monthly_fuel_liters': monthly_fuel_liters,
            'monthly_fuel_cost': monthly_fuel_cost,
            'fuel_savings': fuel_savings,
            'co2_reduction_tons': co2_reduction_tons,
            'co2_value': co2_value,
            'total_monthly_savings': total_monthly_savings,
            'annual_savings': total_monthly_savings * 12
        }
        
    def calculate_safety_compliance_savings(self) -> Dict[str, float]:
        """Calculate savings from improved safety compliance."""
        
        # Insurance premium reduction
        insurance_savings = (
            self.params.insurance_monthly_cost * 
            (self.params.insurance_discount_rate / 100)
        )
        
        # Accident cost reduction (estimated)
        # Assume current accident cost is $5000/month for fleet
        current_accident_cost = 5000
        accident_reduction_rate = self.params.safety_compliance_rate / 100 * 0.3  # 30% of compliance rate
        accident_savings = current_accident_cost * accident_reduction_rate
        
        # Regulatory compliance value
        compliance_value = 1000  # Estimated monthly value of compliance
        
        # Driver retention improvements
        driver_retention_savings = self.params.monthly_trucks * 50  # $50/truck/month
        
        total_monthly_savings = insurance_savings + accident_savings + compliance_value + driver_retention_savings
        
        return {
            'insurance_savings': insurance_savings,
            'accident_savings': accident_savings,
            'compliance_value': compliance_value,
            'driver_retention_savings': driver_retention_savings,
            'total_monthly_savings': total_monthly_savings,
            'annual_savings': total_monthly_savings * 12
        }
        
    def calculate_operational_efficiency_savings(self) -> Dict[str, float]:
        """Calculate savings from operational efficiency improvements."""
        
        # Maintenance cost reduction
        maintenance_savings = (
            self.params.monthly_maintenance_cost * 
            (self.params.maintenance_cost_reduction / 100)
        )
        
        # Route optimization savings
        total_driver_hours = (
            self.params.monthly_trucks * 
            self.params.average_trips_per_truck * 
            2  # Assume 2 hours per trip
        )
        
        time_savings = total_driver_hours * (self.params.route_optimization_savings / 100)
        cost_savings_time = time_savings * self.params.driver_hourly_wage
        
        # Administrative efficiency (estimated)
        admin_savings = 2000  # Monthly administrative cost savings
        
        total_monthly_savings = maintenance_savings + cost_savings_time + admin_savings
        
        return {
            'maintenance_savings': maintenance_savings,
            'time_savings_hours': time_savings,
            'cost_savings_time': cost_savings_time,
            'admin_savings': admin_savings,
            'total_monthly_savings': total_monthly_savings,
            'annual_savings': total_monthly_savings * 12
        }
        
    def calculate_total_costs(self) -> Dict[str, float]:
        """Calculate total system implementation and operational costs."""
        
        # One-time costs
        implementation_cost = self.params.system_implementation_cost
        training_cost = self.params.training_cost
        total_onetime_cost = implementation_cost + training_cost
        
        # Ongoing monthly costs
        monthly_operational = self.params.monthly_operational_cost
        annual_operational = monthly_operational * 12
        
        return {
            'implementation_cost': implementation_cost,
            'training_cost': training_cost,
            'total_onetime_cost': total_onetime_cost,
            'monthly_operational_cost': monthly_operational,
            'annual_operational_cost': annual_operational
        }
        
    def calculate_comprehensive_roi(self, time_horizon_years: int = 3) -> Dict[str, Union[float, Dict]]:
        """
        Calculate comprehensive ROI over specified time horizon.
        
        Args:
            time_horizon_years: Time horizon for ROI calculation
            
        Returns:
            Comprehensive ROI analysis
        """
        
        # Calculate all savings categories
        overload_savings = self.calculate_overload_savings()
        damage_savings = self.calculate_damage_reduction_savings()
        fuel_savings = self.calculate_fuel_efficiency_savings()
        safety_savings = self.calculate_safety_compliance_savings()
        operational_savings = self.calculate_operational_efficiency_savings()
        costs = self.calculate_total_costs()
        
        # Monthly and annual totals
        total_monthly_savings = (
            overload_savings['total_monthly_savings'] +
            damage_savings['total_monthly_savings'] +
            fuel_savings['total_monthly_savings'] +
            safety_savings['total_monthly_savings'] +
            operational_savings['total_monthly_savings']
        )
        
        total_annual_savings = total_monthly_savings * 12
        
        # Multi-year analysis
        total_savings_period = total_annual_savings * time_horizon_years
        total_costs_period = costs['total_onetime_cost'] + (costs['annual_operational_cost'] * time_horizon_years)
        
        # ROI calculations
        net_benefit = total_savings_period - total_costs_period
        roi_percentage = (net_benefit / total_costs_period) * 100 if total_costs_period > 0 else 0
        payback_period_months = total_costs_period / total_monthly_savings if total_monthly_savings > 0 else float('inf')
        
        # Break-even analysis
        monthly_breakeven = costs['total_onetime_cost'] / total_monthly_savings if total_monthly_savings > 0 else float('inf')
        
        # Store all calculations
        self.calculations = {
            'overload_savings': overload_savings,
            'damage_savings': damage_savings,
            'fuel_savings': fuel_savings,
            'safety_savings': safety_savings,
            'operational_savings': operational_savings,
            'costs': costs,
            'summary': {
                'total_monthly_savings': total_monthly_savings,
                'total_annual_savings': total_annual_savings,
                'total_savings_period': total_savings_period,
                'total_costs_period': total_costs_period,
                'net_benefit': net_benefit,
                'roi_percentage': roi_percentage,
                'payback_period_months': payback_period_months,
                'breakeven_months': monthly_breakeven,
                'time_horizon_years': time_horizon_years
            }
        }
        
        return self.calculations
        
    def sensitivity_analysis(self, parameter_variations: Dict[str, List[float]]) -> Dict[str, Dict[str, float]]:
        """
        Perform sensitivity analysis on key parameters.
        
        Args:
            parameter_variations: Dictionary with parameter names and variation values
                                 e.g., {'monthly_trucks': [500, 1000, 1500, 2000]}
            
        Returns:
            Sensitivity analysis results
        """
        original_params = ROIParameters(**self.params.__dict__)
        results = {}
        
        for param_name, values in parameter_variations.items():
            param_results = {}
            
            for value in values:
                # Update parameter
                setattr(self.params, param_name, value)
                
                # Recalculate ROI
                roi_result = self.calculate_comprehensive_roi()
                
                param_results[value] = {
                    'roi_percentage': roi_result['summary']['roi_percentage'],
                    'payback_months': roi_result['summary']['payback_period_months'],
                    'monthly_savings': roi_result['summary']['total_monthly_savings'],
                    'annual_savings': roi_result['summary']['total_annual_savings']
                }
                
            results[param_name] = param_results
            
            # Reset parameter
            setattr(self.params, param_name, getattr(original_params, param_name))
            
        return results
        
    def generate_report(self, include_charts: bool = True) -> str:
        """
        Generate comprehensive ROI report.
        
        Args:
            include_charts: Whether to include charts in report
            
        Returns:
            Formatted ROI report
        """
        if not self.calculations:
            self.calculate_comprehensive_roi()
            
        report = []
        report.append("=" * 80)
        report.append("LOGISTICS OPTIMIZATION ROI ANALYSIS REPORT")
        report.append("=" * 80)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Executive Summary
        summary = self.calculations['summary']
        report.append("EXECUTIVE SUMMARY")
        report.append("-" * 40)
        report.append(f"ROI:                     {summary['roi_percentage']:.1f}%")
        report.append(f"Payback Period:          {summary['payback_period_months']:.1f} months")
        report.append(f"Monthly Savings:         ${summary['total_monthly_savings']:,.2f}")
        report.append(f"Annual Savings:          ${summary['total_annual_savings']:,.2f}")
        report.append(f"Net Benefit ({summary['time_horizon_years']} years): ${summary['net_benefit']:,.2f}")
        report.append("")
        
        # Detailed Breakdown
        report.append("SAVINGS BREAKDOWN")
        report.append("-" * 40)
        
        categories = [
            ('Overload Detection', self.calculations['overload_savings']),
            ('Damage Reduction', self.calculations['damage_savings']),
            ('Fuel Efficiency', self.calculations['fuel_savings']),
            ('Safety Compliance', self.calculations['safety_savings']),
            ('Operational Efficiency', self.calculations['operational_savings'])
        ]
        
        for category_name, category_data in categories:
            monthly = category_data['total_monthly_savings']
            annual = category_data['annual_savings']
            percentage = (monthly / summary['total_monthly_savings']) * 100
            
            report.append(f"{category_name:.<25} ${monthly:>8,.0f}/month (${annual:>9,.0f}/year) [{percentage:>4.1f}%]")
            
        report.append("")
        
        # Cost Analysis
        costs = self.calculations['costs']
        report.append("COST ANALYSIS")
        report.append("-" * 40)
        report.append(f"Implementation Cost:     ${costs['implementation_cost']:,.2f}")
        report.append(f"Training Cost:           ${costs['training_cost']:,.2f}")
        report.append(f"Annual Operational:      ${costs['annual_operational_cost']:,.2f}")
        report.append(f"Total Cost ({summary['time_horizon_years']} years):     ${summary['total_costs_period']:,.2f}")
        report.append("")
        
        # Key Metrics
        report.append("KEY PERFORMANCE INDICATORS")
        report.append("-" * 40)
        
        overload = self.calculations['overload_savings']
        damage = self.calculations['damage_savings']
        
        report.append(f"Trucks Monitored/Month:  {self.params.monthly_trucks:,}")
        report.append(f"Overloads Prevented:     {overload['caught_overloads']:.0f}/month")
        report.append(f"Packages Protected:      {damage['damage_reduction_absolute']:.0f}/month")
        report.append(f"Fuel Saved:              {self.calculations['fuel_savings']['monthly_fuel_liters'] * (self.params.fuel_savings_rate/100):,.0f} L/month")
        report.append(f"CO2 Reduction:           {self.calculations['fuel_savings']['co2_reduction_tons']:.1f} tons/month")
        report.append("")
        
        # Assumptions
        report.append("KEY ASSUMPTIONS")
        report.append("-" * 40)
        report.append(f"Current Overload Rate:   {self.params.current_overload_rate}%")
        report.append(f"Detection Accuracy:      {self.params.overload_detection_rate}%")
        report.append(f"Damage Reduction:        {self.params.damage_reduction_rate}%")
        report.append(f"Fuel Savings:            {self.params.fuel_savings_rate}%")
        report.append(f"Insurance Discount:      {self.params.insurance_discount_rate}%")
        report.append("")
        
        report.append("=" * 80)
        
        return "\n".join(report)
        
    def export_to_excel(self, filename: str):
        """Export detailed calculations to Excel file."""
        
        if not self.calculations:
            self.calculate_comprehensive_roi()
            
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            
            # Summary sheet
            summary_data = {
                'Metric': [
                    'ROI (%)', 'Payback Period (months)', 'Monthly Savings ($)',
                    'Annual Savings ($)', 'Net Benefit ($)', 'Total Costs ($)'
                ],
                'Value': [
                    self.calculations['summary']['roi_percentage'],
                    self.calculations['summary']['payback_period_months'],
                    self.calculations['summary']['total_monthly_savings'],
                    self.calculations['summary']['total_annual_savings'],
                    self.calculations['summary']['net_benefit'],
                    self.calculations['summary']['total_costs_period']
                ]
            }
            
            pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
            
            # Detailed breakdown
            categories = ['overload_savings', 'damage_savings', 'fuel_savings', 'safety_savings', 'operational_savings']
            for category in categories:
                data = self.calculations[category]
                df = pd.DataFrame([data]).T
                df.columns = ['Value']
                df.to_excel(writer, sheet_name=category.replace('_', ' ').title())
                
    def create_visualizations(self, save_path: Optional[str] = None):
        """Create ROI visualization charts."""
        
        if not self.calculations:
            self.calculate_comprehensive_roi()
            
        # Set up the plotting style
        plt.style.use('default')
        sns.set_palette("husl")
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Logistics Optimization ROI Analysis', fontsize=16, fontweight='bold')
        
        # 1. Savings Breakdown Pie Chart
        categories = ['Overload Detection', 'Damage Reduction', 'Fuel Efficiency', 
                     'Safety Compliance', 'Operational Efficiency']
        values = [
            self.calculations['overload_savings']['total_monthly_savings'],
            self.calculations['damage_savings']['total_monthly_savings'],
            self.calculations['fuel_savings']['total_monthly_savings'],
            self.calculations['safety_savings']['total_monthly_savings'],
            self.calculations['operational_savings']['total_monthly_savings']
        ]
        
        axes[0, 0].pie(values, labels=categories, autopct='%1.1f%%', startangle=90)
        axes[0, 0].set_title('Monthly Savings Breakdown')
        
        # 2. Cost vs Savings Bar Chart
        months = list(range(1, 37))  # 3 years
        cumulative_costs = [self.calculations['costs']['total_onetime_cost'] + 
                          (month * self.calculations['costs']['monthly_operational_cost']) 
                          for month in months]
        cumulative_savings = [month * self.calculations['summary']['total_monthly_savings'] 
                            for month in months]
        
        axes[0, 1].plot(months, cumulative_costs, label='Cumulative Costs', linewidth=2)
        axes[0, 1].plot(months, cumulative_savings, label='Cumulative Savings', linewidth=2)
        axes[0, 1].set_xlabel('Months')
        axes[0, 1].set_ylabel('Amount ($)')
        axes[0, 1].set_title('Cumulative Costs vs Savings')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
        
        # 3. Monthly ROI Progression
        monthly_roi = [(month * self.calculations['summary']['total_monthly_savings'] - 
                       cumulative_costs[month-1]) / cumulative_costs[month-1] * 100 
                      for month in months]
        
        axes[1, 0].plot(months, monthly_roi, linewidth=2, color='green')
        axes[1, 0].axhline(y=0, color='red', linestyle='--', alpha=0.7)
        axes[1, 0].set_xlabel('Months')
        axes[1, 0].set_ylabel('ROI (%)')
        axes[1, 0].set_title('ROI Progression Over Time')
        axes[1, 0].grid(True, alpha=0.3)
        
        # 4. Key Metrics Dashboard
        axes[1, 1].axis('off')
        metrics_text = f"""
        KEY METRICS
        
        ROI: {self.calculations['summary']['roi_percentage']:.1f}%
        Payback: {self.calculations['summary']['payback_period_months']:.1f} months
        
        Monthly Savings: ${self.calculations['summary']['total_monthly_savings']:,.0f}
        Annual Savings: ${self.calculations['summary']['total_annual_savings']:,.0f}
        
        Trucks Monitored: {self.params.monthly_trucks:,}/month
        Overloads Prevented: {self.calculations['overload_savings']['caught_overloads']:.0f}/month
        Packages Protected: {self.calculations['damage_savings']['damage_reduction_absolute']:.0f}/month
        """
        
        axes[1, 1].text(0.1, 0.9, metrics_text, fontsize=12, verticalalignment='top',
                       bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.7))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Chart saved to: {save_path}")
            
        plt.show()


def create_sample_scenarios():
    """Create sample ROI scenarios for different fleet sizes."""
    
    scenarios = {
        'Small Fleet (500 trucks)': ROIParameters(
            monthly_trucks=500,
            system_implementation_cost=30000,
            monthly_operational_cost=1500
        ),
        'Medium Fleet (1000 trucks)': ROIParameters(
            monthly_trucks=1000,
            system_implementation_cost=50000,
            monthly_operational_cost=2000
        ),
        'Large Fleet (2000 trucks)': ROIParameters(
            monthly_trucks=2000,
            system_implementation_cost=75000,
            monthly_operational_cost=3000
        ),
        'Enterprise Fleet (5000 trucks)': ROIParameters(
            monthly_trucks=5000,
            system_implementation_cost=120000,
            monthly_operational_cost=5000
        )
    }
    
    results = {}
    
    print("🚛 LOGISTICS OPTIMIZATION ROI SCENARIOS")
    print("=" * 80)
    
    for scenario_name, params in scenarios.items():
        calculator = ROICalculator(params)
        roi_result = calculator.calculate_comprehensive_roi()
        
        results[scenario_name] = roi_result
        
        print(f"\\n📊 {scenario_name}")
        print("-" * 50)
        print(f"ROI:              {roi_result['summary']['roi_percentage']:.1f}%")
        print(f"Payback:          {roi_result['summary']['payback_period_months']:.1f} months")
        print(f"Monthly Savings:  ${roi_result['summary']['total_monthly_savings']:,.0f}")
        print(f"Annual Savings:   ${roi_result['summary']['total_annual_savings']:,.0f}")
        
    return results


def main():
    """Example usage of ROI Calculator."""
    print("💰 ROI Calculator for Logistics Optimization")
    print("=" * 60)
    
    # Create default calculator
    calculator = ROICalculator()
    
    # Calculate comprehensive ROI
    results = calculator.calculate_comprehensive_roi(time_horizon_years=3)
    
    # Generate report
    report = calculator.generate_report()
    print(report)
    
    # Create visualizations
    calculator.create_visualizations()
    
    # Sensitivity analysis
    sensitivity_params = {
        'monthly_trucks': [500, 1000, 1500, 2000],
        'overload_detection_rate': [80, 85, 90, 95],
        'damage_reduction_rate': [10, 15, 20, 25]
    }
    
    sensitivity_results = calculator.sensitivity_analysis(sensitivity_params)
    print("\\n📈 SENSITIVITY ANALYSIS")
    print("-" * 40)
    
    for param, results in sensitivity_results.items():
        print(f"\\n{param}:")
        for value, result in results.items():
            print(f"  {value}: ROI {result['roi_percentage']:.1f}%, "
                  f"Payback {result['payback_months']:.1f} months")


if __name__ == "__main__":
    main()
