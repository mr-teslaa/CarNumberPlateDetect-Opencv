from flask import Flask, render_template, request, redirect, url_for, flash
from flask_mail import Mail, Message
import mysql.connector

app = Flask(__name__)
app.secret_key = "your_secret_key"  # Needed for session management

# Hardcoded credentials for login
USER_CREDENTIALS = {"username": "admin@admin.com", "password": "admin"}

app.config["MAIL_SERVER"] = "live.smtp.mailtrap.io"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USERNAME"] = "api"
app.config["MAIL_PASSWORD"] = "8a0a7cd0a2ad0465a26cc8283c80fe53"
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USE_SSL"] = False

# Initialize the Mail extension
mail = Mail(app)


# MySQL database connection setup
def connect_to_db():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",  # Replace with your MySQL username
            password="",  # Replace with your MySQL password
            database="numberplates_speed",
        )
        return connection
    except mysql.connector.Error as err:
        print(f"Error connecting to database: {err}")
        return None


# Home page (Landing page)
@app.route("/")
def home():
    return render_template("index.html")


# Login page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if (
            username == USER_CREDENTIALS["username"]
            and password == USER_CREDENTIALS["password"]
        ):
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials, please try again!")
            return redirect(url_for("login"))
    return render_template("login.html")


# Dashboard page (after login)
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# Vehicle List page (Fetch data from DB)
@app.route("/vehicle_list")
def vehicle_list():
    connection = connect_to_db()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM my_data")
    vehicles = cursor.fetchall()
    cursor.close()
    connection.close()
    return render_template("vehicle_list.html", vehicles=vehicles)


# Fine page (Show fined vehicles)
@app.route("/fine")
def fine():
    connection = connect_to_db()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM my_data")  # Get all vehicles
    all_vehicles = cursor.fetchall()

    fines = []

    for vehicle in all_vehicles:
        # Extract speed value (assuming it's in the 6th column, index 5)
        speed_str = vehicle[5]  # Speed value in format '5.0 km/h' or just a float
        try:
            # If the speed is a string (e.g., '5.0 km/h'), remove " km/h" and convert to float
            if isinstance(speed_str, str):
                speed_value = float(speed_str.replace(" km/h", ""))
            else:
                # If the speed is already a float, use it directly
                speed_value = float(speed_str)
            # print("Speed value: ", speed_value)
            # Check if the speed exceeds the fine threshold (e.g., 5.0 km/h)
            if speed_value > 5.0:
                print(f"Speed {speed_value} exceeds fine threshold")
                fines.append(vehicle)
        except ValueError:
            # If there's an issue with the speed format, skip this entry
            continue

    cursor.close()
    connection.close()

    return render_template("fine.html", fines=fines)


###########################################
# START - SENDING EMAIL
###########################################
def send_email(vehicle_id, vehicle_number, speed):
    """Send an email when the 'Send email' button is clicked using Flask-Mail."""
    subject = "Vehicle Speed Limit Exceeded!"
    body = f"Warning: Your vehicle (ID: {vehicle_id}, Number: {vehicle_number}) has exceeded the speed limit. Current speed: {speed} km/h."

    try:
        msg = Message(
            subject=subject,
            body=body,
            sender=("Hossain Foysal", "foysalshuvoanam184@gmail.com"),
            recipients=["vetilem467@dfesc.com"],
        )  # Replace with recipient's email
        mail.send(msg)
        print("Email sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")


@app.route("/send_email/<int:vehicle_id>", methods=["POST"])
def send_email_route(vehicle_id):
    connection = connect_to_db()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM my_data WHERE id = %s", (vehicle_id,))
    vehicle = cursor.fetchone()

    if vehicle:
        vehicle_number = vehicle[5]  # Assuming vehicle number is stored in column 6
        speed = vehicle[6]  # Assuming speed is in column 7

        # Send the email using Flask-Mail
        send_email(vehicle_id, vehicle_number, speed)

    cursor.close()
    connection.close()

    return redirect(url_for("fine"))


###########################################
# END - SENDING EMAIL
###########################################


# About Us page
@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)
