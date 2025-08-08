# SharenTask

A command-line tool for monitoring Asterisk SIP extension status in real-time.

## Features

- **Real-time Monitoring**: Track extension status changes as they happen
- **Status Dashboard**: View current status of all SIP extensions
- **Color-coded Status**: Visual indication of extension states (Green for OK, Red for UNREACHABLE, Yellow for LAGGED)
- **Flexible Modes**: Live monitoring, status-only view, or periodic refresh
- **Log Recording**: Save all status changes to a log file
- **Command-line Interface**: Easy to use with command-line arguments

## Requirements

- Python 3.6 or higher
- Asterisk PBX with AMI (Asterisk Manager Interface) enabled
- Network access to the Asterisk server
- Python packages:
  - `python-dotenv`

## Installation

1. **Clone the repository or download the files**

```bash
git clone https://github.com/smnlotfi/SharenTask.git
cd SharenTask
python 3 -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
# If you don't have git, you can download the files manually from the repository

```

2. **Install required packages**

```bash
pip install -r requirements.txt
```

3. **Create a .env file for AMI credentials**

Create a file named `.env` in the project directory with the following content:

```ini
AMI_HOST=your_asterisk_server_ip
AMI_PORT=5038
AMI_USERNAME=your_ami_username
AMI_PASSWORD=your_ami_password
```

4. **Make the script executable**

```bash
chmod +x ami_connection.py
chmod +x monitoring.py
```

## Usage

### Basic Usage

Run the monitor with default settings:

```bash
./monitoring.py
```

This will:
- Connect to the Asterisk AMI using credentials from .env
- Display the current status of all extensions
- Start monitoring for status changes in real-time

### Command Options

```
usage: monitoring.py [-h] [--host HOST] [--port PORT]
                               [--username USERNAME] [--password PASSWORD]
                               [--show-only] [--refresh REFRESH]

Monitor Asterisk Extensions Status

optional arguments:
  -h, --help            Show This Help Message And Exit
  --host HOST, -H HOST  AMI Host (Default: From .env Or localhost)
  --port PORT, -P PORT  AMI Port (Default: From .env Or 5038)
  --username USERNAME, -u USERNAME
                        AMI Username (Default: From .env Or admin)
  --password PASSWORD, -p PASSWORD
                        AMI Password (Default: From .env)
  --show-only, -s       Only Show Current Status Without Monitoring
  --refresh REFRESH, -r REFRESH
                        Refresh Status Every N Seconds (0 For Live Monitoring)
```

### Examples

**Show current status only (without monitoring):**

```bash
./monitoring.py --show-only
```

**Refresh status every 10 seconds:**

```bash
./monitoring.py --refresh 10
```

**Connect to a specific Asterisk server:**

```bash
./monitoring.py --host asterisk.sharen.ir --port 5038 --username sharentest --password sharentest
```

## Modes of Operation

### 1. Live Monitoring Mode (Default)
Continuously monitors extension status changes and displays them in real-time.

### 2. Show-Only Mode
Displays the current status of all extensions and exits.

```bash
./monitoring.py --show-only
```

### 3. Refresh Mode
Updates the status display at specified intervals.

```bash
./monitoring.py --refresh 5  # Refresh every 5 seconds
```

## Project Structure

- `ami_connection.py`: Main module containing the AMIManager class
- `monitoring.py`: Command-line interface for the monitor
- `.env`: Configuration file for AMI credentials

## Configuring Asterisk AMI

To use this tool, you need to enable and configure the Asterisk Manager Interface (AMI):

1. **Edit `/etc/asterisk/manager.conf`:**

```ini
[general]
enabled = yes
port = 5038
bindaddr = 0.0.0.0  

[admin]
secret = your_password
read = system,call,log,verbose,command,agent,user,config
write = system,call,log,verbose,command,agent,user,config
```

2. **Reload Asterisk manager:**

```bash
asterisk -rx "manager reload"
```

## Troubleshooting

### Connection Issues
- Verify your Asterisk server is running
- Check that AMI is enabled in `manager.conf`
- Ensure the AMI port (default 5038) is open in your firewall
- Verify your AMI credentials are correct

### Permission Issues
- Make sure the script has execution permissions (`chmod +x extension_monitor_cmd.py`)
- Check that your AMI user has appropriate read permissions



### Screen Shot
![alt text](screen1.png)




# Setting up FastAPI for Asterisk Extension Monitoring

## Configure Environment File

Create a file named `.env` in your project folder and enter your Asterisk AMI connection details:

```ini
AMI_HOST=your_asterisk_server_ip
AMI_PORT=5038
AMI_USERNAME=your_ami_username
AMI_PASSWORD=your_ami_password
```
## Launch FastAPI
  Now you can run the FastAPI server:

```bash
uvicorn main:app --reload
This command will start the server at http://127.0.0.1:8000.
```

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
### Open your browser
### Access Swagger UI
### FastAPI automatically creates a Swagger interface for your API. To access it:
Go to the following address:
```
http://127.0.0.1:8000/docs
```
This interface provides a different, more documentation-focused view of your API.

Using the API
Get status of all extensions

```
GET 'http://127.0.0.1:8000/extensions'
```
### curl request :
```curl
curl -X 'GET' \
  'http://127.0.0.1:8000/extensions' \
  -H 'accept: application/json'
```

### Response:
```json
{
  "extensions": [
    {
      "name": "1001",
      "status": "OK"
    },
    {
      "name": "1002",
      "status": "UNREACHABLE"
    }
  ]
}
```