from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/')
def index():
    html = """
<!DOCTYPE html>
<html>
<head>
  <title>UniTerm WebShell</title>
  <style>
    body { background:#0d1117; color:#c9d1d9; font-family:'Courier New',monospace; margin:0; height:100vh; }
    #terminal { height:100%; display:flex; flex-direction:column; }
    #output { flex:1; padding:15px; overflow-y:auto; background:#010409; white-space:pre-wrap; }
    #input-area { padding:12px 15px; background:#161b22; border-top:1px solid #30363d; display:flex; }
    #prompt { color:#58a6ff; margin-right:8px; }
    input { background:transparent; border:none; color:inherit; font-family:inherit; flex:1; outline:none; }
  </style>
</head>
<body>
  <div id="terminal">
    <div id="output"></div>
    <div id="input-area">
      <span id="prompt">[user@uni-term] $ </span>
      <input type="text" id="cmd" autofocus>
    </div>
  </div>

  <script>
    const output = document.getElementById('output');
    const input = document.getElementById('cmd');

    function print(text, color = '#c9d1d9') {
      const line = document.createElement('div');
      line.style.color = color;
      line.textContent = text;
      output.appendChild(line);
      output.scrollTop = output.scrollHeight;
    }

    input.addEventListener('keypress', async (e) => {
      if (e.key === 'Enter') {
        const cmd = input.value.trim();
        if (!cmd) return;
        print(`> ${cmd}`, '#58a6ff');
        input.value = '';

        const res = await fetch('/api/index', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({command: cmd})
        });
        const data = await res.json();
        print(data.output || 'No output', data.success ? '#c9d1d9' : '#ff7b72');
      }
    });

    print("🚀 UniTerm WebShell Deployed on Vercel", "#39ff14");
  </script>
</body>
</html>
"""
    return html

@app.route('/api/index', methods=['POST'])
def execute():
    line = request.json.get('command', '').strip()
    
    if not line:
        return jsonify({"output": "", "success": True})

    try:
        if line.lower() in ['exit', 'quit']:
            return jsonify({"output": "Goodbye!", "success": True})
        
        result = subprocess.run(line, shell=True, capture_output=True, text=True, timeout=15)
        output = result.stdout + result.stderr
        return jsonify({
            "output": output.strip() or "Command executed.",
            "success": result.returncode == 0
        })
    except Exception as e:
        return jsonify({"output": f"Error: {str(e)}", "success": False})

if __name__ == "__main__":
    app.run()
