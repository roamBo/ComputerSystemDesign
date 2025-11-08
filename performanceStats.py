# -*- coding: utf-8 -*-
import os
import re
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from datetime import datetime

# Set style for plots
plt.style.use('default')
sns.set_palette("husl")

def parse_stats_file(file_path):
    """Parse gem5 stats.txt file and extract key performance metrics"""
    stats = {}
    try:
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    # Match key-value pairs (key, value, optional unit)
                    parts = line.split()
                    if len(parts) >= 2:
                        key = parts[0]
                        try:
                            value = float(parts[1])
                            stats[key] = value
                        except ValueError:
                            # Skip if value is not a number
                            continue
        return stats
    except Exception as e:
        print(f"Error parsing {file_path}: {e}")
        return None

def extract_performance_metrics(stats_dict, config_name):
    """Extract and calculate key performance metrics from stats data"""
    if not stats_dict:
        return None
    
    metrics = {
        'config_name': config_name,
        'cpu_type': 'timing' if 'timing' in config_name else 'minor',
        'frequency': extract_frequency(config_name)
    }
    
    # Basic simulation metrics
    metrics['sim_seconds'] = stats_dict.get('sim_seconds', 0)
    metrics['sim_insts'] = stats_dict.get('sim_insts', 0)
    metrics['host_seconds'] = stats_dict.get('host_seconds', 0)
    metrics['sim_ticks'] = stats_dict.get('sim_ticks', 0)
    
    # Calculate performance metrics
    if metrics['sim_seconds'] > 0:
        metrics['mips'] = metrics['sim_insts'] / metrics['sim_seconds'] / 1e6  # Million instructions per second
        metrics['ips'] = metrics['sim_insts'] / metrics['sim_seconds']  # Instructions per second
    else:
        metrics['mips'] = 0
        metrics['ips'] = 0
    
    # Calculate CPI (Cycles per Instruction)
    if metrics['sim_insts'] > 0:
        # Try different possible cycle counters
        cycles = (stats_dict.get('system.cpu.numCycles', 0) or 
                 stats_dict.get('system.cpu.num_cycles', 0) or
                 stats_dict.get('sim_cycles', 0) or
                 metrics['sim_ticks'])  # Fallback to sim_ticks
        
        metrics['cpi'] = cycles / metrics['sim_insts']
    else:
        metrics['cpi'] = 0
    
    # Cache statistics (if available)
    metrics['dcache_hit_rate'] = calculate_hit_rate(stats_dict, 'dcache')
    metrics['icache_hit_rate'] = calculate_hit_rate(stats_dict, 'icache')
    metrics['l2_hit_rate'] = calculate_hit_rate(stats_dict, 'l2')
    
    # Branch prediction (if available)
    metrics['branch_accuracy'] = calculate_branch_accuracy(stats_dict)
    
    return metrics

def extract_frequency(config_name):
    """Extract frequency from configuration name"""
    if '1G' in config_name:
        return 1
    elif '2G' in config_name:
        return 2
    elif '4G' in config_name:
        return 4
    return 0

def calculate_hit_rate(stats_dict, cache_level):
    """Calculate cache hit rate for given cache level"""
    hits = stats_dict.get(f'system.cpu.{cache_level}.hits', 0)
    misses = stats_dict.get(f'system.cpu.{cache_level}.misses', 0)
    accesses = hits + misses
    
    if accesses > 0:
        return hits / accesses * 100  # Percentage
    return 0

def calculate_branch_accuracy(stats_dict):
    """Calculate branch prediction accuracy"""
    correct = stats_dict.get('system.cpu.branchPred.condPredicted', 0)
    incorrect = stats_dict.get('system.cpu.branchPred.condIncorrect', 0)
    total = correct + incorrect
    
    if total > 0:
        return correct / total * 100  # Percentage
    return 0

def load_all_stats(results_dir='gem5_results'):
    """Load and parse all stats files in the results directory"""
    data = []
    
    if not os.path.exists(results_dir):
        print(f"Error: Results directory '{results_dir}' not found")
        return pd.DataFrame()
    
    # Find all stats files
    stats_files = [f for f in os.listdir(results_dir) if f.startswith('stats_') and f.endswith('.txt')]
    
    if not stats_files:
        print("No stats files found in the results directory")
        return pd.DataFrame()
    
    print(f"Found {len(stats_files)} stats files:")
    
    for stats_file in stats_files:
        config_name = stats_file.replace('stats_', '').replace('.txt', '')
        file_path = os.path.join(results_dir, stats_file)
        
        print(f"  - Processing: {stats_file}")
        
        # Parse stats file
        stats_data = parse_stats_file(file_path)
        
        if stats_data:
            # Extract performance metrics
            metrics = extract_performance_metrics(stats_data, config_name)
            if metrics:
                data.append(metrics)
                print(f"    ✓ Successfully extracted metrics")
            else:
                print(f"    ✗ Failed to extract metrics")
        else:
            print(f"    ✗ Failed to parse file")
    
    return pd.DataFrame(data)

def create_comparison_plots(df, output_dir='performance_plots'):
    """Create comprehensive comparison plots"""
    if df.empty:
        print("No data available for plotting")
        return
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Set up the plotting style
    plt.rcParams['figure.figsize'] = (12, 8)
    plt.rcParams['font.size'] = 10
    
    # 1. Performance Comparison (MIPS)
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    fig.suptitle('Gem5 Matrix Multiplication Performance Analysis (224×224 Matrix)', fontsize=16, fontweight='bold')
    
    # Plot 1: MIPS Comparison
    ax1 = axes[0, 0]
    colors = ['skyblue' if 'timing' in name else 'lightcoral' for name in df['config_name']]
    bars = ax1.bar(range(len(df)), df['mips'], color=colors, alpha=0.8)
    ax1.set_xlabel('Configuration')
    ax1.set_ylabel('Performance (MIPS)')
    ax1.set_title('Performance Comparison (MIPS)')
    ax1.set_xticks(range(len(df)))
    ax1.set_xticklabels([name.replace('stats_', '').replace('Grun', '') for name in df['config_name']], rotation=45)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                f'{height:.1f}', ha='center', va='bottom', fontsize=9)
    
    # Plot 2: Simulation Time Comparison
    ax2 = axes[0, 1]
    for cpu_type in df['cpu_type'].unique():
        subset = df[df['cpu_type'] == cpu_type]
        ax2.plot(subset['frequency'], subset['sim_seconds'], 
                marker='o', linewidth=2, label=f'{cpu_type} CPU', markersize=8)
    ax2.set_xlabel('Frequency (GHz)')
    ax2.set_ylabel('Simulation Time (seconds)')
    ax2.set_title('Simulation Time vs Frequency')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # Plot 3: CPI Comparison
    ax3 = axes[0, 2]
    bar_width = 0.35
    x = np.arange(len(df['frequency'].unique()))
    
    timing_data = df[df['cpu_type'] == 'timing']['cpi']
    minor_data = df[df['cpu_type'] == 'minor']['cpi']
    
    ax3.bar(x - bar_width/2, timing_data, bar_width, label='TimingSimple', alpha=0.8)
    ax3.bar(x + bar_width/2, minor_data, bar_width, label='Minor', alpha=0.8)
    ax3.set_xlabel('Frequency (GHz)')
    ax3.set_ylabel('CPI (Cycles per Instruction)')
    ax3.set_title('CPI Comparison')
    ax3.set_xticks(x)
    ax3.set_xticklabels(['1', '2', '4'])
    ax3.legend()
    
    # Plot 4: Host Time vs Simulation Time
    ax4 = axes[1, 0]
    ax4.scatter(df['sim_seconds'], df['host_seconds'], s=100, alpha=0.7)
    for i, row in df.iterrows():
        ax4.annotate(row['config_name'].replace('stats_', '').replace('Grun', ''), 
                    (row['sim_seconds'], row['host_seconds']), 
                    xytext=(5, 5), textcoords='offset points', fontsize=8)
    ax4.set_xlabel('Simulation Time (seconds)')
    ax4.set_ylabel('Host Time (seconds)')
    ax4.set_title('Host Time vs Simulation Time')
    ax4.grid(True, alpha=0.3)
    
    # Plot 5: Instruction Throughput
    ax5 = axes[1, 1]
    x_pos = np.arange(len(df))
    throughput = df['sim_insts'] / df['host_seconds']  # Instructions per host second
    bars = ax5.bar(x_pos, throughput / 1e6, color=colors, alpha=0.8)
    ax5.set_xlabel('Configuration')
    ax5.set_ylabel('Throughput (Million Instructions/Host Second)')
    ax5.set_title('Instruction Throughput Comparison')
    ax5.set_xticks(x_pos)
    ax5.set_xticklabels([f"{row['cpu_type']}\n{row['frequency']}GHz" 
                        for i, row in df.iterrows()], rotation=0)
    
    # Plot 6: Performance vs Frequency Trend
    ax6 = axes[1, 2]
    for cpu_type in df['cpu_type'].unique():
        subset = df[df['cpu_type'] == cpu_type]
        ax6.plot(subset['frequency'], subset['mips'], 
                marker='s', linewidth=3, label=f'{cpu_type} CPU', markersize=10)
    ax6.set_xlabel('Frequency (GHz)')
    ax6.set_ylabel('Performance (MIPS)')
    ax6.set_title('Performance Scaling with Frequency')
    ax6.legend()
    ax6.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'performance_comparison.png'), dpi=300, bbox_inches='tight')
    plt.show()
    
    # Create detailed performance table
    create_detailed_table(df, output_dir)
    
    # Create individual trend charts
    create_individual_charts(df, output_dir)

def create_detailed_table(df, output_dir):
    """Create a detailed performance comparison table"""
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.axis('tight')
    ax.axis('off')
    
    # Prepare table data
    table_data = df[['config_name', 'sim_seconds', 'host_seconds', 'mips', 'cpi', 'sim_insts']].copy()
    table_data['config_name'] = table_data['config_name'].str.replace('stats_', '').str.replace('Grun', '')
    table_data['sim_seconds'] = table_data['sim_seconds'].round(3)
    table_data['host_seconds'] = table_data['host_seconds'].round(1)
    table_data['mips'] = table_data['mips'].round(1)
    table_data['cpi'] = table_data['cpi'].round(2)
    table_data['sim_insts'] = (table_data['sim_insts'] / 1e6).round(1)  # Convert to millions
    
    table_data.columns = ['Configuration', 'Sim Time (s)', 'Host Time (s)', 'MIPS', 'CPI', 'Instructions (M)']
    
    # Create table
    table = ax.table(cellText=table_data.values,
                    colLabels=table_data.columns,
                    cellLoc='center',
                    loc='center',
                    bbox=[0.1, 0.1, 0.9, 0.8])
    
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.5)
    
    ax.set_title('Detailed Performance Comparison', fontsize=14, fontweight='bold', pad=20)
    
    plt.savefig(os.path.join(output_dir, 'performance_table.png'), dpi=300, bbox_inches='tight')
    plt.show()

def create_individual_charts(df, output_dir):
    """Create individual detailed charts"""
    # Chart 1: Performance vs Frequency
    plt.figure(figsize=(10, 6))
    for cpu_type in df['cpu_type'].unique():
        subset = df[df['cpu_type'] == cpu_type]
        # 修复：删除重复的 linewidth 参数
        plt.plot(subset['frequency'], subset['mips'], 
                marker='o', markersize=10, 
                label=f'{cpu_type} CPU', linewidth=2.5)
    
    plt.xlabel('Frequency (GHz)', fontsize=12)
    plt.ylabel('Performance (MIPS)', fontsize=12)
    plt.title('Performance Scaling with CPU Frequency', fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.savefig(os.path.join(output_dir, 'frequency_scaling.png'), dpi=300, bbox_inches='tight')
    plt.show()
    
    # Chart 2: CPI Comparison
    plt.figure(figsize=(10, 6))
    x_pos = np.arange(len(df))
    colors = ['#3498db' if 'timing' in name else '#e74c3c' for name in df['config_name']]
    
    plt.bar(x_pos, df['cpi'], color=colors, alpha=0.8)
    plt.xlabel('Configuration', fontsize=12)
    plt.ylabel('CPI (Cycles per Instruction)', fontsize=12)
    plt.title('CPI Comparison Across Configurations', fontsize=14, fontweight='bold')
    plt.xticks(x_pos, [name.replace('stats_', '').replace('Grun', '') for name in df['config_name']], 
               rotation=45)
    plt.grid(True, alpha=0.3, axis='y')
    
    # Add value labels
    for i, v in enumerate(df['cpi']):
        plt.text(i, v + 0.01, f'{v:.2f}', ha='center', va='bottom', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'cpi_comparison.png'), dpi=300, bbox_inches='tight')
    plt.show()

def generate_performance_report(df, output_dir='performance_plots'):
    """Generate a comprehensive performance report"""
    if df.empty:
        print("No data available for report generation")
        return
    
    report_file = os.path.join(output_dir, 'performance_report.txt')
    
    with open(report_file, 'w') as f:
        f.write("=" * 70 + "\n")
        f.write("           GEM5 MATRIX MULTIPLICATION PERFORMANCE REPORT\n")
        f.write("=" * 70 + "\n\n")
        
        f.write(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Matrix size: 224×224\n")
        f.write(f"Total configurations analyzed: {len(df)}\n\n")
        
        f.write("PERFORMANCE RANKING (by MIPS - higher is better):\n")
        f.write("-" * 50 + "\n")
        
        ranked_df = df.sort_values('mips', ascending=False)
        for i, (idx, row) in enumerate(ranked_df.iterrows(), 1):
            f.write(f"{i:2d}. {row['config_name']:20} | MIPS: {row['mips']:6.1f} | "
                   f"CPI: {row['cpi']:5.2f} | Sim Time: {row['sim_seconds']:7.3f}s\n")
        
        f.write("\n")
        
        # Best performing configuration
        best_config = df.loc[df['mips'].idxmax()]
        fastest_config = df.loc[df['sim_seconds'].idxmin()]
        most_efficient = df.loc[df['cpi'].idxmin()]
        
        f.write("KEY FINDINGS:\n")
        f.write("-" * 50 + "\n")
        f.write(f"Highest Performance: {best_config['config_name']} ({best_config['mips']:.1f} MIPS)\n")
        f.write(f"Fastest Simulation: {fastest_config['config_name']} ({fastest_config['sim_seconds']:.3f} seconds)\n")
        f.write(f"Most Efficient (Lowest CPI): {most_efficient['config_name']} (CPI: {most_efficient['cpi']:.2f})\n\n")
        
        # Performance improvement analysis
        timing_configs = df[df['cpu_type'] == 'timing']
        minor_configs = df[df['cpu_type'] == 'minor']
        
        if len(timing_configs) >= 2:
            timing_improvement = (timing_configs['mips'].max() / timing_configs['mips'].min() - 1) * 100
            f.write(f"TimingSimple CPU performance range: {timing_improvement:.1f}% improvement from lowest to highest frequency\n")
        
        if len(minor_configs) >= 2:
            minor_improvement = (minor_configs['mips'].max() / minor_configs['mips'].min() - 1) * 100
            f.write(f"Minor CPU performance range: {minor_improvement:.1f}% improvement from lowest to highest frequency\n")
        
        f.write("\nDETAILED METRICS:\n")
        f.write("-" * 50 + "\n")
        for _, row in df.iterrows():
            f.write(f"\n{row['config_name']}:\n")
            f.write(f"  Instructions: {row['sim_insts']:,.0f}\n")
            f.write(f"  Simulation time: {row['sim_seconds']:.3f} seconds\n")
            f.write(f"  Host time: {row['host_seconds']:.1f} seconds\n")
            f.write(f"  Performance: {row['mips']:.1f} MIPS\n")
            f.write(f"  CPI: {row['cpi']:.2f} cycles/instruction\n")
    
    print(f"Performance report saved to: {report_file}")

def main():
    """Main function to run the performance analysis"""
    print("=" * 70)
    print("          GEM5 MATRIX MULTIPLICATION PERFORMANCE ANALYSIS")
    print("=" * 70)
    print(f"Analysis started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Load and parse all stats files
    df = load_all_stats('gem5_results')
    
    if df.empty:
        print("No data found. Please check if gem5_results directory exists and contains stats files.")
        return
    
    print(f"\nSuccessfully loaded data for {len(df)} configurations")
    print("\nConfiguration summary:")
    for _, row in df.iterrows():
        print(f"  - {row['config_name']}: {row['mips']:.1f} MIPS, CPI: {row['cpi']:.2f}")
    
    # Create output directory for plots
    output_dir = 'performance_plots'
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate plots and reports
    print("\nGenerating performance plots...")
    create_comparison_plots(df, output_dir)
    
    print("Generating performance report...")
    generate_performance_report(df, output_dir)
    
    # Save data to CSV for further analysis
    csv_file = os.path.join(output_dir, 'performance_data.csv')
    df.to_csv(csv_file, index=False)
    print(f"Raw data saved to: {csv_file}")
    
    print(f"\nAnalysis completed successfully!")
    print(f"All results saved to: {output_dir}/")
    print(f"Analysis finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

if __name__ == "__main__":
    main()
