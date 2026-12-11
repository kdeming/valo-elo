# valo-elo

Valorant Rank Display Widget for OBS Streaming

## Features
- Real-time Valorant rank and RR display
- Clean, streaming-friendly interface 
- Easy to integrate with OBS Browser Source
- Responsive design that works in different aspect ratios

## Setup Instructions

1. **Get Riot API Key**
   - Visit https://developer.riotgames.com/
   - Create an account and get your API key
   
2. **Configure the Widget**
   - Open `config.json` 
   - Add your Riot API key
   - Set your Valorant username and tag (e.g., "PlayerName" and "1234")

3. **Run the Application**
   ```
   python src/main.py
   ```

4. **Add to OBS**
   - In OBS, add a new "Browser Source"
   - Set URL to: `http://localhost:5000/widget`
   - Adjust size and refresh settings as needed

## Requirements
- Python 3.x
- Flask 
- Requests library

Install dependencies with:
```
pip install -r requirements.txt
```

## Usage with OBS
The widget will display your current Valorant rank, RR points until next rank up, and player name. It updates automatically every 10 seconds.

For the best streaming experience:
- Use a high contrast theme (built into the design)
- Set browser source to refresh rate of ~5-10 seconds  
- Position appropriately in your scene
