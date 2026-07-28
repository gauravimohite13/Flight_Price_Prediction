from flask import Flask, render_template, request, redirect, url_for, session
import pickle

# Create Flask application
app = Flask(__name__)
app.secret_key = "flight_prediction_secret"

# Load the trained model
model = pickle.load(open("flight_price_model.pkl", "rb"))

# Load feature column names
columns = pickle.load(open("columns.pkl", "rb"))

# Home page
@app.route('/')
def home():
 if 'user' in session:
    return render_template('index.html')
 
 return redirect(url_for('login'))

# Login page
@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == "POST":

        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "1234":

            session['user'] = username
            return redirect(url_for('home'))

        else:
            return "Invalid Username or Password"

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

# Prediction page
@app.route('/predict', methods=['POST'])
def predict():
  
 # NEW predict code goes here
    import pandas as pd

    airline = request.form['airline']
    source_city = request.form['source_city']
    destination_city = request.form['destination_city']
    departure_time = request.form['departure_time']
    arrival_time = request.form['arrival_time']
    stops = request.form['stops']
    travel_class = request.form['class']
    duration = float(request.form['duration'])
    days_left = int(request.form['days_left'])


    # Create dataframe with same columns as training
    input_data = pd.DataFrame(columns=columns)
    input_data.loc[0] = 0


    # Numerical features
    input_data['duration'] = duration
    input_data['days_left'] = days_left
    input_data['duration_minutes'] = duration * 60


    # Airline
    airline_col = 'airline_' + airline.replace(" ", "_")
    if airline_col in columns:
        input_data[airline_col] = 1


    # Source city
    source_col = 'source_city_' + source_city
    if source_col in columns:
        input_data[source_col] = 1


    # Destination city
    destination_col = 'destination_city_' + destination_city
    if destination_col in columns:
        input_data[destination_col] = 1


    # Departure time
    departure_col = 'departure_time_' + departure_time
    if departure_col in columns:
        input_data[departure_col] = 1


    # Arrival time
    arrival_col = 'arrival_time_' + arrival_time
    if arrival_col in columns:
        input_data[arrival_col] = 1


    # Stops
    if stops == "two_or_more":
        input_data['stops_two_or_more'] = 1

    elif stops == "zero":
        input_data['stops_zero'] = 1


    # Class
    if travel_class == "Economy":
        input_data['class_Economy'] = 1


    # Prediction
    prediction = model.predict(input_data)[0]

    print("Airline:", airline)
    print("Source City:", source_city)
    print("Destination City:", destination_city)
    print("PREDICTION:", prediction)
    return render_template(
        'index.html',
        prediction=round(prediction, 2)
    )
# Run the application

if __name__ == "__main__":
    app.run(debug=True)