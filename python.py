from flask import Flask, request, render_template_string
import requests

app = Flask(__name__)

# Replace with your own Google Maps API Key
GOOGLE_MAPS_API_KEY = 'YOUR_GOOGLE_MAPS_API_KEY'

HTML_PAGE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Travel Time Estimator</title>
</head>
<body style="font-family: Arial; padding: 20px;">
    <h2>🧭 Enter Destination to Estimate Travel Time</h2>

    <p><strong>Your Location:</strong> <span id="location">Detecting...</span></p>

    <form id="locationForm" method="POST">
        <input type="hidden" name="start_lat" id="start_lat">
        <input type="hidden" name="start_lon" id="start_lon">

        <label>Destination Latitude: <input type="text" name="end_lat" required></label><br><br>
        <label>Destination Longitude: <input type="text" name="end_lon" required></label><br><br>
        <button type="submit">Get Travel Time</button>
    </form>

    {% if travel_time %}
        <h3>🕒 Estimated Travel Time: {{ travel_time }} minutes</h3>
    {% endif %}

    <script>
        navigator.geolocation.getCurrentPosition(pos => {
            const lat = pos.coords.latitude;
            const lon = pos.coords.longitude;
            document.getElementById("start_lat").value = lat;
            document.getElementById("start_lon").value = lon;
            document.getElementById("location").textContent = lat + ", " + lon;
        });
    </script>
</body>
</html>
'''

def get_travel_time_from_google(start_lat, start_lon, end_lat, end_lon):
    # Google Maps Directions API URL
    url = f"https://maps.googleapis.com/maps/api/directions/json?origin={start_lat},{start_lon}&destination={end_lat},{end_lon}&key={GOOGLE_MAPS_API_KEY}"

    # Make the API request
    response = requests.get(url)
    data = response.json()

    # Check for valid data and return duration
    if response.status_code == 200 and data['status'] == 'OK':
        duration_seconds = data['routes'][0]['legs'][0]['duration']['value']
        # Convert seconds to minutes
        return round(duration_seconds / 60, 2)
    else:
        return None

@app.route("/", methods=["GET", "POST"])
def index():
    travel_time = None
    if request.method == "POST":
        start_lat = request.form['start_lat']
        start_lon = request.form['start_lon']
        end_lat = request.form['end_lat']
        end_lon = request.form['end_lon']
        
        travel_time = get_travel_time_from_google(start_lat, start_lon, end_lat, end_lon)
    
    return render_template_string(HTML_PAGE, travel_time=travel_time)

if __name__ == "__main__":
    app.run(debug=True)
