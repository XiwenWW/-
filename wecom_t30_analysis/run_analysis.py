#!/usr/bin/env python3
"""
WeCom T+30 Analysis - Main Runner Script

This script orchestrates the entire analysis pipeline from data generation
to visualization and reporting.
"""

import os
import sys
import subprocess
import time
from datetime import datetime

def print_banner():
    """Print project banner"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║        🚀 WeCom T+30 Customer Analysis System               ║
║                                                              ║
║     Comprehensive AI-powered customer intelligence          ║
║     for enterprise customer retention and growth            ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def run_step(step_name, script_path, description):
    """Run a single analysis step"""
    print(f"\n{'='*60}")
    print(f"🔄 Step: {step_name}")
    print(f"📝 Description: {description}")
    print(f"⚙️  Running: {script_path}")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    try:
        result = subprocess.run([sys.executable, script_path], 
                              capture_output=False, 
                              text=True,
                              cwd=os.path.dirname(os.path.abspath(__file__)))
        
        duration = time.time() - start_time
        
        if result.returncode == 0:
            print(f"✅ {step_name} completed successfully in {duration:.2f}s")
            return True
        else:
            print(f"❌ {step_name} failed with return code {result.returncode}")
            return False
            
    except Exception as e:
        duration = time.time() - start_time
        print(f"❌ {step_name} failed with error: {str(e)}")
        print(f"⏱️  Duration: {duration:.2f}s")
        return False

def check_dependencies():
    """Check if required dependencies are available"""
    print("\n🔍 Checking dependencies...")
    
    required_modules = ['json', 'csv', 'os', 'datetime', 'collections']
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            missing_modules.append(module)
            print(f"❌ {module}")
    
    if missing_modules:
        print(f"\n⚠️  Missing modules: {', '.join(missing_modules)}")
        print("Please install required dependencies")
        return False
    
    print("✅ All dependencies available")
    return True

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directory structure...")
    
    directories = [
        'data',
        'analysis', 
        'visualization',
        'reports',
        'logs'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ {directory}/")
    
    return True

def main():
    """Main execution function"""
    print_banner()
    print(f"🕒 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Pre-flight checks
    if not check_dependencies():
        print("\n❌ Dependency check failed. Exiting.")
        return 1
    
    if not create_directories():
        print("\n❌ Directory creation failed. Exiting.")
        return 1
    
    # Define analysis pipeline steps
    pipeline_steps = [
        {
            'name': 'Data Generation',
            'script': 'data/simple_data_generator.py',
            'description': 'Generate synthetic customer data for 1K, 5W, 20W AUM groups'
        },
        {
            'name': 'NLP Analysis',
            'script': 'models/nlp_sentiment_analyzer.py', 
            'description': 'Perform sentiment analysis and behavior prediction'
        },
        {
            'name': 'T+30 Analysis',
            'script': 'analysis/t30_analysis_pipeline.py',
            'description': 'Run comprehensive customer analysis pipeline'
        },
        {
            'name': 'Dashboard Generation',
            'script': 'visualization/simple_dashboard.py',
            'description': 'Generate interactive HTML dashboard'
        }
    ]
    
    # Execute pipeline
    print(f"\n🚀 Starting analysis pipeline with {len(pipeline_steps)} steps...")
    
    failed_steps = []
    total_start_time = time.time()
    
    for i, step in enumerate(pipeline_steps, 1):
        print(f"\n📊 Progress: {i}/{len(pipeline_steps)}")
        
        success = run_step(
            step['name'],
            step['script'], 
            step['description']
        )
        
        if not success:
            failed_steps.append(step['name'])
            print(f"⚠️  Continuing with remaining steps...")
    
    # Summary
    total_duration = time.time() - total_start_time
    
    print(f"\n{'='*60}")
    print(f"📊 ANALYSIS PIPELINE SUMMARY")
    print(f"{'='*60}")
    print(f"🕒 Total Duration: {total_duration:.2f}s")
    print(f"✅ Successful Steps: {len(pipeline_steps) - len(failed_steps)}/{len(pipeline_steps)}")
    
    if failed_steps:
        print(f"❌ Failed Steps: {', '.join(failed_steps)}")
    else:
        print("🎉 All steps completed successfully!")
    
    # Output locations
    print(f"\n📁 Generated Files:")
    output_files = [
        'data/customers.csv',
        'data/conversations.csv', 
        'data/customers_analyzed.json',
        'analysis/t30_analysis_results.json',
        'visualization/dashboard.html'
    ]
    
    for file_path in output_files:
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            print(f"✅ {file_path} ({size:,} bytes)")
        else:
            print(f"❌ {file_path} (not found)")
    
    # Next steps
    print(f"\n🎯 Next Steps:")
    print(f"   1. Open visualization/dashboard.html in your browser")
    print(f"   2. Review analysis/t30_analysis_results.json for detailed insights")
    print(f"   3. Run notebooks/analysis_demo.py for interactive exploration")
    print(f"   4. Check data/ directory for generated customer datasets")
    
    print(f"\n🔗 Quick Access:")
    dashboard_path = os.path.abspath('visualization/dashboard.html')
    print(f"   Dashboard: file://{dashboard_path}")
    
    print(f"\n🕒 Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return 0 if not failed_steps else 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)