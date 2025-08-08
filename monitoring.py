#!/usr/bin/env python3
import argparse
import sys
import os
import signal
from ami_connection import AMIManager

# Add the path to the main file to the system
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import AMIManager class from the main file


def signal_handler(sig, frame):
 """Handle exit with Ctrl+C"""
 print("\n[5] Exiting...")
 if ami and ami.listener_running:
    ami.stop_listener()
 sys.exit(0)


def main():
    """Main function to process arguments and execute commands"""
    # Define argument parser
    parser = argparse.ArgumentParser(description='Monitor Asterisk Extensions Status')
    
    # Define command arguments
    parser.add_argument('--host', '-H', help='AMI Host (Default: From .env Or localhost)')
    parser.add_argument('--port', '-P', type=int, help='AMI Port (Default: From .env Or 5038)')
    parser.add_argument('--username', '-u', help='AMI Username (Default: From .env Or admin)')
    parser.add_argument('--password', '-p', help='AMI Password (Default: From .env)')
    parser.add_argument('--show-only', '-s', action='store_true', help='Only Show Current Status Without Monitoring')
    parser.add_argument('--refresh', '-r', type=int, default=0, help='Refresh Status Every N Seconds (0 For Live Monitoring)')
    
    # Process arguments
    args = parser.parse_args()
    
    # Create instance of AMIManager
    global ami
    ami = AMIManager()
    
    # Apply settings from command arguments
    if args.host:
        ami.host = args.host
    if args.port:
        ami.port = args.port
    if args.username:
        ami.username = args.username
    if args.password:
        ami.password = args.password
    
    # Register signal handler for clean exit
    signal.signal(signal.SIGINT, signal_handler)
    
    # Connect to AMI
    print(f"[1] Connecting To AMI At {ami.host}:{ami.port}...")
    if ami.connect():
        # Show current status of all extensions
        print("[2] Displaying Current Status Of All Extensions...")
        ami.display_extensions_status()
    
    # If only status display is requested, exit
    if args.show_only:
        print("[3] Show-Only Mode: Displaying Status Complete")
        return
    
    # If refresh interval is specified
    if args.refresh > 0:
        import time
        try:
            print(f"[3] Refresh Mode: Will Update Every {args.refresh} Seconds")
            while True:
                print(f"\n[4] Refreshing Status In {args.refresh} Seconds...")
                time.sleep(args.refresh)
                print("\033[2J\033[H") # Clear screen
                print(f"[2] Displaying Current Status Of All Extensions...")
                ami.display_extensions_status()
        except KeyboardInterrupt:
            print("\n[5] Exiting Refresh Mode...")
            return
    else:
        # Start monitoring for changes
        print("[3] Starting Live Monitoring Mode...")
        ami.start_listener()
        
        # Keep the program running
        while ami.listener_running:
            import time
            time.sleep(1)
        else:
            print("[X] Failed To Connect To Asterisk AMI")


if __name__ == "__main__":
 ami = None
 main()