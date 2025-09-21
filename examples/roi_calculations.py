"""
Example ROI Calculations for Logistics Optimization
===================================================

This script demonstrates realistic ROI calculations for different business scenarios:
- Small logistics company (500 trucks)
- Medium logistics company (1,000 trucks) 
- Large logistics company (2,000 trucks)
- Enterprise logistics company (5,000+ trucks)

Run this script to see sample ROI calculations and export results.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

import json
import pandas as pd
from datetime import datetime
from roi_calculator import ROICalculator, ROIParameters


def create_business_scenarios():
    """Create realistic business scenarios for different company sizes."""
    
    scenarios = {
        "small_logistics": {
            "name": "Small Logistics Company",
            "description": "Regional delivery service with 500 trucks",
            "parameters": ROIParameters(
                monthly_trucks=500,
                average_trips_per_truck=15,
                average_distance_per_trip=40.0,
                overload_fine_amount=300.0,
                fuel_cost_per_liter=1.15,
                average_package_value=120.0,
                overload_detection_rate=92.0,
                current_overload_rate=12.0,
                damage_reduction_rate=18.0,
                fuel_savings_rate=6.0,
                insurance_discount_rate=8.0,
                system_implementation_cost=35000.0,
                monthly_operational_cost=1800.0,
                training_cost=8000.0
            )
        },
        
        "medium_logistics": {
            "name": "Medium Logistics Company", 
            "description": "Multi-state logistics operation with 1,000 trucks",
            "parameters": ROIParameters(
                monthly_trucks=1000,
                average_trips_per_truck=20,
                average_distance_per_trip=50.0,
                overload_fine_amount=500.0,
                fuel_cost_per_liter=1.20,
                average_package_value=150.0,
                overload_detection_rate=95.0,
                current_overload_rate=15.0,
                damage_reduction_rate=20.0,
                fuel_savings_rate=8.0,
                insurance_discount_rate=10.0,
                system_implementation_cost=50000.0,
                monthly_operational_cost=2000.0,
                training_cost=10000.0
            )
        },
        
        "large_logistics": {
            "name": "Large Logistics Company",
            "description": "National logistics provider with 2,000 trucks",
            "parameters": ROIParameters(
                monthly_trucks=2000,
                average_trips_per_truck=25,
                average_distance_per_trip=60.0,
                overload_fine_amount=600.0,
                fuel_cost_per_liter=1.25,
                average_package_value=175.0,
                overload_detection_rate=96.0,
                current_overload_rate=18.0,
                damage_reduction_rate=22.0,
                fuel_savings_rate=10.0,
                insurance_discount_rate=12.0,
                system_implementation_cost=75000.0,
                monthly_operational_cost=3500.0,
                training_cost=15000.0
            )
        },
        
        "enterprise_logistics": {
            "name": "Enterprise Logistics Corporation",
            "description": "International logistics corporation with 5,000+ trucks",
            "parameters": ROIParameters(
                monthly_trucks=5000,
                average_trips_per_truck=30,
                average_distance_per_trip=80.0,
                overload_fine_amount=750.0,
                fuel_cost_per_liter=1.30,
                average_package_value=200.0,
                overload_detection_rate=98.0,
                current_overload_rate=20.0,
                damage_reduction_rate=25.0,
                fuel_savings_rate=12.0,
                insurance_discount_rate=15.0,
                system_implementation_cost=150000.0,
                monthly_operational_cost=8000.0,
                training_cost=25000.0
            )
        },
        
        "budget_conscious": {
            "name": "Budget-Conscious Implementation",
            "description": "Cost-optimized implementation for price-sensitive market",
            "parameters": ROIParameters(
                monthly_trucks=750,
                average_trips_per_truck=18,
                average_distance_per_trip=45.0,
                overload_fine_amount=400.0,
                fuel_cost_per_liter=1.10,
                average_package_value=100.0,
                overload_detection_rate=90.0,
                current_overload_rate=10.0,
                damage_reduction_rate=15.0,
                fuel_savings_rate=5.0,
                insurance_discount_rate=7.0,
                system_implementation_cost=25000.0,
                monthly_operational_cost=1200.0,
                training_cost=5000.0
            )
        },
        
        "premium_service": {
            "name": "Premium Logistics Service",
            "description": "High-value cargo with premium service requirements",
            "parameters": ROIParameters(
                monthly_trucks=800,
                average_trips_per_truck=22,
                average_distance_per_trip=70.0,
                overload_fine_amount=800.0,
                fuel_cost_per_liter=1.35,
                average_package_value=300.0,
                overload_detection_rate=99.0,
                current_overload_rate=25.0,
                damage_reduction_rate=30.0,
                fuel_savings_rate=15.0,
                insurance_discount_rate=18.0,
                system_implementation_cost=80000.0,
                monthly_operational_cost=4000.0,
                training_cost=20000.0
            )
        }
    }
    
    return scenarios


def calculate_all_scenarios():
    """Calculate ROI for all business scenarios."""
    
    scenarios = create_business_scenarios()
    results = {}
    
    print("🚛 LOGISTICS OPTIMIZATION ROI ANALYSIS")
    print("=" * 80)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    for scenario_id, scenario_info in scenarios.items():
        print(f"\n📊 {scenario_info['name']}")
        print(f"   {scenario_info['description']}")
        print("-" * 60)
        
        # Initialize calculator
        calculator = ROICalculator(scenario_info['parameters'])
        
        # Calculate ROI for 3-year horizon
        roi_result = calculator.calculate_comprehensive_roi(time_horizon_years=3)
        
        # Store results
        results[scenario_id] = {
            'info': scenario_info,
            'calculations': roi_result
        }
        
        # Display key metrics
        summary = roi_result['summary']
        print(f"ROI:                    {summary['roi_percentage']:>8.1f}%")
        print(f"Payback Period:         {summary['payback_period_months']:>8.1f} months")
        print(f"Monthly Savings:        ${summary['total_monthly_savings']:>8,.0f}")
        print(f"Annual Savings:         ${summary['total_annual_savings']:>8,.0f}")
        print(f"3-Year Net Benefit:     ${summary['net_benefit']:>8,.0f}")
        
        # Break down savings by category
        print("\nSavings Breakdown:")
        categories = [
            ('Overload Detection', roi_result['overload_savings']['total_monthly_savings']),
            ('Damage Reduction', roi_result['damage_savings']['total_monthly_savings']),
            ('Fuel Efficiency', roi_result['fuel_savings']['total_monthly_savings']),
            ('Safety Compliance', roi_result['safety_savings']['total_monthly_savings']),
            ('Operational Efficiency', roi_result['operational_savings']['total_monthly_savings'])
        ]
        
        for category, amount in categories:
            percentage = (amount / summary['total_monthly_savings']) * 100
            print(f"  {category:.<22} ${amount:>6,.0f}/month ({percentage:>4.1f}%)")
    
    return results


def export_comparison_table(results):
    """Export a comparison table of all scenarios."""
    
    comparison_data = []
    
    for scenario_id, result in results.items():
        info = result['info']
        calc = result['calculations']
        
        comparison_data.append({
            'Scenario': info['name'],
            'Fleet Size': info['parameters'].monthly_trucks,
            'Implementation Cost ($)': f"{info['parameters'].system_implementation_cost:,.0f}",
            'Monthly Operational Cost ($)': f"{info['parameters'].monthly_operational_cost:,.0f}",
            'ROI (%)': f"{calc['summary']['roi_percentage']:.1f}%",
            'Payback (months)': f"{calc['summary']['payback_period_months']:.1f}",
            'Monthly Savings ($)': f"{calc['summary']['total_monthly_savings']:,.0f}",
            'Annual Savings ($)': f"{calc['summary']['total_annual_savings']:,.0f}",
            '3-Year Net Benefit ($)': f"{calc['summary']['net_benefit']:,.0f}",
            'Overloads Prevented/month': f"{calc['overload_savings']['caught_overloads']:.0f}",
            'Packages Protected/month': f"{calc['damage_savings']['damage_reduction_absolute']:.0f}",
            'Fuel Saved (L/month)': f"{calc['fuel_savings']['monthly_fuel_liters'] * (info['parameters'].fuel_savings_rate/100):,.0f}",
            'CO2 Reduction (tons/month)': f"{calc['fuel_savings']['co2_reduction_tons']:.1f}"
        })
    
    df = pd.DataFrame(comparison_data)
    return df


def generate_industry_benchmarks():
    """Generate industry benchmark data for context."""
    
    benchmarks = {
        "Industry Averages": {
            "overload_rate": "10-20%",
            "damage_rate": "3-8%",
            "fuel_efficiency_opportunity": "5-15%",
            "safety_compliance_rate": "85-95%",
            "average_fine_cost": "$300-800",
            "implementation_payback": "12-24 months"
        },
        "Technology Adoption": {
            "companies_using_ai": "23%",
            "roi_expectations": ">200%",
            "average_implementation_time": "3-6 months",
            "success_rate": "78%"
        },
        "Cost Factors": {
            "fuel_cost_percentage": "30-40% of operating costs",
            "damage_claims_annual": "$50,000-500,000",
            "overload_fines_annual": "$25,000-200,000",
            "insurance_premium_potential_savings": "8-20%"
        }
    }
    
    return benchmarks


def create_sensitivity_analysis_examples():
    """Create sensitivity analysis examples for key parameters."""
    
    base_params = ROIParameters()  # Default medium-sized company
    calculator = ROICalculator(base_params)
    
    # Parameters to analyze
    sensitivity_params = {
        'monthly_trucks': {
            'values': [500, 750, 1000, 1250, 1500, 2000, 3000, 5000],
            'description': 'Fleet size impact on ROI'
        },
        'current_overload_rate': {
            'values': [5, 10, 15, 20, 25, 30],
            'description': 'Current overload rate impact'
        },
        'overload_detection_rate': {
            'values': [80, 85, 90, 95, 98, 99],
            'description': 'System accuracy impact'
        },
        'damage_reduction_rate': {
            'values': [10, 15, 20, 25, 30, 35],
            'description': 'Damage reduction capability impact'
        },
        'fuel_savings_rate': {
            'values': [3, 5, 8, 10, 12, 15],
            'description': 'Fuel efficiency improvement impact'
        },
        'system_implementation_cost': {
            'values': [25000, 35000, 50000, 75000, 100000, 150000],
            'description': 'Implementation cost impact'
        }
    }
    
    sensitivity_results = {}
    
    print("\n\n📈 SENSITIVITY ANALYSIS EXAMPLES")
    print("=" * 80)
    
    for param_name, param_info in sensitivity_params.items():
        print(f"\n🔍 {param_info['description']}:")
        print(f"Parameter: {param_name}")
        print("-" * 40)
        
        analysis_results = calculator.sensitivity_analysis({param_name: param_info['values']})
        sensitivity_results[param_name] = analysis_results
        
        # Display results
        for value, result in analysis_results[param_name].items():
            print(f"{str(value):>8}: ROI {result['roi_percentage']:>6.1f}%, "
                  f"Payback {result['payback_months']:>5.1f} months, "
                  f"Monthly Savings ${result['monthly_savings']:>7,.0f}")
    
    return sensitivity_results


def export_results_to_files(results, comparison_df, benchmarks, sensitivity_results):
    """Export all results to various file formats."""
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # 1. JSON export with all data
    json_filename = f'roi_analysis_results_{timestamp}.json'
    export_data = {
        'generated': datetime.now().isoformat(),
        'scenarios': results,
        'benchmarks': benchmarks,
        'sensitivity_analysis': sensitivity_results
    }
    
    with open(json_filename, 'w') as f:
        json.dump(export_data, f, indent=2, default=str)
    
    print(f"\n💾 Exported comprehensive results to: {json_filename}")
    
    # 2. Excel export with multiple sheets
    excel_filename = f'roi_comparison_{timestamp}.xlsx'
    with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
        
        # Comparison sheet
        comparison_df.to_excel(writer, sheet_name='Scenario Comparison', index=False)
        
        # Individual scenario sheets
        for scenario_id, result in results.items():
            calc = result['calculations']
            
            # Create detailed breakdown for each scenario
            scenario_data = []
            
            # Summary metrics
            summary_metrics = [
                ['ROI (%)', calc['summary']['roi_percentage']],
                ['Payback Period (months)', calc['summary']['payback_period_months']],
                ['Monthly Savings ($)', calc['summary']['total_monthly_savings']],
                ['Annual Savings ($)', calc['summary']['total_annual_savings']],
                ['3-Year Net Benefit ($)', calc['summary']['net_benefit']],
                ['Break-even (months)', calc['summary']['breakeven_months']]
            ]
            
            scenario_df = pd.DataFrame(summary_metrics, columns=['Metric', 'Value'])
            scenario_df.to_excel(writer, sheet_name=f"{scenario_id[:20]}", index=False)
    
    print(f"📊 Exported Excel comparison to: {excel_filename}")
    
    # 3. CSV export of comparison table
    csv_filename = f'roi_scenarios_comparison_{timestamp}.csv'
    comparison_df.to_csv(csv_filename, index=False)
    print(f"📋 Exported CSV comparison to: {csv_filename}")
    
    return json_filename, excel_filename, csv_filename


def main():
    """Main function to run all ROI calculations and export results."""
    
    print("🚀 Starting comprehensive ROI analysis...")
    
    # Calculate all scenarios
    results = calculate_all_scenarios()
    
    # Create comparison table
    comparison_df = export_comparison_table(results)
    
    # Generate benchmarks
    benchmarks = generate_industry_benchmarks()
    
    # Sensitivity analysis examples
    sensitivity_results = create_sensitivity_analysis_examples()
    
    # Display industry benchmarks
    print("\n\n🏭 INDUSTRY BENCHMARKS")
    print("=" * 80)
    for category, data in benchmarks.items():
        print(f"\n📋 {category}:")
        for key, value in data.items():
            print(f"  {key:.<35} {value}")
    
    # Export results
    json_file, excel_file, csv_file = export_results_to_files(
        results, comparison_df, benchmarks, sensitivity_results
    )
    
    # Summary recommendations
    print("\n\n💡 KEY INSIGHTS & RECOMMENDATIONS")
    print("=" * 80)
    
    # Find best ROI scenario
    best_roi_scenario = max(results.items(), 
                           key=lambda x: x[1]['calculations']['summary']['roi_percentage'])
    
    print(f"\n🏆 Best ROI: {best_roi_scenario[1]['info']['name']}")
    print(f"   ROI: {best_roi_scenario[1]['calculations']['summary']['roi_percentage']:.1f}%")
    print(f"   Payback: {best_roi_scenario[1]['calculations']['summary']['payback_period_months']:.1f} months")
    
    # Find fastest payback
    fastest_payback = min(results.items(),
                         key=lambda x: x[1]['calculations']['summary']['payback_period_months'])
    
    print(f"\n⚡ Fastest Payback: {fastest_payback[1]['info']['name']}")
    print(f"   Payback: {fastest_payback[1]['calculations']['summary']['payback_period_months']:.1f} months")
    print(f"   ROI: {fastest_payback[1]['calculations']['summary']['roi_percentage']:.1f}%")
    
    # General recommendations
    print("\n📝 General Recommendations:")
    print("  • Larger fleets typically achieve better ROI due to economies of scale")
    print("  • Focus on overload detection for immediate cost savings")
    print("  • Implement in phases to reduce upfront costs")
    print("  • Monitor fuel savings as a key performance indicator")
    print("  • Consider premium service markets for higher value packages")
    
    print(f"\n✅ Analysis complete! Check the exported files:")
    print(f"   📄 {json_file}")
    print(f"   📊 {excel_file}")
    print(f"   📋 {csv_file}")


if __name__ == "__main__":
    main()
