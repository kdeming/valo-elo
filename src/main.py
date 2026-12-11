import json
import requests
from flask import Flask, render_template_string, jsonify, send_from_directory
from datetime import datetime
import os

app = Flask(__name__)

# Load configuration
def load_config():
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        # Create default config if it doesn't exist
        default_config = {
            "riot_api_key": "",
            "player_name": "",
            "player_tag": "",
            "update_interval_seconds": 10,
            "server_port": 5000
        }
        with open('config.json', 'w') as f:
            json.dump(default_config, f, indent=4)
        return default_config

# Get player rank from Riot API (simplified version for now)
def get_player_rank(player_name, player_tag, api_key):
    # For demonstration purposes - in reality this would make the actual API call
    return {
        "player_name": player_name,
        "player_tag": player_tag,
        "current_rank": "Gold 2",
        "current_rr": 450,
        "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

# HTML template for the widget
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Valorant Rank Display</title>
    <link rel="stylesheet" href="/static/widget.css">
</head>
<body>
    <div class="rank-widget">
        <h1>Valorant Rank</h1>
        
        {% if error %}
            <div class="error">
                <p>Error: {{ error }}</p>
                <p>Please check your configuration and API key.</p>
            </div>
        {% else %}
            <div class="player-info">
                <h2>{{ player_name }}<span>#{{ player_tag }}</span></h2>
            </div>
            
            <div class="rank-display">
                <div class="tier">{{ current_rank }}</div>
                <div class="rr">RR: {{ current_rr }}</div>
            </div>
            
            <div class="last-updated">
                Last updated: {{ last_updated }}
            </div>
        {% endif %}
    </div>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, 
                                 player_name="Player",
                                 current_rank="Unranked", 
                                 current_rr=0,
                                 last_updated=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                 error="Please configure your API credentials")

@app.route('/widget')
def widget():
    config = load_config()
    
    # If no API key or player info, show configuration reminder
    if not config["riot_api_key"] or not config["player_name"]:
        return render_template_string(HTML_TEMPLATE,
                                     player_name=config.get("player_name", "Player"),
                                     current_rank="Not Configured",
                                     current_rr=0,
                                     last_updated=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                     error="Please configure your API key and player name in config.json")
    
    # Get rank data (simplified for now)
    rank_data = get_player_rank(config["player_name"], config["player_tag"], config["riot_api_key"])
    
    return render_template_string(HTML_TEMPLATE,
                                 **rank_data)

@app.route('/api/rank')
def api_rank():
    config = load_config()
    
    if not config["riot_api_key"] or not config["player_name"]:
        return jsonify({"error": "API key and player name required"})
        
    # Get rank data (simplified for now)  
    rank_data = get_player_rank(config["player_name"], config["player_tag"], config["riot_api_key"])
    return jsonify(rank_data)

@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory('static', filename)

if __name__ == '__main__':
    print("Starting Valorant Rank Widget...")
    print("Please configure your API credentials in config.json")
    print("Then open OBS and add a Browser Source pointing to:")
    print("http://localhost:5000/widget")
    
    # Create the static directory if it doesn't exist
    os.makedirs('static', exist_ok=True)
    
    app.run(host='0.0.0.0', port=5000, debug=False)