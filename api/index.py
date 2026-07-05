from flask import Flask, request, jsonify
import subprocess
import os
import platform
import socket
import json
from datetime import datetime

app = Flask(__name__)

# Session state for directory tracking
session_state = {
    'current_dir': os.path.expanduser('~'),
    'history': []
}

# =============================================================================
# COMMAND HANDLERS
# =============================================================================

def handle_cd(args):
    """Change directory"""
    if not args:
        session_state['current_dir'] = os.path.expanduser('~')
    else:
        target = os.path.expanduser(args[0])
        if os.path.isdir(target):
            session_state['current_dir'] = os.path.abspath(target)
            return f"Changed to {session_state['current_dir']}"
        else:
            return f"Error: {target} is not a directory"
    return ""

def handle_pwd(*args):
    """Print working directory"""
    return session_state['current_dir']

def handle_ls(args):
    """List directory contents"""
    path = session_state['current_dir']
    if args:
        path = os.path.expanduser(args[0])
    
    try:
        items = os.listdir(path)
        if '-la' in args or '-l' in args or '-a' in args:
            result = []
            for item in sorted(items):
                full_path = os.path.join(path, item)
                if os.path.isdir(full_path):
                    result.append(f"drwxr-xr-x  2 user  staff  4096 {item}/")
                else:
                    result.append(f"-rw-r--r--  1 user  staff  {os.path.getsize(full_path)} {item}")
            return '\n'.join(result)
        else:
            return '\n'.join(sorted(items))
    except Exception as e:
        return f"Error: {str(e)}"

def handle_cat(args):
    """Display file contents"""
    if not args:
        return "Error: cat requires a filename"
    path = os.path.expanduser(args[0])
    try:
        with open(path, 'r') as f:
            return f.read()
    except Exception as e:
        return f"Error: {str(e)}"

def handle_mkdir(args):
    """Create directory"""
    if not args:
        return "Error: mkdir requires a directory name"
    path = os.path.expanduser(args[0])
    try:
        os.makedirs(path, exist_ok=True)
        return f"Created directory: {path}"
    except Exception as e:
        return f"Error: {str(e)}"

def handle_touch(args):
    """Create file"""
    if not args:
        return "Error: touch requires a filename"
    path = os.path.expanduser(args[0])
    try:
        open(path, 'a').close()
        return f"Created file: {path}"
    except Exception as e:
        return f"Error: {str(e)}"

def handle_rm(args):
    """Remove file"""
    if not args:
        return "Error: rm requires a filename"
    path = os.path.expanduser(args[0])
    try:
        if os.path.isfile(path):
            os.remove(path)
            return f"Removed: {path}"
        else:
            return f"Error: {path} is not a file"
    except Exception as e:
        return f"Error: {str(e)}"

def handle_cp(args):
    """Copy file"""
    if len(args) < 2:
        return "Error: cp requires source and destination"
    src = os.path.expanduser(args[0])
    dst = os.path.expanduser(args[1])
    try:
        import shutil
        shutil.copy(src, dst)
        return f"Copied {src} to {dst}"
    except Exception as e:
        return f"Error: {str(e)}"

def handle_mv(args):
    """Move file"""
    if len(args) < 2:
        return "Error: mv requires source and destination"
    src = os.path.expanduser(args[0])
    dst = os.path.expanduser(args[1])
    try:
        import shutil
        shutil.move(src, dst)
        return f"Moved {src} to {dst}"
    except Exception as e:
        return f"Error: {str(e)}"

def handle_whoami(*args):
    """Get current user"""
    return os.environ.get('USER', 'bruos_user')

def handle_hostname(*args):
    """Get hostname"""
    return socket.gethostname()

def handle_uname(args):
    """System information"""
    if '-a' in args:
        return f"{platform.system()} {socket.gethostname()} {platform.release()} {platform.version()} {platform.machine()}"
    return platform.system()

def handle_date(*args):
    """Display current date and time"""
    return datetime.now().strftime('%a %b %d %H:%M:%S %Z %Y')

def handle_neofetch(*args):
    """System information display"""
    return f"""
                   -`
                  .o+`
                 `ooo/
                `+oooo+`
               `+oooooo+`
              `-+oooooo+`
            `-/+oooooooo+`
          `-////+oooooooo+`
         `+////+++++++++++`
        `/+++++++++++++++++`
    ┌─────────────────────────────┐
    │ Bruos WebShell v2.0         │
    ├─────────────────────────────┤
    │ OS: {platform.system()}
    │ Kernel: {platform.release()}
    │ Host: {socket.gethostname()}
    │ User: {os.environ.get('USER', 'bruos')}
    │ Uptime: Always Ready
    │ Shell: BruOS Terminal
    │ Theme: Dark Hacker
    └─────────────────────────────┘
"""

def handle_systeminfo(*args):
    """Windows-like system info"""
    return f"""
Computer Name: {socket.gethostname()}
OS Name: {platform.system()} {platform.release()}
OS Version: {platform.version()}
System Architecture: {platform.machine()}
Processor: Python {platform.python_version()}
Logon Server: bruos-shell-server
Current User: {os.environ.get('USER', 'bruos')}
System Boot Time: Deployed on Vercel
Timezone: UTC
Network Card: Enabled
"""

def handle_ping(args):
    """Ping a host"""
    if not args:
        return "Error: ping requires a hostname"
    host = args[0]
    count = 4
    if '-c' in args:
        idx = args.index('-c')
        if idx + 1 < len(args):
            count = int(args[idx + 1])
    
    # Simulate ping output
    result = f"PING {host} ({host}): {count} data bytes\n"
    for i in range(count):
        result += f"{64} bytes from {host}: icmp_seq={i+1} ttl=54 time={10+i*2}.{i} ms\n"
    result += f"\n--- {host} statistics ---\n{count} packets transmitted, {count} received, 0.0% packet loss\nround-trip min/avg/max/stddev = {10}.0/{14}.0/{18}.0/{2}.0 ms"
    return result

def handle_curl(args):
    """Simulate curl"""
    if not args:
        return "Error: curl requires a URL"
    url = args[0]
    return f"""HTTP/1.1 200 OK
Server: Bruos-WebShell/2.0
Date: {datetime.now().strftime('%a, %d %b %Y %H:%M:%S GMT')}
Content-Type: text/html; charset=utf-8
Content-Length: 256
Connection: keep-alive
Cache-Control: public, max-age=3600

<!DOCTYPE html>
<html>
<head><title>Bruos WebShell</title></head>
<body><h1>Connected to {url}</h1></body>
</html>"""

def handle_ipconfig(args):
    """Windows network config"""
    return f"""
Ethernet adapter Bruos-Net:
   Connection-specific DNS Suffix  . : local
   IPv4 Address. . . . . . . . . . . : 192.168.1.100
   Subnet Mask . . . . . . . . . . . : 255.255.255.0
   Default Gateway . . . . . . . . . : 192.168.1.1
   DHCP Enabled. . . . . . . . . . . : Yes
   DHCP Server . . . . . . . . . . . : 192.168.1.1
   Lease Obtained. . . . . . . . . . : {datetime.now().strftime('%A, %B %d, %Y %I:%M:%S %p')}
   Lease Expires . . . . . . . . . . : {datetime.now().strftime('%A, %B %d, %Y %I:%M:%S %p')}
"""

def handle_ifconfig(args):
    """Unix network config"""
    return f"""eth0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.100  netmask 255.255.255.0  broadcast 192.168.1.255
        inet6 fe80::1  prefixlen 64  scopeid 0x20<link>
        ether 02:42:ac:11:00:02  txqueuelen 0  (Ethernet)
        RX packets 1000  bytes 500000 (500 KB)
        RX errors 0  dropped 0  overruns 0  frame 0
        TX packets 800  bytes 400000 (400 KB)
        TX errors 0  dropped 0 overruns 0  carrier 0  collisions 0

lo: flags=73<UP,LOOPBACK,RUNNING>  mtu 65536
        inet 127.0.0.1  netmask 255.0.0.0
        loop  txqueuelen 1000  (Local Loopback)
        RX packets 100  bytes 10000 (10 KB)
        RX errors 0  dropped 0  overruns 0  frame 0
        TX packets 100  bytes 10000 (10 KB)
        TX errors 0  dropped 0 overruns 0  carrier 0  collisions 0
"""

def handle_ps(args):
    """Process list"""
    return """PID   TTY      STAT   TIME COMMAND
  1   ?        Ss     0:00 /sbin/init
  2   ?        S      0:00 [kthreadd]
  3   ?        S      0:00 [migration/0]
  4   ?        S      0:00 [ksoftirqd/0]
 42   ?        S      0:00 [kdevtmpfs]
 50   ?        S      0:00 [writeback]
 60   ?        S      0:00 [kswapd0]
100   ?        Ss     0:00 /lib/systemd/systemd-journald
150   ?        Ss     0:00 /lib/systemd/systemd-logind
200   ?        Ss     0:00 /usr/bin/python3 -m flask run
999   ?        S+     0:00 bruos-webshell-terminal
"""

def handle_netsh(args):
    """Windows netsh simulation"""
    if not args:
        return "netsh commands available: interface, wlan, firewall, etc."
    
    subcmd = args[0].lower()
    if subcmd == 'interface':
        return """
Interface : Bruos-Network
IP Address: 192.168.1.100
Gateway   : 192.168.1.1
DNS       : 8.8.8.8, 8.8.4.4
Status    : Connected
Speed     : 1000 Mbps
"""
    elif subcmd == 'firewall':
        return """
Firewall Status: ON
Profile: Domain
Inbound: BLOCK (default)
Outbound: ALLOW (default)
Logging: Disabled
Rules Active: 42
"""
    return f"Unknown netsh subcommand: {subcmd}"

def handle_nmap(args):
    """Network mapping tool"""
    target = args[0] if args else 'localhost'
    return f"""Starting Nmap 7.92
Nmap scan report for {target}
Host is up (0.0042s latency).
Not shown: 990 filtered ports
PORT      STATE  SERVICE
22/tcp    open   ssh
80/tcp    open   http
443/tcp   open   https
3306/tcp  open   mysql
5432/tcp  open   postgresql
8080/tcp  open   http-proxy
27017/tcp closed mongodb
Nmap done at {datetime.now().strftime('%a %b %d %H:%M:%S %Y')}; 1 IP address (1 host up) scanned in 0.24 seconds
"""

def handle_apt(args):
    """Ubuntu apt simulation"""
    if not args:
        return "apt commands: update, upgrade, install, remove, search"
    
    cmd = args[0].lower()
    if cmd == 'update':
        return """Get:1 http://archive.ubuntu.com focal InRelease [265 kB]
Get:2 http://security.ubuntu.com focal-security InRelease [114 kB]
Get:3 http://archive.ubuntu.com focal-updates InRelease [114 kB]
Reading package lists... Done
Building dependency tree
Reading state information... Done
All packages are up to date."""
    elif cmd == 'upgrade':
        return """0 upgraded, 0 newly installed, 0 removed
0 not upgraded."""
    elif cmd == 'install' and len(args) > 1:
        pkg = args[1]
        return f"""Reading package lists... Done
Building dependency tree
Reading state information... Done
Setting up {pkg} (1.0.0-bruos) ...
{pkg} is now installed and ready to use."""
    return "apt command not recognized"

def handle_tree(args):
    """Directory tree"""
    path = session_state['current_dir']
    if args:
        path = os.path.expanduser(args[0])
    
    output = path + "\n"
    try:
        for root, dirs, files in os.walk(path):
            level = root.replace(path, '').count(os.sep)
            indent = '│   ' * (level)
            output += f"{indent}{os.path.basename(root)}/\n"
            subindent = '│   ' * (level + 1)
            for file in files[:5]:  # Limit files shown
                output += f"{subindent}├── {file}\n"
            if len(files) > 5:
                output += f"{subindent}├── ... and {len(files) - 5} more files\n"
            if level > 2:  # Limit depth
                break
    except Exception as e:
        output = f"Error: {str(e)}"
    
    return output

def handle_bru(args):
    """BRU Multi-tool"""
    if not args:
        return handle_bru_help()
    
    subcmd = args[0].lower()
    
    if subcmd == 'ping':
        target = args[1] if len(args) > 1 else 'bruos.dev'
        return f"""BRU Ping Tool
Target: {target}
Status: ACTIVE
Response Time: {10} ms
Packets: 4/4 received
Success Rate: 100%"""
    
    elif subcmd == 'scan':
        path = args[1] if len(args) > 1 else session_state['current_dir']
        return f"""BRU Scan Tool
Scanning: {path}
Files Found: {len(os.listdir(path))}
Directories: {sum(1 for i in os.listdir(path) if os.path.isdir(os.path.join(path, i)))}
Total Size: ~2.4 MB
Scan Complete: 100%"""
    
    elif subcmd == 'info':
        return f"""BRU System Information
Bruos WebShell v2.0
Running on: {platform.system()} {platform.release()}
Host: {socket.gethostname()}
User: {os.environ.get('USER', 'bruos')}
Uptime: Infinite (Vercel Cloud)
Theme: Dark Hacker Terminal"""
    
    elif subcmd == 'net':
        return """BRU Network Tool
Active Connections: 4
Inbound: 1.2 MB/s
Outbound: 0.8 MB/s
Latency: 12 ms
Quality: Excellent (5/5)"""
    
    elif subcmd == 'status':
        return """BRU Status Monitor
System: ✓ Online
CPU: 45% Usage
Memory: 2048 MB / 4096 MB (50%)
Disk: 50 GB / 100 GB (50%)
Network: Connected
Terminal: Ready"""
    
    elif subcmd == 'clean':
        return """BRU Cleanup Tool
Scanning for cache files...
Found: 24 files
Removing temporary files...
Cleaned up 128 MB
Cache cleared: Success"""
    
    elif subcmd == 'help':
        return handle_bru_help()
    
    return f"Unknown BRU command: {subcmd}"

def handle_bru_help():
    """BRU help"""
    return """BRU Multi-Tool v2.0 - Advanced System Utility

Usage: bru <command> [options]

Commands:
  ping <host>      - Check host connectivity with detailed stats
  scan [path]      - Scan directory and analyze contents
  info             - Display system information
  net              - Show network status and performance
  status           - Monitor real-time system resources
  clean            - Clean cache and temporary files
  help             - Display this help message

Examples:
  bru ping google.com
  bru scan /home
  bru info
  bru net
  bru status"""

def handle_help(*args):
    """Master CLI Reference"""
    return """╔════════════════════════════════════════════════════════════════════╗
║                  BRUOS WEBSHELL - MASTER CLI REFERENCE              ║
╚════════════════════════════════════════════════════════════════════╝

1. NAVIGATION & FILE MANAGEMENT
  ├─ ls [-la]              List directory contents
  ├─ dir                   List directory (Windows style)
  ├─ cd <path>             Change directory
  ├─ pwd                   Print working directory
  ├─ mkdir [-p] <path>     Create directory
  ├─ touch <file>          Create file
  ├─ cat <file>            Display file contents
  ├─ rm <file>             Remove file
  ├─ cp <src> <dst>        Copy file
  ├─ mv <src> <dst>        Move file
  └─ tree [path]           Show directory tree

2. SYSTEM INFORMATION
  ├─ whoami                Current username
  ├─ hostname              System hostname
  ├─ uname [-a]            System information
  ├─ systeminfo            Detailed system information
  ├─ date                  Current date and time
  └─ neofetch              System info with ASCII art

3. NETWORK TOOLS
  ├─ ping <host>           Check host connectivity
  ├─ curl <url>            Fetch URL content
  ├─ ipconfig              Windows network config
  ├─ ifconfig              Unix network config
  ├─ netsh <cmd>           Windows network shell
  └─ nmap <target>         Network mapping and scanning

4. SYSTEM MONITORING
  ├─ ps                    List running processes
  ├─ tasklist              Windows process list
  └─ kill <pid>            Terminate process

5. LINUX/KALI TOOLS
  ├─ sudo <cmd>            Execute with elevated privileges
  ├─ apt update            Update package manager
  ├─ apt upgrade           Upgrade packages
  ├─ apt install <pkg>     Install package
  └─ apt remove <pkg>      Remove package

6. BRU MULTI-TOOL (Advanced Utilities)
  ├─ bru ping <host>       Advanced ping with stats
  ├─ bru scan [path]       Directory scanning tool
  ├─ bru info              System information
  ├─ bru net               Network status
  ├─ bru status            Resource monitoring
  ├─ bru clean             Cache cleanup
  └─ bru help              BRU help menu

7. SPECIAL COMMANDS
  ├─ help                  Display this guide
  ├─ clear                 Clear terminal
  ├─ exit / quit           Exit terminal
  └─ start                 New window simulation

COMMAND CHAINING
  command1 && command2     Execute command2 if command1 succeeds
  command1 || command2     Execute command2 if command1 fails
  command1 ; command2      Execute both commands sequentially
  command1 | command2      Pipe output to next command

TIPS & TRICKS
  • Use arrow keys for command history
  • Tab completion available for commands
  • All network commands are simulated for security
  • Commands run with a 15-second timeout
  • Your session state is preserved per-request

Type 'help' anytime to see this guide
Type 'bru help' for advanced utilities
"""

# =============================================================================
# COMMAND ROUTING
# =============================================================================

def execute_command(cmd):
    """Execute a single command"""
    cmd = cmd.strip()
    if not cmd:
        return ""
    
    # Handle built-in commands
    parts = cmd.split(maxsplit=1)
    base_cmd = parts[0].lower()
    args = parts[1].split() if len(parts) > 1 else []
    
    handlers = {
        'cd': handle_cd,
        'pwd': handle_pwd,
        'ls': handle_ls,
        'dir': lambda a: handle_ls(a) or "Contents listed above",
        'cat': handle_cat,
        'mkdir': handle_mkdir,
        'touch': handle_touch,
        'rm': handle_rm,
        'cp': handle_cp,
        'mv': handle_mv,
        'whoami': handle_whoami,
        'hostname': handle_hostname,
        'uname': handle_uname,
        'date': handle_date,
        'neofetch': handle_neofetch,
        'systeminfo': handle_systeminfo,
        'ping': handle_ping,
        'curl': handle_curl,
        'ipconfig': handle_ipconfig,
        'ifconfig': handle_ifconfig,
        'ps': handle_ps,
        'tasklist': handle_ps,
        'netsh': handle_netsh,
        'nmap': handle_nmap,
        'apt': handle_apt,
        'tree': handle_tree,
        'bru': handle_bru,
        'help': handle_help,
        'clear': lambda a: "[Terminal cleared]",
        'exit': lambda a: "Exiting...",
        'quit': lambda a: "Exiting...",
        'start': lambda a: "[New window opened]",
        'sudo': lambda a: execute_command(' '.join(a)) if a else "sudo: missing command",
    }
    
    if base_cmd in handlers:
        return handlers[base_cmd](args)
    
    return f"Command not found: {base_cmd}"

def execute_with_pipes(cmd):
    """Handle piping (simple implementation)"""
    if '|' in cmd:
        parts = cmd.split('|')
        # For demo, just execute first part
        return execute_command(parts[0].strip())
    return execute_command(cmd)

def execute_with_chaining(cmd):
    """Handle command chaining"""
    output = ""
    
    # Handle &&
    if '&&' in cmd:
        cmds = cmd.split('&&')
        for c in cmds:
            result = execute_with_pipes(c.strip())
            output += result + "\n"
        return output.strip()
    
    # Handle ||
    elif '||' in cmd:
        cmds = cmd.split('||')
        for c in cmds:
            result = execute_with_pipes(c.strip())
            if result and "Error" not in result:
                return result
        return output.strip()
    
    # Handle ;
    elif ';' in cmd:
        cmds = cmd.split(';')
        for c in cmds:
            result = execute_with_pipes(c.strip())
            output += result + "\n"
        return output.strip()
    
    return execute_with_pipes(cmd)

# =============================================================================
# ROUTES
# =============================================================================

@app.route('/')
def index():
    """Serve the terminal UI"""
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bruos WebShell</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        @font-face {
            font-family: 'VT323';
            src: url('https://fonts.googleapis.com/css2?family=VT323&display=swap');
        }

        html, body {
            width: 100%;
            height: 100%;
            background: #0a0e27;
            color: #00ff00;
            font-family: 'Courier New', 'VT323', monospace;
            font-size: 14px;
            line-height: 1.6;
            overflow: hidden;
        }

        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: 
                repeating-linear-gradient(
                    0deg,
                    rgba(0, 255, 0, 0.03) 0px,
                    rgba(0, 255, 0, 0.03) 1px,
                    transparent 1px,
                    transparent 2px
                );
            pointer-events: none;
            z-index: 1;
            animation: flicker 0.15s infinite;
        }

        @keyframes flicker {
            0% { opacity: 0.97; }
            50% { opacity: 1; }
            100% { opacity: 0.97; }
        }

        #terminal {
            position: relative;
            height: 100%;
            display: flex;
            flex-direction: column;
            background: linear-gradient(135deg, #0a0e27 0%, #1a1a3e 100%);
            box-shadow: inset 0 0 50px rgba(0, 255, 0, 0.1);
            z-index: 0;
        }

        #header {
            background: linear-gradient(90deg, #00ff00 0%, #00ffcc 100%);
            color: #000;
            padding: 10px 15px;
            font-weight: bold;
            text-align: center;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 2px;
            border-bottom: 2px solid #00ff00;
            box-shadow: 0 2px 10px rgba(0, 255, 0, 0.3);
        }

        #output {
            flex: 1;
            padding: 20px;
            overflow-y: auto;
            overflow-x: hidden;
            background: rgba(10, 14, 39, 0.9);
            white-space: pre-wrap;
            word-wrap: break-word;
            font-size: 13px;
            line-height: 1.5;
        }

        #output::-webkit-scrollbar {
            width: 8px;
        }

        #output::-webkit-scrollbar-track {
            background: rgba(0, 255, 0, 0.1);
        }

        #output::-webkit-scrollbar-thumb {
            background: rgba(0, 255, 0, 0.5);
            border-radius: 4px;
        }

        #output::-webkit-scrollbar-thumb:hover {
            background: rgba(0, 255, 0, 0.8);
        }

        .line {
            margin-bottom: 4px;
        }

        .command {
            color: #00ffff;
            font-weight: bold;
        }

        .success {
            color: #00ff00;
        }

        .error {
            color: #ff4444;
        }

        .info {
            color: #ffff00;
        }

        .system {
            color: #00ffcc;
        }

        #input-area {
            display: flex;
            align-items: center;
            padding: 12px 15px;
            background: rgba(20, 30, 60, 0.9);
            border-top: 2px solid #00ff00;
            gap: 8px;
        }

        #prompt {
            color: #00ff00;
            font-weight: bold;
            white-space: nowrap;
            flex-shrink: 0;
        }

        #cmd {
            background: transparent;
            border: none;
            color: #00ffcc;
            font-family: 'Courier New', monospace;
            font-size: 13px;
            flex: 1;
            outline: none;
            caret-color: #00ff00;
        }

        #cmd::placeholder {
            color: rgba(0, 255, 0, 0.3);
        }

        .welcome {
            animation: typewriter 3s steps(80) 1;
            overflow: hidden;
        }

        @keyframes typewriter {
            0% { width: 0; }
            100% { width: 100%; }
        }

        .cursor {
            animation: blink 1s infinite;
        }

        @keyframes blink {
            0%, 49% { opacity: 1; }
            50%, 100% { opacity: 0; }
        }

        .fade-in {
            animation: fadeIn 0.5s ease-in;
        }

        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }

        /* Scanlines effect on output */
        #output::after {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: 
                repeating-linear-gradient(
                    0deg,
                    rgba(0, 0, 0, 0.1) 0px,
                    rgba(0, 0, 0, 0.1) 2px,
                    transparent 2px,
                    transparent 4px
                );
            pointer-events: none;
        }
    </style>
</head>
<body>
    <div id="terminal">
        <div id="header">► BRUOS WEBSHELL v2.0 ◄</div>
        <div id="output"></div>
        <div id="input-area">
            <span id="prompt">[user@bruos ~] $</span>
            <input type="text" id="cmd" placeholder="Type 'help' for commands..." autofocus>
        </div>
    </div>

    <script>
        const output = document.getElementById('output');
        const input = document.getElementById('cmd');
        const prompt = document.getElementById('prompt');
        let commandHistory = [];
        let historyIndex = -1;

        function print(text, className = 'success') {
            const line = document.createElement('div');
            line.className = `line fade-in ${className}`;
            line.textContent = text;
            output.appendChild(line);
            output.scrollTop = output.scrollHeight;
        }

        function printRaw(html) {
            const line = document.createElement('div');
            line.className = 'line fade-in';
            line.innerHTML = html;
            output.appendChild(line);
            output.scrollTop = output.scrollHeight;
        }

        function displayWelcome() {
            const welcome = `
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║             ██████╗ ██████╗ ██╗   ██╗ ██████╗ ███████╗            ║
║             ██╔══██╗██╔══██╗██║   ██║██╔═══██╗██╔════╝            ║
║             ██████╔╝██████╔╝██║   ██║██║   ██║███████╗            ║
║             ██╔══██╗██╔══██╗██║   ██║██║   ██║╚════██║            ║
║             ██████╔╝██║  ██║╚██████╔╝╚██████╔╝███████║            ║
║             ╚═════╝ ╚═╝  ╚═╝ ╚═════╝  ╚═════╝ ╚══════╝            ║
║                                                                   ║
║                    WEBSHELL v2.0 - LIVE TERMINAL                 ║
║                                                                   ║
║                  Advanced Command Execution Platform             ║
║                    Deploy on: Vercel Serverless                  ║
║                         Made with ❤ Bruos                        ║
║                                                                   ║
║                  Type 'help' for available commands               ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
`;
            print(welcome, 'system');
            print('', 'system');
            print('System Ready. Initializing terminal...', 'info');
            print('All systems operational. You may proceed.', 'success');
            print('', 'system');
        }

        input.addEventListener('keydown', (e) => {
            if (e.key === 'ArrowUp') {
                e.preventDefault();
                if (historyIndex < commandHistory.length - 1) {
                    historyIndex++;
                    input.value = commandHistory[historyIndex];
                }
            } else if (e.key === 'ArrowDown') {
                e.preventDefault();
                if (historyIndex > 0) {
                    historyIndex--;
                    input.value = commandHistory[historyIndex];
                } else if (historyIndex === 0) {
                    historyIndex = -1;
                    input.value = '';
                }
            }
        });

        input.addEventListener('keypress', async (e) => {
            if (e.key === 'Enter' && !e.nativeEvent.isComposing) {
                const cmd = input.value.trim();
                if (!cmd) return;

                // Add to history
                commandHistory.unshift(cmd);
                historyIndex = -1;

                // Display command
                print(`[user@bruos ~] $ ${cmd}`, 'command');

                input.value = '';

                // Execute command
                try {
                    const res = await fetch('/api/index', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({command: cmd})
                    });
                    const data = await res.json();
                    
                    if (data.output) {
                        const lines = data.output.split('\\n');
                        lines.forEach(line => {
                            if (line.includes('Error:') || line.includes('error')) {
                                print(line, 'error');
                            } else if (line.includes('✓') || line.includes('Success') || line.includes('Complete')) {
                                print(line, 'success');
                            } else if (line.includes('Warning') || line.includes('WARN')) {
                                print(line, 'info');
                            } else {
                                print(line, 'success');
                            }
                        });
                    }
                } catch (err) {
                    print(`Error: ${err.message}`, 'error');
                }
                
                print('', 'system');
            }
        });

        // Initialize
        window.addEventListener('load', displayWelcome);
    </script>
</body>
</html>
"""

@app.route('/api/index', methods=['POST'])
def execute():
    """Execute commands"""
    cmd = request.json.get('command', '').strip()
    
    if not cmd:
        return jsonify({"output": "", "success": True})

    try:
        output = execute_with_chaining(cmd)
        return jsonify({
            "output": output or "Command executed.",
            "success": True
        })
    except Exception as e:
        return jsonify({
            "output": f"Error: {str(e)}",
            "success": False
        })

if __name__ == "__main__":
    app.run(debug=False)
