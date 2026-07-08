import threading
import time
import webbrowser
from flask import Flask, request, jsonify, render_template_string

# ---------------------------
# Devices Dictionary
# ---------------------------
devices = {
    "light": False,
    "fan": False,
    "ac": False,
    "tv": False,
    "fridge": False,
    "washingmachine": False
}

# ---------------------------
# Emoji Stickers for devices
# ---------------------------
DEVICE_EMOJIS = {
    "light": "💡",
    "fan": "🌀",
    "ac": "❄️",
    "tv": "📺",
    "fridge": "🧊",
    "washingmachine": "🧼"
}

# ---------------------------
# Flask Web Application
# ---------------------------
app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>IOT Home Dashboard</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {
            margin:0; padding:0; font-family: 'Comic Sans MS', cursive, sans-serif;
            background: #000;
            background: linear-gradient(rgba(0,0,0,0.85), rgba(0,0,0,0.85)), url('https://images.unsplash.com/photo-1560184897-05b9a6a0462c?auto=format&fit=crop&w=1350&q=80') no-repeat center center fixed;
            background-size: cover;
            color: #fff;
            text-align: center;
        }
        h1 {
            text-align:center; margin:20px 0; font-size:2.5em;
            text-shadow: 3px 3px 6px #000;
        }
        .devices-container {
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            padding: 10px;
            margin: 0 auto;
        }
        .device {
            background: rgba(0,0,0,0.7);
            width: 180px;
            margin: 8px;
            padding:15px;
            border-radius:20px;
            text-align:center;
            box-shadow: 0 0 15px rgba(0,0,0,0.9);
            transition: transform 0.3s, box-shadow 0.3s;
        }
        .device:hover { 
            transform: scale(1.05);
            box-shadow: 0 0 25px #ffeb3b;
        }
        .emoji {
            font-size: 60px;
            margin: 10px 0;
            display: inline-block;
            transition: transform 0.3s;
            opacity: 0.8;
        }
        @keyframes wiggle {
            0% { transform: rotate(-10deg); }
            25% { transform: rotate(10deg); }
            50% { transform: rotate(-10deg); }
            75% { transform: rotate(10deg); }
            100% { transform: rotate(0deg); }
        }
        .on-sticker {
            animation: wiggle 0.5s infinite;
            text-shadow: 0 0 15px #00ffea, 0 0 35px #00ffea50;
            opacity: 1;
        }
        button {
            padding:8px 12px; margin:4px; font-size:12px;
            border:none; border-radius:8px; cursor:pointer;
            transition: background 0.3s, transform 0.2s;
        }
        button:hover { transform: scale(1.05); }
        .on { background-color:#4CAF50; color:white; }
        .off { background-color:#f44336; color:white; }
        #status {
            text-align:center; font-weight:bold; margin-top:15px; font-size:1.2em;
            text-shadow:2px 2px 4px #000;
        }

        /* Responsive adjustments */
        @media (max-width: 768px) {
            .device { width: 40%; margin:6px; }
            .emoji { font-size:50px; }
            button { padding:6px 10px; font-size:11px; }
        }
        @media (max-width: 480px) {
            .device { width: 80%; margin:5px auto; }
            .emoji { font-size:40px; }
            button { padding:5px 8px; font-size:10px; }
            h1 { font-size:1.5em; }
        }
    </style>
</head>
<body>
    <h1>🏠 IOT Home Dashboard</h1>
    <div class="devices-container">
        {% for device in devices %}
        <div class="device">
            <h3>{{ device.capitalize() }}</h3>
            <div id="{{ device }}-emoji" class="emoji">{{ emojis[device] }}</div>
            <br>
            <button class="on" onclick="sendCommand('{{ device }}','on')">Turn ON</button>
            <button class="off" onclick="sendCommand('{{ device }}','off')">Turn OFF</button>
        </div>
        {% endfor %}
    </div>
    <div id="status">Status: Waiting for command...</div>

    <script>
        const emojis = {{ emojis|tojson }};
        function updateStickers(devicesStatus) {
            for (let d in devicesStatus) {
                const el = document.getElementById(d+"-emoji");
                if (devicesStatus[d]) el.classList.add("on-sticker");
                else el.classList.remove("on-sticker");
            }
        }
        function sendCommand(device, action) {
            fetch("/control", {
                method: "POST",
                headers: { "Content-Type": "application/x-www-form-urlencoded" },
                body: `device=${device}&action=${action}`
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById("status").innerText = "Status: " + data.response;
                updateStickers(data.devices);
            })
            .catch(() => {
                document.getElementById("status").innerText = "Error: Could not connect.";
            });
        }
        setInterval(() => {
            fetch("/status").then(res => res.json()).then(data => updateStickers(data.devices));
        }, 1000);
    </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(
        HTML_PAGE, devices=list(devices.keys()), emojis=DEVICE_EMOJIS, devices_status=devices
    )

@app.route("/control", methods=["POST"])
def control():
    device = request.form["device"].lower()
    action = request.form["action"].lower()
    if device not in devices:
        return jsonify({"response": f"{device} not found!", "devices": devices})
    devices[device] = True if action == "on" else False
    return jsonify({"response": f"{device.capitalize()} turned {action.upper()}", "devices": devices})

@app.route("/status")
def status():
    return jsonify({"devices": devices})

if __name__ == "__main__":
    def open_browser():
        time.sleep(1)
        webbrowser.open("http://127.0.0.1:5000")
    threading.Thread(target=open_browser, daemon=True).start()
    print("[WEB] Starting IOT  Home  Dashboard at http://127.0.0.1:5000")
    app.run(debug=False)
