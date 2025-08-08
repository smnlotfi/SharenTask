import os
import socket
from dotenv import load_dotenv
import threading
import time
import datetime


class AMIManager:

    def __init__(self):

        # Step 1: Load Environment Variables From .env File
        load_dotenv() 
        # Step 2: Set Ami Connection Parameters From Environment
        self.host = os.getenv('AMI_HOST', 'localhost')
        self.port = int(os.getenv('AMI_PORT', '5038'))
        self.username = os.getenv('AMI_USERNAME', 'admin')
        self.password = os.getenv('AMI_PASSWORD', '')
        self.socket = None
        self.connected = False
        self.logged_in = False
        self.extensions_status = {}
        self.action_id_counter = 0
        self.running = False
        self.responses = {}
        self.events = []
        self.listener_socket = None
        self.listener_thread = None
        self.listener_running = False
 
        # Step 3: Initialize Connection Object
        self.connection = None
        self.is_connected = False
        
    def connect(self):
        try: 
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(10)
            self.socket.connect((self.host, self.port))
            
            welcome = self.socket.recv(1024).decode('utf-8', errors='ignore')
            
            self.connected = True
            
            # Login to AMI
            login_cmd = f"Action: Login\r\nUsername: {self.username}\r\nSecret: {self.password}\r\n\r\n"
            self.socket.send(login_cmd.encode())
            
            response = self.socket.recv(1024).decode('utf-8', errors='ignore')
            if "Success" in response:
                self.logged_in = True
                print("Successfully Logged In To AMI")
                return True
            else:
                print("Login Failed:", response)
                return False
        
        except socket.timeout:
            print("Connection Timeout")
            return False
        except Exception as e:
            print(f"Connection Error: {str(e)}")
            return False
        
    def get_extensions(self):
        if not self.logged_in:
            print("Not Logged In To AMI")
            return False
        
        try:
            # Send SIPPeers action to get extension information
            action_cmd = "Action: SIPPeers\r\n\r\n"
            self.socket.send(action_cmd.encode())

            # Receive and print the response
            response = ""
            while True:
                chunk = self.socket.recv(4096).decode('utf-8', errors='ignore')
                if not chunk:
                    break
                response += chunk
                if "Event: PeerlistComplete" in response:
                    break
            
            response = response.split("\r\n\r\n")
            result = []
            for res in response:
                if "Event: PeerEntry" in res:
                    result.append(res)
            
            return result
        
        except Exception as e:
            print(f"Error Getting Extensions: {str(e)}")
            return False
    
    def parse_peer_data(self, peer_entries):
        """
        Parse the peer entries and extract status and other important data
        """
        if not peer_entries:
            print("No peer entries to parse")
            return []
        
        parsed_peers = []
        
        for entry in peer_entries:
            peer_data = {}
            lines = entry.split('\r\n')
            
            for line in lines:
                if ': ' in line:
                    key, value = line.split(': ', 1)
                    peer_data[key] = value
            
            # Extract important fields
            peer_info = {
                'objectname': peer_data.get('ObjectName', 'Unknown'),
                'status': peer_data.get('Status', 'Unknown'),
                'ipaddress': peer_data.get('IPaddress', 'Unknown'),
                'port': peer_data.get('Port', 'Unknown'),
                'chantype': peer_data.get('ChanObjectType', 'Unknown'),
                'dynamic': peer_data.get('Dynamic', 'Unknown'),
                'forcerport': peer_data.get('ForceRport', 'Unknown'),
                'acl': peer_data.get('ACL', 'Unknown'),
                'comedia': peer_data.get('Comedia', 'Unknown'),
                'description': peer_data.get('Description', 'Unknown'),
                'realtimedevice': peer_data.get('RealtimeDevice', 'Unknown'),
            }
            
            parsed_peers.append(peer_info)
        
        return parsed_peers
    
    def display_extensions_status(self):
        """
        Get and display the status of all extensions with detailed information
        """
        if not self.logged_in:
            print("Not Logged In To AMI")
            return False
        
        try:
            print("\n=== SIP Peers Status ===\n")
            
            # Get raw peer entries
            peer_entries = self.get_extensions()
            
            if not peer_entries:
                print("No peers found or error occurred")
                return False
            
            # Parse the peer entries
            peers = self.parse_peer_data(peer_entries)
            
            # Display the parsed data in a formatted way
            print(f"Found {len(peers)} SIP peers:\n")
            
            # Print header
            print(f"{'Extension':<15} {'Status':<25} {'IP Address':<15} {'Port':<8} {'Type':<10} {'Dynamic':<8}")
            print("-" * 80)
            
            # Print each peer's data
            for peer in peers:
                status = peer['status']
                # Add color coding for status (will work in terminals that support ANSI colors)
                status_color = ""
                reset_color = "\033[0m"
                
                if "OK" in status:
                    status_color = "\033[32m"  # Green
                elif "UNREACHABLE" in status:
                    status_color = "\033[31m"  # Red
                elif "LAGGED" in status:
                    status_color = "\033[33m"  # Yellow
                
                print(f"{peer['objectname']:<15} {status_color}{status:<25}{reset_color} {peer['ipaddress']:<15} {peer['port']:<8} {peer['chantype']:<10} {peer['dynamic']:<8}")
            return peers
            
        except Exception as e:
            print(f"Error Displaying Extensions Status: {str(e)}")
            return False


    def start_listener(self, log_file=None):
        """
        Start a listener thread that monitors extension status changes
        and logs them to console or a file
        """
        if self.listener_running:
            print("Listener is already running")
            return False
        
        if not self.logged_in:
            print("Not Logged In To AMI")
            return False
        
        try:
            # Create a new socket for the listener to avoid conflicts with other operations
            self.listener_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.listener_socket.settimeout(10)
            self.listener_socket.connect((self.host, self.port))
            
            # Login to AMI with the listener socket
            login_cmd = f"Action: Login\r\nUsername: {self.username}\r\nSecret: {self.password}\r\n\r\n"
            self.listener_socket.send(login_cmd.encode())
            
            response = self.listener_socket.recv(1024).decode('utf-8', errors='ignore')
            if "Success" not in response:
                print("Listener Login Failed:", response)
                return False
            
            # Get current status of all extensions to initialize our state
            peer_entries = self.get_extensions()
            peers = self.parse_peer_data(peer_entries)
            
            # Store current status
            for peer in peers:
                self.extensions_status[peer['objectname']] = peer['status']
            
            # Start the listener thread
            self.listener_running = True
            self.listener_thread = threading.Thread(target=self._listener_thread, args=(log_file,))
            self.listener_thread.daemon = True
            self.listener_thread.start()
            
            print("Extension status listener started")
            return True
        
        except Exception as e:
            print(f"Error Starting Listener: {str(e)}")
            return False

    def _listener_thread(self, log_file=None):
        """
        Thread function that listens for PeerStatus events
        """
        try:
            # Enable events for the listener socket
            events_cmd = "Action: Events\r\nEventMask: on\r\n\r\n"
            self.listener_socket.send(events_cmd.encode())
            
            # Open log file if specified
            log_file_handle = None
            if log_file:
                log_file_handle = open(log_file, 'a')
            
            print("Listening for extension status changes... (Press Ctrl+C to stop)")
            
            buffer = ""
            while self.listener_running:
                try:
                    chunk = self.listener_socket.recv(4096).decode('utf-8', errors='ignore')
                    if not chunk:
                        time.sleep(0.1)
                        continue
                    
                    buffer += chunk
                    
                    # Process complete events in the buffer
                    events = buffer.split("\r\n\r\n")
                    buffer = events.pop() # Keep the last incomplete part in the buffer
                    
                    for event in events:
                        if "Event: PeerStatus" in event:
                            # Parse the event
                            event_data = {}
                            for line in event.split("\r\n"):
                                if ': ' in line:
                                    key, value = line.split(': ', 1)
                                    event_data[key] = value
                            
                            peer = event_data.get('Peer', '')
                            status = event_data.get('PeerStatus', '')
                            
                            # Extract extension number from peer string (e.g., "SIP/1001" -> "1001")
                            extension = peer.split('/')[-1] if '/' in peer else peer
                            
                            # Check if status has changed
                            old_status = self.extensions_status.get(extension, 'Unknown')
                            if status != old_status:
                                # Update stored status
                                self.extensions_status[extension] = status
                                
                                # Create log message
                                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                log_message = f"[{timestamp}] Extension {extension} status changed from {old_status} to {status}"
                                
                                # Print to console with color
                                status_color = ""
                                reset_color = "\033[0m"
                                if "Registered" in status:
                                    status_color = "\033[32m" # Green
                                elif "Unregistered" in status or "Unreachable" in status:
                                    status_color = "\033[31m" # Red
                                elif "Lagged" in status:
                                    status_color = "\033[33m" # Yellow
                                
                                print(f"{log_message} {status_color}[{status}]{reset_color}")
                                
                                # Write to log file if specified
                                if log_file_handle:
                                    log_file_handle.write(log_message + "\n")
                                    log_file_handle.flush()
                
                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"Listener thread error: {str(e)}")
                    time.sleep(1)
            
            # Clean up
            if log_file_handle:
                log_file_handle.close()
        
        except Exception as e:
            print(f"Listener thread terminated: {str(e)}")
        finally:
            self.listener_running = False

    def stop_listener(self):
        """
        Stop the extension status listener
        """
        if not self.listener_running:
            print("Listener is not running")
            return False
        
        try:
            self.listener_running = False
            if self.listener_thread:
                self.listener_thread.join(2)
            
            if self.listener_socket:
                self.listener_socket.close()
            
            print("Extension status listener stopped")
            return True
        
        except Exception as e:
            print(f"Error Stopping Listener: {str(e)}")
            return False



if __name__ == "__main__":
    ami = AMIManager()
    
    if ami.connect():
        ami.display_extensions_status()
        ami.start_listener()
        
        
        try:
            print("Listener is running. Press Ctrl+C to stop...")
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopping listener...")
            ami.stop_listener()
    else:
        print("Failed to connect to AMI")