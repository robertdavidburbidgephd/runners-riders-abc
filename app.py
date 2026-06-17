import os
import time
import logging
import requests
from bs4 import BeautifulSoup
import json
from flask import Flask, render_template, jsonify, request

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Cache configuration
CACHE_FILE = 'runners_cache.json'
CACHE_EXPIRY_SECONDS = 300  # 5 minutes cache

def fetch_sporting_life_data():
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'
    }
    url = 'https://www.sportinglife.com/racing/abc-guide'
    try:
        logger.info("Fetching data from Sporting Life...")
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        next_data_script = soup.find('script', id='__NEXT_DATA__')
        
        if not next_data_script:
            logger.error("__NEXT_DATA__ script not found on the page.")
            return None
            
        data = json.loads(next_data_script.string)
        page_props = data.get('props', {}).get('pageProps', {})
        races = page_props.get('races', [])
        
        all_runners = []
        meetings = set()
        
        for race in races:
            summary = race.get('race_summary', {})
            course = summary.get('course_name', 'Unknown Meeting')
            time_str = summary.get('time', 'Unknown Time')
            race_name = summary.get('name', 'Unknown Race')
            
            meetings.add(course)
            rides = race.get('rides', [])
            
            for ride in rides:
                horse_name = ride.get('horse', {}).get('name', 'Unknown Horse')
                jockey_name = ride.get('jockey', {}).get('name', 'Unknown Jockey') if ride.get('jockey') else 'Unknown Jockey'
                trainer_name = ride.get('trainer', {}).get('name', 'Unknown Trainer') if ride.get('trainer') else 'Unknown Trainer'
                
                # Odds parsing
                odds = 'SP'
                b_odds = ride.get('bookmakerOdds', [])
                if b_odds:
                    # Look for Sky Bet odds
                    sky_bet = next((o for o in b_odds if 'Sky Bet' in o.get('bookmakerName', '')), None)
                    if sky_bet:
                        odds = sky_bet.get('fractionalOdds', 'SP')
                    else:
                        odds = b_odds[0].get('fractionalOdds', 'SP')
                
                all_runners.append({
                    'horse': horse_name,
                    'course': course,
                    'time': time_str,
                    'race_name': race_name,
                    'jockey': jockey_name,
                    'trainer': trainer_name,
                    'odds': odds
                })
        
        # Sort alphabetically by horse name
        all_runners.sort(key=lambda x: x['horse'].lower())
        
        result = {
            'timestamp': time.time(),
            'total_runners': len(all_runners),
            'total_meetings': len(meetings),
            'meetings': sorted(list(meetings)),
            'runners': all_runners
        }
        
        # Save to local cache
        with open(CACHE_FILE, 'w') as f:
            json.dump(result, f, indent=2)
            
        return result
        
    except Exception as e:
        logger.error(f"Error fetching data: {str(e)}")
        return None

def get_runners_data(force_refresh=False):
    # Check if local cache exists and is fresh
    if not force_refresh and os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r') as f:
                cached_data = json.load(f)
            # Verify structure and freshness
            if 'runners' in cached_data and 'timestamp' in cached_data:
                age = time.time() - cached_data['timestamp']
                if age < CACHE_EXPIRY_SECONDS:
                    logger.info(f"Serving data from cache (age: {int(age)}s)")
                    return cached_data
        except Exception as e:
            logger.error(f"Error reading cache: {str(e)}")

    # Fetch new data
    new_data = fetch_sporting_life_data()
    if new_data:
        return new_data
        
    # If fetch failed but cache exists, serve stale cache as fallback
    if os.path.exists(CACHE_FILE):
        try:
            logger.warning("Fetch failed. Serving stale cache as fallback.")
            with open(CACHE_FILE, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading stale cache fallback: {str(e)}")
            
    return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/runners')
def api_runners():
    force_refresh = request.args.get('refresh', 'false').lower() == 'true'
    data = get_runners_data(force_refresh=force_refresh)
    if data:
        return jsonify(data)
    else:
        return jsonify({'error': 'Failed to retrieve runners and riders data. Please check your network connection or try again later.'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
