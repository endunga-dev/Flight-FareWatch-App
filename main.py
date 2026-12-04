# Main python file
from flask import Flask, url_for, render_template, redirect, request, session
from flask_bootstrap import Bootstrap5
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv
import os
import requests
import random
from datetime import datetime
from requests.exceptions import RequestException
# Form
from forms import FlightSearchForm
# Airports
from airports import major_airports

load_dotenv('.env')

# HOST link for flight search
HOST = 'skyscanner-flights4.p.rapidapi.com'

# Set app up
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get("FLASK_KEY")
bootstrap = Bootstrap5(app=app)

@app.route('/')
def home():
    # grab status for msg handling
    status = session.pop('status', None)
    location_msg = session.pop('message', None)
    return render_template('index.html', message=location_msg, status=status)

@app.route('/about-page')
def about():
    return render_template('about.html')

@app.route('/search', methods=['GET', 'POST'])
def search():
    flights = None
    searched = False
    error = None
    # Grab IATA code and city name from session for handling
    city = session.get('city', '')
    iata_code = session.get('iata_code', '')
    location_detected = session.get('location_detected', '')
    # Grab a random airport from list
    random_airport = random.choice(major_airports)['iata']
    # render form
    form = FlightSearchForm()
    # If go button is pressed
    if form.validate_on_submit():
        searched = True
        origin = normalize_location(form.origin.data)
        destination = normalize_location(form.destination.data)
        depart_date = form.depart_date.data.strftime("%Y-%m-%d")
        return_date = form.return_date.data.strftime("%Y-%m-%d") if form.return_date.data else None
        
        # Different course of action depending on whether or not user put return date (ONE WAY VS ROUND TRIP)
        try:
            flights = get_flights(origin, destination, depart_date, return_date)
        except Exception as exc:
            error = str(exc)

    return render_template('flight-search.html', city=city, iata_code=iata_code, form=form, 
                           location_detected=location_detected, random_airport=random_airport, 
                           major_airports=major_airports, searched=searched, error=error, 
                           flights=flights)

@app.route('/get-location', methods=['GET'])
def get_location():
    url = 'http://ip-api.com/json/'
    response = requests.get(url=url)
    response.raise_for_status() # return error if any
    location_data = response.json() # turn into json
    country = location_data['country']
    city = location_data['city']
    region = location_data['region']
    lat = location_data['lat']
    lon = location_data['lon']
    # Function call that will get nearest airport info
    try:
        nearest_airport = get_nearest_airport(lat, lon) # this is a tuple
        msg = f"It looks like you live in {country}, more specifically in {city}, {region}!<br>The nearest airport to you is the {nearest_airport[0]} ({nearest_airport[1]})."
        # Store stuff in session, for safer and later access
        session['message'] = msg
        session['status'] = 'success'
        session['city'] = nearest_airport[0]
        session['iata_code'] = nearest_airport[1]
        session['location_detected'] = True
        return redirect(url_for('home'))
    except RequestException as e:
        print(f"Network/API Error: {e}")
        session['message'] = "Whoops! I couldn't get your location."
        session['status'] = 'error'
        return redirect(url_for('home'))
    except (KeyError, ValueError) as e:
        # Catches unexpected JSON structures or missing keys
        print(f"Data Parsing Error: {e}")
        session['message'] = "Received invalid data from the location service."
        session['status'] = 'error'
        return redirect(url_for('home'))
        
# Function tied to get location function, finds nearest airport to a coordinate
def get_nearest_airport(lat, lon):
    api_key = os.environ.get('AIRLABS_KEY').strip()
    url = 'https://airlabs.co/api/v9/nearby'
    params = {
        "lat": lat,
        "lng": lon,
        "api_key": api_key,
        "distance": 100,
        "_fields": "name,iata_code,popularity,distance",
    }
    response = requests.get(url=url, params=params)
    response.raise_for_status() # show errors if any
    data = response.json()
    # Sort airports by popularity to get the best/biggest airport near us
    airports = data['response']['airports']
    sorted_airports = sorted(airports, key=lambda x: x['popularity'], reverse=True)
    desired_airport_info = (sorted_airports[0]['name'], sorted_airports[0]['iata_code'])
    return desired_airport_info

# Function tied to fare search function, parses user input to avoid errors
def normalize_location(input):
    cleaned = " ".join(input.strip().split())
    if not cleaned:
        cleaned = None

    # If the user picked "ATL - Atlanta, United States", extract "ATL"
    prefix = cleaned.split(" - ")[0].strip()
    if len(prefix) == 3 and prefix.isalpha():
        return prefix.upper()

    # If they typed a standalone 3-letter code like "lhr", uppercase it
    if len(cleaned) == 3 and cleaned.isalpha():
        return cleaned.upper()

    # Otherwise just return the city name they put
    return cleaned

# Function to convert minutes to hours and minutes for api call (by gemini)
def to_hr_min(minutes):
    total = int(minutes or 0)
    hours, mins = divmod(total, 60)
    return f"{hours}h {mins}m"

# Function to format flight times
def format_flight_time(iso_str: str) -> str:
    if not iso_str:
        return ""
    dt = datetime.fromisoformat(iso_str)
    return dt.strftime("%b %d, %H:%M")

# Flights function!!
def get_flights(origin, destination, depart_date, return_date):
    url = f"https://{HOST}/api/v1/roundtrip" if return_date else f"https://{HOST}/api/v1/search"
    params = {
        "origin": origin,
        "destination": destination,
        "date": depart_date,
    }
    if return_date:
        params["return_date"] = return_date

    headers = {
        "x-rapidapi-key": os.environ["RAPID_API_KEY"].strip(),
        "x-rapidapi-host": HOST,
    }

    res = requests.get(url, params=params, headers=headers, timeout=15)
    res.raise_for_status()
    data = res.json()

    flights = []
    for item in data.get("results", []):
        legs = item.get("legs", [])
        first_leg = legs[0] if legs else {}
        return_leg = legs[1] if (return_date and len(legs) > 1) else None
        carriers = item.get("carriers", [])

        dep_text = format_flight_time(first_leg.get("dep", ""))
        arr_text = format_flight_time(first_leg.get("arr", ""))
        if return_leg:
            dep_text = f"{dep_text} / {format_flight_time(return_leg.get('dep', ''))}"
            arr_text = f"{arr_text} / {format_flight_time(return_leg.get('arr', ''))}"

        flights.append({
            "airline": carriers[0] if carriers else "Unknown",
            "departure": dep_text,
            "arrival": arr_text,
            "duration": to_hr_min(sum(leg.get("dur_min", 0) for leg in legs)),
            "stops": sum(leg.get("stops", 0) for leg in legs),
            "price": item.get("price", ""),
        })

    return flights
        
# App running instructions
if __name__ == '__main__':
    app.run(debug=True, use_reloader=True)