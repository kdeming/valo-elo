import json
import time
import requests
from flask import Flask, render_template_string, jsonify
from datetime import datetime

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

# Get player rank from Riot API
def get_player_rank(player_name, player_tag, api_key):
    try:
        # First get the puuid
        headers = {
            "Authorization": f"Bearer {api_key}"
        }
        
        # Get account info to get puuid
        account_url = f"https://americas.api.riotgames.com/riot/account/v1/accounts/by-username/{player_name}"
        account_response = requests.get(account_url, headers=headers)
        
        if account_response.status_code != 200:
            return {"error": "Account not found or API error"}
            
        account_data = account_response.json()
        puuid = account_data['puuid']
        
        # Get player rank using puuid
        rank_url = f"https://americas.api.riotgames.com/valorentry/v1/players/{puuid}"
        rank_response = requests.get(rank_url, headers=headers)
        
        if rank_response.status_code != 200:
            return {"error": "Rank data not found or API error"}
            
        rank_data = rank_response.json()
        
        # Extract relevant information
        current_rank = rank_data.get('currenttier', 'Unranked')
        current_rr = rank_data.get('rr', 0)
        
        return {
            "player_name": player_name,
            "player_tag": player_tag,
            "current_rank": current_rank,
            "current_rr": current_rr,
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
    except Exception as e:
        return {"error": f"Error fetching data: {str(e)}"}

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
    
    # Get rank data
    rank_data = get_player_rank(config["player_name"], config["player_tag"], config["riot_api_key"])
    
    return render_template_string(HTML_TEMPLATE,
                                 **rank_data)

@app.route('/api/rank')
def api_rank():
    config = load_config()
    
    if not config["riot_api_key"] or not config["player_name"]:
        return jsonify({"error": "API key and player name required"})
        
    rank_data = get_player_rank(config["player_name"], config["player_tag"], config["riot_api_key"])
    return jsonify(rank_data)

if __name__ == '__main__':
    print("Starting Valorant Rank Widget...")
    print("Please configure your API credentials in config.json")
    print("Then open OBS and add a Browser Source pointing to:")
    print("http://localhost:5000/widget")
    
    app.run(host='0.0.0.0', port=5000, debug=False)