from flask import Flask, request, jsonify
import subprocess
import os
import platform
import socket
import getpass
import shutil

app = Flask(__name__)

# Session state - matches terminal.py pattern
session_state = {
    'current_dir': os.path.expanduser('~'),
    'user': getpass.getuser(),
    'host': socket.gethostname(),
}

IS_WINDOWS = platform.system() == "Windows"
SHELL = "cmd.exe" if IS_WINDOWS else "/bin/bash"

def get_prompt():
    """Generate prompt like [user@host directory] $"""
    user = session_state['user']
    host = session_state['host']
    cwd = session_state['current_dir']
    cwd_short = os.path.basename(cwd) or cwd
    return f"[{user}@{host} {cwd_short}] $ "

def execute_real_command(cmd):
    """Execute REAL shell command via subprocess - like terminal.py does"""
    try:
        os.chdir(session_state['current_dir'])
        
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=15,
            cwd=session_state['current_dir']
        )
        
        output = result.stdout
        if result.stderr:
            output += result.stderr
        
        return output.strip() if output else "Command executed."
    
    except subprocess.TimeoutExpired:
        return "Error: Command timed out (15 seconds)"
    except Exception as e:
        return f"Error: {str(e)}"

def handle_cd(args):
    """Change directory"""
    if not args:
        target = os.path.expanduser('~')
    else:
        target = os.path.expanduser(args[0])
    
    try:
        if os.path.isdir(target):
            session_state['current_dir'] = os.path.abspath(target)
            os.chdir(session_state['current_dir'])
            return f"Changed to {session_state['current_dir']}"
        else:
            return f"Error: {target} is not a directory"
    except Exception as e:
        return f"Error: {str(e)}"

def handle_pwd(args):
    """Print working directory"""
    return session_state['current_dir']

def handle_clear(args):
    """Clear screen indicator"""
    return "[Terminal cleared]"

def handle_help(args):
    """Master CLI Reference"""
    return """╔════════════════════════════════════════════════════════════════════╗
║                  BRUOS WEBSHELL - MASTER CLI REFERENCE              ║
╚════════════════════════════════════════════════════════════════════╝

GENERAL COMMANDS
  cd <path>              Change directory
  pwd                    Print working directory
  ls [-la]               List directory contents
  dir                    List directory (Windows)
  mkdir <name>           Create directory
  touch <file>           Create file
  cat <file>             Display file contents
  rm <file>              Remove file
  cp <src> <dst>         Copy file
  mv <src> <dst>         Move file
  tree [path]            Show directory tree
  clear                  Clear terminal

SYSTEM INFORMATION
  whoami                 Current user
  hostname               System hostname
  date                   Current date/time
  uname [-a]             System information
  ps                     List processes (tasklist on Windows)
  systeminfo             Windows system info

NETWORK TOOLS
  ping <host>            Check host connectivity
  ipconfig               Network configuration (Windows)
  ifconfig               Network configuration (Linux)
  curl <url>             Fetch URL

FILE OPERATIONS
  find <path>            Find files
  grep <pattern> <file>  Search file content
  head <file>            First lines of file
  tail <file>            Last lines of file
  wc <file>              Word count

COMMAND CHAINING
  cmd1 && cmd2           Execute cmd2 if cmd1 succeeds
  cmd1 || cmd2           Execute cmd2 if cmd1 fails
  cmd1 ; cmd2            Execute both sequentially
  cmd1 | cmd2            Pipe output to next command

TIPS
  • Use arrow keys for command history
  • All commands execute on the server
  • 15-second timeout per command
  • Windows and Linux compatible

Type a command and press Enter to execute!"""

def route_command(cmd):
    """Route to handler or execute directly - like terminal.py"""
    cmd = cmd.strip()
    if not cmd:
        return ""
    
    parts = cmd.split(maxsplit=1)
    base_cmd = parts[0].lower()
    args = parts[1].split() if len(parts) > 1 else []
    
    # Command handlers dictionary
    handlers = {
        'cd': handle_cd,
        'pwd': handle_pwd,
        'clear': handle_clear,
        'help': handle_help,
        'exit': lambda a: "Goodbye!",
        'quit': lambda a: "Goodbye!",
    }
    
    # Use handler if exists, otherwise execute as real command
    if base_cmd in handlers:
        return handlers[base_cmd](args)
    else:
        # Execute as REAL shell command
        return execute_real_command(cmd)

def execute_with_chaining(cmd):
    """Handle command chaining like terminal.py"""
    if not cmd.strip():
        return ""
    
    # Split by && (AND - execute if previous succeeds)
    if '&&' in cmd:
        parts = cmd.split('&&')
        output = ""
        for part in parts:
            result = execute_with_pipes(part.strip())
            output += result + "\n"
            if "Error" in result:
                break
        return output.strip()
    
    # Split by || (OR - execute if previous fails)
    elif '||' in cmd:
        parts = cmd.split('||')
        for part in parts:
            result = execute_with_pipes(part.strip())
            if result and "Error" not in result:
                return result
        return ""
    
    # Split by ; (sequential)
    elif ';' in cmd:
        parts = cmd.split(';')
        output = ""
        for part in parts:
            result = execute_with_pipes(part.strip())
            output += result + "\n"
        return output.strip()
    
    return execute_with_pipes(cmd)

def execute_with_pipes(cmd):
    """Handle piping - subprocess handles this natively with shell=True"""
    return route_command(cmd)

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

        html, body {
            width: 100%;
            height: 100%;
            background: #0a0e27;
            color: #00ff00;
            font-family: 'Courier New', monospace;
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

        .output {
            color: #00ff00;
        }

        .error {
            color: #ff4444;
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

        .fade-in {
            animation: fadeIn 0.5s ease-in;
        }

        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
    </style>
</head>
<body>
    <div id="terminal">
        <div id="header">► BRUOS WEBSHELL v2.0 ◄ Real Command Execution</div>
        <div id="output"></div>
        <div id="input-area">
            <span id="prompt">[user@host ~] $</span>
            <input type="text" id="cmd" placeholder="Type command and press Enter..." autofocus>
        </div>
    </div>

    <script>
        const output = document.getElementById('output');
        const input = document.getElementById('cmd');
        const promptEl = document.getElementById('prompt');
        let commandHistory = [];
        let historyIndex = -1;

        function print(text, className = '') {
            const line = document.createElement('div');
            line.className = `line fade-in ${className}`;
            line.textContent = text;
            output.appendChild(line);
            output.scrollTop = output.scrollHeight;
        }

        function updatePrompt(newPrompt) {
            promptEl.textContent = newPrompt;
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
║                      Real Command Execution                      ║
║                    Running on Vercel Serverless                  ║
║                                                                   ║
║                  Type 'help' for available commands               ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝`;
            print(welcome, 'output');
            print('', '');
            print('System Ready. Initializing terminal...', 'output');
            print('All systems operational. Enter commands below.', 'output');
            print('', '');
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

                commandHistory.unshift(cmd);
                historyIndex = -1;

                const currentPrompt = promptEl.textContent;
                print(currentPrompt + cmd, 'command');

                input.value = '';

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
                            if (line.includes('Error:') || line.includes('error') || line.includes('not found')) {
                                print(line, 'error');
                            } else {
                                print(line, 'output');
                            }
                        });
                    }
                    
                    // Update prompt if directory changed
                    if (data.prompt) {
                        updatePrompt(data.prompt);
                    }
                } catch (err) {
                    print(`Error: ${err.message}`, 'error');
                }
                
                print('', '');
            }
        });

        window.addEventListener('load', displayWelcome);
    </script>
</body>
</html>
"""

@app.route('/api/index', methods=['POST'])
def execute():
    """Execute commands via subprocess - like terminal.py"""
    cmd = request.json.get('command', '').strip()
    
    if not cmd:
        return jsonify({
            "output": "",
            "prompt": get_prompt(),
            "success": True
        })

    try:
        output = execute_with_chaining(cmd)
        return jsonify({
            "output": output or "Command executed.",
            "prompt": get_prompt(),
            "success": True
        })
    except Exception as e:
        return jsonify({
            "output": f"Error: {str(e)}",
            "prompt": get_prompt(),
            "success": False
        })

if __name__ == "__main__":
    app.run(debug=False)
