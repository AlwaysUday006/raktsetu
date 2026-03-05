import sqlite3
import random

# Configuration
DB_NAME = "database.db"

# Sample Data - Maharashtra, Madhya Pradesh, Gujarat
CITIES = [
    # Maharashtra
    {"name": "Mumbai, MH", "lat": 19.0760, "lon": 72.8777},
    {"name": "Pune, MH", "lat": 18.5204, "lon": 73.8567},
    {"name": "Nashik, MH", "lat": 19.9975, "lon": 73.7898},
    {"name": "Nagpur, MH", "lat": 21.1458, "lon": 79.0882},
    {"name": "Aurangabad, MH", "lat": 19.8762, "lon": 75.3433},
    {"name": "Solapur, MH", "lat": 17.6599, "lon": 75.9064},
    {"name": "Kolhapur, MH", "lat": 16.7050, "lon": 74.2433},
    {"name": "Amravati, MH", "lat": 20.9320, "lon": 77.7523},
    {"name": "Jalgaon, MH", "lat": 21.0077, "lon": 75.5626},
    {"name": "Satara, MH", "lat": 17.6805, "lon": 73.9803},
    {"name": "Nanded, MH", "lat": 19.1628, "lon": 77.3171},
    {"name": "Dhule, MH", "lat": 20.9042, "lon": 74.7749},
    # Madhya Pradesh
    {"name": "Indore, MP", "lat": 22.7196, "lon": 75.8577},
    {"name": "Bhopal, MP", "lat": 23.2599, "lon": 77.4126},
    {"name": "Gwalior, MP", "lat": 26.2124, "lon": 78.1772},
    {"name": "Jabalpur, MP", "lat": 23.1815, "lon": 79.9864},
    {"name": "Ujjain, MP", "lat": 23.1760, "lon": 75.7885},
    {"name": "Sagar, MP", "lat": 23.8388, "lon": 78.7378},
    {"name": "Ratlam, MP", "lat": 23.3315, "lon": 75.0367},
    {"name": "Rewa, MP", "lat": 24.5362, "lon": 81.3037},
    {"name": "Dewas, MP", "lat": 22.9623, "lon": 76.0508},
    # Gujarat
    {"name": "Ahmedabad, GJ", "lat": 23.0225, "lon": 72.5714},
    {"name": "Surat, GJ", "lat": 21.1702, "lon": 72.8311},
    {"name": "Vadodara, GJ", "lat": 22.3072, "lon": 73.1812},
    {"name": "Rajkot, GJ", "lat": 22.3039, "lon": 70.8022},
    {"name": "Bhavnagar, GJ", "lat": 21.7645, "lon": 72.1519},
    {"name": "Junagadh, GJ", "lat": 21.5222, "lon": 70.4579},
    {"name": "Gandhinagar, GJ", "lat": 23.2156, "lon": 72.6369},
    {"name": "Anand, GJ", "lat": 22.5645, "lon": 72.9289},
    {"name": "Mehsana, GJ", "lat": 23.5880, "lon": 72.3693}
]

BLOOD_GROUPS = ["A+", "A+", "A-", "B+", "B+", "B-", "AB+", "AB-", "O+", "O+", "O-"] # Weighted slightly for +, common groups

FIRST_NAMES = [
    "Rahul", "Amit", "Rohit", "Anjali", "Sneha", "Karan", "Neha", "Sanjay", "Priya", "Arjun",
    "Vikram", "Deepak", "Manish", "Sunita", "Rajesh", "Pooja", "Sandeep", "Kavita", "Rohan", "Meera",
    "Abhishek", "Ritu", "Manoj", "Ishita", "Kunal", "Preeti", "Alok", "Nisha", "Gaurav", "Swati"
]

LAST_NAMES = [
    "Sharma", "Patel", "Verma", "Patil", "Joshi", "Mehta", "Gupta", "Kulkarni", "Desai", "Singh",
    "Malhotra", "Reddy", "Nair", "Iyer", "Pandey", "Saxena", "Chauhan", "Pillai", "Dutta", "Kapoor",
    "Mishra", "Gupta", "Deshmukh", "Hegde", "Bansal", "Tiwari", "Yadav", "Shah", "Gaikwad", "Rao"
]

def seed_database():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # 1. Clear existing data
    c.execute("DELETE FROM donors")
    
    # 2. Insert 60 realistic donors
    for i in range(60):
        fname = random.choice(FIRST_NAMES)
        lname = random.choice(LAST_NAMES)
        name = f"{fname} {lname}"
        
        blood = random.choice(BLOOD_GROUPS)
        city_info = random.choice(CITIES)
        
        city = city_info["name"]
        lat = city_info["lat"] + random.uniform(-0.03, 0.03) # Local variation
        lon = city_info["lon"] + random.uniform(-0.03, 0.03)
        
        email = f"{fname.lower()}.{lname.lower()}{random.randint(10,99)}@example.com"
        phone = f"+91 {random.randint(7, 9)}{random.randint(0, 9)}{random.randint(100, 999)} {random.randint(10000, 99999)}"
        address = f"Sector {random.randint(1, 25)}, House No. {random.randint(1, 500)}"
        occupation = random.choice(["Software Engineer", "High School Teacher", "Sales Manager", "Local Business", "University Student", "Freelance Artist", "Medical Professional", "Banker"])
        donated_before = random.choice(["Yes", "Yes", "No"]) # More donors often say yes
        dob = f"{random.randint(1980, 2005)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
        gender = random.choice(["Male", "Female", "Male", "Female", "Other"])
        last_donation = f"2024-{random.randint(1, 5):02d}-{random.randint(1, 28):02d}" if donated_before == "Yes" else ""

        username = f"{fname.lower()}{random.randint(100, 999)}"
        password = f"{fname.lower()}123"

        c.execute('''INSERT INTO donors 
                     (username, password, name, blood, city, lat, lon, email, phone, address, occupation, donated_before, dob, gender, last_donation) 
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  (username, password, name, blood, city, lat, lon, email, phone, address, occupation, donated_before, dob, gender, last_donation))

    conn.commit()
    conn.close()
    print("Sample donor database generated successfully")

if __name__ == "__main__":
    seed_database()
