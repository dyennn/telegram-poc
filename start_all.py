#!/usr/bin/env python3
"""
Start all services for the Telegram POC platform.
This script starts both the backend services and frontend development server.
"""

import os
import sys
import subprocess
import signal
import time
from pathlib import Path

class ServiceManager:
    """Manages multiple services for the Telegram POC platform."""
    
    def __init__(self):
        self.processes = []
        self.project_root = Path(__file__).parent
    
    def check_requirements(self):
        """Check if all requirements are met."""
        print("🔍 Checking requirements...")
        
        # Check if .env file exists
        env_file = self.project_root / ".env"
        if not env_file.exists():
            print("❌ .env file not found. Please create one from .env.example")
            print("   Copy .env.example to .env and configure your TELEGRAM_BOT_TOKEN")
            return False
        
        # Check if frontend dependencies are installed
        frontend_dir = self.project_root / "frontend"
        node_modules = frontend_dir / "node_modules"
        if not node_modules.exists():
            print("❌ Frontend dependencies not installed.")
            print("   Run: cd frontend && npm install")
            return False
        
        # Check if Python virtual environment is set up
        try:
            result = subprocess.run(["uv", "--version"], capture_output=True, text=True)
            if result.returncode != 0:
                print("❌ uv not found. Please install uv first:")
                print("   https://docs.astral.sh/uv/getting-started/installation/")
                return False
        except FileNotFoundError:
            print("❌ uv not found. Please install uv first:")
            print("   https://docs.astral.sh/uv/getting-started/installation/")
            return False
        
        print("✅ All requirements met!")
        return True
    
    def start_backend_services(self):
        """Start all backend services."""
        print("\n🚀 Starting backend services...")
        
        # Start webhook receiver
        print("  📡 Starting webhook receiver (port 5000)...")
        webhook_process = subprocess.Popen([
            "uv", "run", "python", "app/webhook_receiver.py"
        ], cwd=self.project_root)
        self.processes.append(("Webhook Receiver", webhook_process))
        
        # Give webhook receiver time to start
        time.sleep(2)
        
        # Start teacher tools API
        print("  👨‍🏫 Starting teacher tools API (port 5100)...")
        teacher_process = subprocess.Popen([
            "uv", "run", "python", "app/teacher_tools.py"
        ], cwd=self.project_root)
        self.processes.append(("Teacher Tools API", teacher_process))
        
        time.sleep(1)
    
    def start_frontend(self):
        """Start the frontend development server."""
        print("  🌐 Starting frontend development server (port 5173)...")
        frontend_dir = self.project_root / "frontend"
        frontend_process = subprocess.Popen(
            "npm run dev",
            cwd=frontend_dir,
            shell=True
        )
        self.processes.append(("Frontend Dev Server", frontend_process))
        
        time.sleep(2)
    
    def print_status(self):
        """Print status of all services."""
        print("\n📊 Service Status:")
        print("="*50)
        
        services = [
            ("📡 Webhook Receiver", "http://localhost:5000/health"),
            ("👨‍🏫 Teacher Tools API", "http://localhost:5100/health"),
            ("🌐 Frontend Dashboard", "http://localhost:5173"),
        ]
        
        for name, url in services:
            print(f"  {name:<25} {url}")
        
        print("\n🎯 Quick Start:")
        print("  1. Open http://localhost:5173 in your browser")
        print("  2. Login with demo credentials:")
        print("     • Teacher: teacher1 / password")
        print("     • Student: student1 / password") 
        print("     • Admin: admin / admin")
        print("  3. Configure your Telegram bot webhook (see README.md)")
        print("\n💡 To stop all services, press Ctrl+C")
        print("="*50)
    
    def cleanup(self):
        """Stop all running processes."""
        print("\n🛑 Stopping all services...")
        for name, process in self.processes:
            try:
                print(f"  Stopping {name}...")
                process.terminate()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                print(f"  Force killing {name}...")
                process.kill()
            except Exception as e:
                print(f"  Error stopping {name}: {e}")
        
        print("✅ All services stopped.")
    
    def run(self):
        """Main run method."""
        print("🔥 Telegram POC Platform - Service Manager")
        print("="*50)
        
        if not self.check_requirements():
            sys.exit(1)
        
        try:
            # Start all services
            self.start_backend_services()
            self.start_frontend()
            
            # Print status
            self.print_status()
            
            # Keep running until interrupted
            print("\n⏳ Services are running. Press Ctrl+C to stop all services.")
            
            # Wait for processes and monitor them
            while True:
                time.sleep(1)
                
                # Check if any process died
                for name, process in self.processes:
                    if process.poll() is not None:
                        print(f"⚠️  {name} has stopped unexpectedly!")
                        return
        
        except KeyboardInterrupt:
            print("\n\n⏹️  Shutdown requested by user...")
        except Exception as e:
            print(f"\n❌ Error: {e}")
        finally:
            self.cleanup()

def main():
    """Main entry point."""
    manager = ServiceManager()
    manager.run()

if __name__ == "__main__":
    main()