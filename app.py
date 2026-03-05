from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
import math
import secrets
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "super_secret_raktsetu_key_2026")

# Create database
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    # Donors table with username and availability linking
    # Columns: id, username, password, name, blood, city, lat, lon, email, phone...
    c.execute('''CREATE TABLE IF NOT EXISTS donors
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 username TEXT UNIQUE,
                 password TEXT,
                 name TEXT,
                 blood TEXT,
                 city TEXT,
                 lat REAL,
                 lon REAL,
                 email TEXT,
                 phone TEXT,
                 address TEXT,
                 occupation TEXT,
                 donated_before TEXT,
                 dob TEXT,
                 gender TEXT,
                 last_donation TEXT,
                 availability TEXT DEFAULT 'Active')''')

    # Unified requests table
    c.execute('''CREATE TABLE IF NOT EXISTS requests
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 
                 username TEXT,
                 blood_group TEXT,
                 location TEXT,
                 latitude REAL,
                 longitude REAL,
                 urgency TEXT,
                 status TEXT DEFAULT 'Searching',
                 timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')

    # Donation history table
    c.execute('''CREATE TABLE IF NOT EXISTS donation_history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 donor_username TEXT,
                 donor_name TEXT,
                 receiver_username TEXT,
                 receiver_name TEXT,
                 blood_group TEXT,
                 location TEXT,
                 donation_date DATETIME DEFAULT CURRENT_TIMESTAMP)''')

    # Pre-seed existing users into donors table if they don't exist
    users = [
        ("ashwini123", "ashwini321", "Ashwini Kumar", "B+", "Mumbai", 19.0760, 72.8777),
        ("isha123", "isha321", "Isha Sharma", "B+", "Pune", 18.5204, 73.8567)
    ]
    for uname, pwd, name, b, city, lat, lon in users:
        c.execute("INSERT OR IGNORE INTO donors (username, password, name, blood, city, lat, lon) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (uname, pwd, name, b, city, lat, lon))
        # Step 2: Ensure existing users have B+ blood group and are Active for matching
        c.execute("UPDATE donors SET blood='B+', availability='Active' WHERE username=?", (uname,))

    # Step 1: Clear existing request data
    c.execute("DELETE FROM requests")
    c.execute("DELETE FROM donation_history")

    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

init_db()


# Login Page (Root)
@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        login_type = request.form.get("login_type")
        
        # Unified User Authentication
        if login_type == "user":
            conn = get_db_connection()
            c = conn.cursor()
            c.execute("SELECT username FROM donors WHERE username=? AND password=?", (username, password))
            user = c.fetchone()
            conn.close()
            
            if user:
                session["user_logged_in"] = True
                session["username"] = user[0]
                return redirect(url_for("dashboard"))
            else:
                error = "Invalid user credentials. Please check your username and password."
        
        # Admin Authentication
        elif login_type == "admin":
            if username == "Admin" and password == "blood2026":
                session["admin_logged_in"] = True
                session["username"] = "Admin"
                return redirect(url_for("admin_dashboard"))
            else:
                error = "Invalid admin credentials. Access denied."
                
    return render_template("login.html", error=error)


# Dashboard
@app.route("/dashboard")
def dashboard():
    if not session.get("user_logged_in"):
        return redirect(url_for("login"))
    
    username = session.get("username")
    conn = get_db_connection()
    c = conn.cursor()
    
    # 1. Get User Donor Profile
    c.execute("SELECT blood, availability, lat, lon FROM donors WHERE username=?", (username,))
    donor_profile = c.fetchone()
    
    user_blood = donor_profile['blood'] if donor_profile else "N/A"
    availability = donor_profile['availability'] if donor_profile else "Inactive"
    user_lat = donor_profile['lat'] if donor_profile else None
    user_lon = donor_profile['lon'] if donor_profile else None

    # 2. My Blood Requests
    c.execute("SELECT blood_group, location, timestamp, status, urgency FROM requests WHERE username=? ORDER BY timestamp DESC", (username,))
    my_requests = [dict(row) for row in c.fetchall()]

    # 3. Pending Requests (Nearby) - Matching logic from Step 8
    pending_requests = []
    if availability == "Active" and user_blood != "N/A":
        # Filter: request.username != current_user AND request.blood_group == current_user_blood_group
        c.execute("SELECT id, username, blood_group, location, latitude, longitude, urgency, timestamp FROM requests WHERE blood_group=? AND status='Searching' AND username!=?", 
                  (user_blood, username))
        for row in c.fetchall():
            dist = None
            if user_lat and user_lon and row['latitude'] and row['longitude']:
                dist = haversine_distance(user_lat, user_lon, row['latitude'], row['longitude'])
            
            # Distance is calculated but showing for all matching blood groups as per Step 3/4
            pending_requests.append({
                "id": row['id'],
                "requester": row['username'],
                "blood_group": row['blood_group'],
                "location": row['location'],
                "urgency": row['urgency'],
                "timestamp": row['timestamp'],
                "distance": round(dist, 1) if dist else "N/A"
            })

    # 4. Completed Donations
    c.execute("SELECT donor_name as donor, receiver_name as receiver, blood_group as blood, location, donation_date as date FROM donation_history WHERE donor_username=? OR receiver_username=? ORDER BY donation_date DESC", 
              (username, username))
    donation_history = [dict(row) for row in c.fetchall()]

    conn.close()
    return render_template("dashboard.html", 
                           username=username, 
                           my_requests=my_requests, 
                           pending_requests=pending_requests,
                           availability=availability,
                           blood_group=user_blood,
                           history=donation_history)


@app.route("/toggle-availability")
def toggle_availability():
    if not session.get("user_logged_in"):
        return redirect(url_for("login"))
    
    username = session.get("username")
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT availability FROM donors WHERE username=?", (username,))
    row = c.fetchone()
    if row:
        new_status = "Inactive" if row['availability'] == "Active" else "Active"
        c.execute("UPDATE donors SET availability=? WHERE username=?", (new_status, username))
        conn.commit()
    conn.close()
    return redirect(url_for("dashboard"))


@app.route("/respond-request/<int:req_id>")
def respond_request(req_id):
    if not session.get("user_logged_in"):
        return redirect(url_for("login"))
    
    username = session.get("username")
    conn = get_db_connection()
    c = conn.cursor()
    
    # Get request details
    c.execute("SELECT username, blood_group, location FROM requests WHERE id=?", (req_id,))
    req = c.fetchone()
    
    # Get donor details
    c.execute("SELECT name FROM donors WHERE username=?", (username,))
    donor = c.fetchone()
    
    if req and donor:
        receiver_username = req['username']
        blood = req['blood_group']
        loc = req['location']
        donor_name = donor['name']
        
        # Get receiver name
        c.execute("SELECT name FROM donors WHERE username=?", (receiver_username,))
        receiver = c.fetchone()
        receiver_name = receiver['name'] if receiver else receiver_username
        
        # Mark request as Accepted
        c.execute("UPDATE requests SET status='Accepted' WHERE id=?", (req_id,))
        
        # Add to donation history
        c.execute("INSERT INTO donation_history (donor_username, donor_name, receiver_username, receiver_name, blood_group, location) VALUES (?,?,?,?,?,?)",
                  (username, donor_name, receiver_username, receiver_name, blood, loc))
        
        conn.commit()
    
    conn.close()
    return redirect(url_for("dashboard"))


# Admin Dashboard
@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))
        
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM donors")
    donor_count = c.fetchone()[0]
    
    c.execute("SELECT donor_name as donor, receiver_name as receiver, blood_group as blood, location, donation_date as date FROM donation_history ORDER BY donation_date DESC")
    history = [dict(row) for row in c.fetchall()]
    conn.close()
    
    return render_template("admin_dashboard.html", donor_count=donor_count, history=history)


# Register donor (Public)
@app.route("/register", methods=["GET","POST"])
def register():
    # Registration remains public
    if request.method == "POST":
        firstname = request.form["firstname"]
        lastname = request.form["lastname"]
        name = firstname + " " + lastname
        blood = request.form["blood"]
        city = request.form["city"]
        lat = request.form["lat"]
        lon = request.form["lon"]
        username = request.form["username"]
        password = request.form["password"]
        
        email = request.form.get("email", "")
        phone = request.form.get("phone", "")
        address = request.form.get("address", "")
        occupation = request.form.get("occupation", "")
        donated_before = request.form.get("donated_before", "No")
        dob = request.form.get("dob", "")
        gender = request.form.get("gender", "")
        last_donation = request.form.get("last_donation", "")

        conn = get_db_connection()
        c = conn.cursor()
        c.execute("INSERT INTO donors (username,password,name,blood,city,lat,lon,email,phone,address,occupation,donated_before,dob,gender,last_donation) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (username,password,name,blood,city,lat,lon,email,phone,address,occupation,donated_before,dob,gender,last_donation))
        conn.commit()
        conn.close()

        # Redirect to home with a success flag
        return redirect(url_for("login", registered=True))

    return render_template("register.html")




# Admin Donor Records (Protected)
@app.route("/admin/donors")
def admin_donors():
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM donors")
    data = [dict(row) for row in c.fetchall()]
    conn.close()

    return render_template("admin_donors.html", donors=data)


# Global Logout
@app.route("/logout")
def logout():
    session.clear() # Clear both user and admin sessions
    return redirect(url_for("login"))


# Legacy Donor Redirect
@app.route("/donors")
def donors_redirect():
    return redirect(url_for("login"))


# Haversine Distance Formula
def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Earth radius in kilometers
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2)**2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2)**2)
    c = 2 * math.asin(math.sqrt(a))
    return R * c


# Request blood
@app.route("/request", methods=["GET", "POST"])
def request_blood():
    if not session.get("user_logged_in") and not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    result = None
    if request.method == "POST":
        blood = request.form["blood"]
        city = request.form["city"]
        urgency = request.form.get("urgency", "Normal")
        try:
            user_lat = float(request.form["lat"])
            user_lon = float(request.form["lon"])
        except (KeyError, ValueError, TypeError):
            user_lat = None
            user_lon = None

        conn = get_db_connection()
        c = conn.cursor()

        # Save to request history
        if session.get("user_logged_in"):
            c.execute("INSERT INTO requests (username, blood_group, location, latitude, longitude, urgency, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                      (session.get("username"), blood, city, user_lat, user_lon, urgency, "Searching"))
            conn.commit()

        # Get all donors of matching blood group who are ACTIVE
        c.execute("SELECT * FROM donors WHERE blood=? AND availability='Active'", (blood,))
        rows = c.fetchall()
        conn.close()

        donors_with_distance = []
        for row in rows:
            dist = None
            if user_lat is not None and user_lon is not None and row['lat'] is not None and row['lon'] is not None:
                dist = haversine_distance(user_lat, user_lon, row['lat'], row['lon'])
            
            donor_data = {
                "id": row['id'],
                "name": row['name'],
                "blood": row['blood'],
                "city": row['city'],
                "lat": row['lat'],
                "lon": row['lon'],
                "phone": row['phone'],
                "distance": round(dist, 2) if dist is not None else "N/A"
            }
            donors_with_distance.append(donor_data)

        # Rank by shortest distance
        if user_lat is not None:
            donors_with_distance.sort(key=lambda x: (x["distance"] if isinstance(x["distance"], (int, float)) else float('inf')))

        result = donors_with_distance

    return render_template("request.html", result=result)

@app.route("/contact-donor/<int:donor_id>")
def contact_donor(donor_id):
    if not session.get("user_logged_in") and not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT name, blood, city FROM donors WHERE id=?", (donor_id,))
    donor = c.fetchone()
    conn.close()

    if not donor:
        return redirect(url_for("request_blood"))

    donor_data = {
        "id": donor_id,
        "name": donor['name'],
        "blood": donor['blood'],
        "city": donor['city']
    }
    return render_template("contact_donor.html", donor=donor_data)


@app.route("/bloodbanks")
def bloodbanks():
    banks_data = {
        "Maharashtra": [
            {
                "name": "Indian Red Cross Society",
                "city": "Mumbai",
                "address": "AWMH, 8th floor, 1877, Dr. Anand Rao Nair Road, Red Cross St, Mumbai Central, Mumbai, Maharashtra 400011",
                "phone": "+91 91678 63813",
                "rating": 4.7,
                "reviews": 119
            },
            {
                "name": "Jankalyan Blood Centre",
                "city": "Pune",
                "address": "1003, Saras Baug Rd, near Hotel Natraj, Dadawadi, Shukrawar Peth, Pune, Maharashtra 411002",
                "phone": "+91 20 2444 9527",
                "rating": 4.5,
                "reviews": 185
            },
            {
                "name": "Dr Hedgewar Blood Bank",
                "city": "Nagpur",
                "address": "184 2, Baji Prabhu Deshpande Chowk, Dharampeth Extension, Shivaji Nagar, Nagpur, Maharashtra 440010",
                "phone": "+91 99224 07171",
                "rating": 4.6,
                "reviews": 60
            }
        ],
        "Madhya Pradesh": [
            {
                "name": "Suyash Hospital Blood Bank",
                "city": "Indore",
                "address": "5/1, AB Rd, opp. MGM Medical College, Residency Area, Indore, Madhya Pradesh 452001",
                "phone": "+91 731 256 7955",
                "rating": 4.9,
                "reviews": 182
            },
            {
                "name": "Indian Red Cross Society",
                "city": "Bhopal",
                "address": "MP State Branch Red Cross Bhawan, Shivaji Nagar, Bhopal, Madhya Pradesh 462011",
                "phone": "+91 755 255 2475",
                "rating": 3.5,
                "reviews": 136
            }
        ],
        "Gujarat": [
            {
                "name": "PRATHAMA Blood Centre",
                "city": "Ahmedabad",
                "address": "Dr C V Raman Road, Jivraj Mehta Hospital Rd, Vasna Telephone Exchange, Vasna, Ahmedabad, Gujarat 380007",
                "phone": "+91 79 2660 0101",
                "rating": 4.1,
                "reviews": 219
            },
            {
                "name": "Red Cross Blood Bank",
                "city": "Surat",
                "address": "5, Kalpana Society-2, Adajan Road, Nr Shivam Hotel, Opp Suzuki Showroom, Krishna Nagar Society, Adajan, Surat, Gujarat 395009",
                "phone": "+91 90546 37081",
                "rating": 4.4,
                "reviews": 11
            }
        ]
    }
    return render_template("bloodbanks.html", states=banks_data)


if __name__ == "__main__":
    app.run(debug=True)