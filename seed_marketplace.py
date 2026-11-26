import mysql.connector
from datetime import datetime, timedelta
import random

DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "1234"
}

def seed_database():
    # Connect without DB first to create DB
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS car_matchmaker;")
    conn.commit()
    cursor.close()
    conn.close()

    # Reconnect with DB
    DB_CONFIG_WITH_DB = DB_CONFIG.copy()
    DB_CONFIG_WITH_DB["database"] = "car_matchmaker"
    conn = mysql.connector.connect(**DB_CONFIG_WITH_DB)
    cursor = conn.cursor()

    # Drop existing tables to ensure clean update
    print("Dropping existing tables...")
    cursor.execute("DROP TABLE IF EXISTS bookings;")
    cursor.execute("DROP TABLE IF EXISTS session_states;")
    cursor.execute("DROP TABLE IF EXISTS car_listings;")
    conn.commit()

    # Recreate tables
    print("Creating tables...")
    cursor.execute("""
        CREATE TABLE car_listings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            brand VARCHAR(50) NOT NULL,
            category VARCHAR(50) NOT NULL,
            model VARCHAR(100) NOT NULL,
            price INT NOT NULL,
            type VARCHAR(50) NOT NULL, -- SUV, Sedan, Coupe, Convertible, Hatchback, Wagon, Minivan, Pickup, Hybrid, Electric
            intent VARCHAR(10) NOT NULL, -- buy, rent
            availability_date DATE NOT NULL,
            source VARCHAR(100) NOT NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE session_states (
            session_id VARCHAR(100) PRIMARY KEY,
            intent VARCHAR(10) NULL,
            budget INT NULL,
            car_type VARCHAR(50) NULL,
            target_date DATE NULL,
            selected_car_id INT NULL,
            customer_name VARCHAR(100) NULL,
            customer_email VARCHAR(100) NULL,
            customer_license VARCHAR(100) NULL,
            checkout_step VARCHAR(50) NULL DEFAULT 'none',
            conversation_history TEXT NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE bookings (
            booking_id INT AUTO_INCREMENT PRIMARY KEY,
            session_id VARCHAR(100) NOT NULL,
            car_id INT NOT NULL,
            customer_name VARCHAR(100) NOT NULL,
            customer_email VARCHAR(100) NOT NULL,
            customer_license VARCHAR(100) NOT NULL,
            payment_status VARCHAR(20) NOT NULL DEFAULT 'pending',
            confirmation_code VARCHAR(50) NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (car_id) REFERENCES car_listings(id) ON DELETE CASCADE
        );
    """)
    conn.commit()

    # Seeding data
    categories = ["SUV", "Sedan", "Coupe", "Convertible", "Hatchback", "Wagon", "Minivan", "Pickup", "Hybrid", "Electric"]
    brands = ["BMW", "Mercedes-Benz", "Audi", "Porsche", "Tesla", "Toyota", "Honda", "Ford", "Chevrolet", "Hyundai"]

    # Model name mapping dictionary for realistic data
    model_mappings = {
        ("BMW", "SUV"): "BMW X5 xDrive40i",
        ("BMW", "Sedan"): "BMW 330i Sedan",
        ("BMW", "Coupe"): "BMW 430i Coupe",
        ("BMW", "Convertible"): "BMW Z4 Roadster",
        ("BMW", "Hatchback"): "BMW 118i Hatchback",
        ("BMW", "Wagon"): "BMW 3 Series Touring",
        ("BMW", "Minivan"): "BMW 2 Series Active Tourer",
        ("BMW", "Pickup"): "BMW Utility Concept",
        ("BMW", "Hybrid"): "BMW XM Hybrid SUV",
        ("BMW", "Electric"): "BMW i4 eDrive40 EV",

        ("Mercedes-Benz", "SUV"): "Mercedes GLE 350",
        ("Mercedes-Benz", "Sedan"): "Mercedes C300 Sedan",
        ("Mercedes-Benz", "Coupe"): "Mercedes CLA 250 Coupe",
        ("Mercedes-Benz", "Convertible"): "Mercedes SL 43 Roadster",
        ("Mercedes-Benz", "Hatchback"): "Mercedes A200 Hatchback",
        ("Mercedes-Benz", "Wagon"): "Mercedes E-Class Estate",
        ("Mercedes-Benz", "Minivan"): "Mercedes V-Class Tourer",
        ("Mercedes-Benz", "Pickup"): "Mercedes X-Class Pickup",
        ("Mercedes-Benz", "Hybrid"): "Mercedes GLC 300e Hybrid",
        ("Mercedes-Benz", "Electric"): "Mercedes EQE Sedan EV",

        ("Audi", "SUV"): "Audi Q7 55 TFSI",
        ("Audi", "Sedan"): "Audi A4 Sedan",
        ("Audi", "Coupe"): "Audi A5 Coupe",
        ("Audi", "Convertible"): "Audi TT Roadster",
        ("Audi", "Hatchback"): "Audi A3 Sportback",
        ("Audi", "Wagon"): "Audi A6 Avant",
        ("Audi", "Minivan"): "Audi Multi-Concept",
        ("Audi", "Pickup"): "Audi Utility Concept",
        ("Audi", "Hybrid"): "Audi Q5 TFSI e Hybrid",
        ("Audi", "Electric"): "Audi e-tron GT EV",

        ("Porsche", "SUV"): "Porsche Cayenne",
        ("Porsche", "Sedan"): "Porsche Panamera",
        ("Porsche", "Coupe"): "Porsche 911 Carrera",
        ("Porsche", "Convertible"): "Porsche 718 Boxster",
        ("Porsche", "Hatchback"): "Porsche Macan Hatch",
        ("Porsche", "Wagon"): "Porsche Taycan Cross Turismo",
        ("Porsche", "Minivan"): "Porsche Shuttle Concept",
        ("Porsche", "Pickup"): "Porsche Trayback Utility",
        ("Porsche", "Hybrid"): "Porsche Cayenne E-Hybrid",
        ("Porsche", "Electric"): "Porsche Taycan EV",

        ("Tesla", "SUV"): "Tesla Model X",
        ("Tesla", "Sedan"): "Tesla Model 3",
        ("Tesla", "Coupe"): "Tesla Model S Plaid",
        ("Tesla", "Convertible"): "Tesla Roadster Concept",
        ("Tesla", "Hatchback"): "Tesla Model Y",
        ("Tesla", "Wagon"): "Tesla Cyberwagon",
        ("Tesla", "Minivan"): "Tesla Spacevan",
        ("Tesla", "Pickup"): "Tesla Cybertruck",
        ("Tesla", "Hybrid"): "Tesla Model 3 Long Range",
        ("Tesla", "Electric"): "Tesla Model Y Performance",

        ("Toyota", "SUV"): "Toyota RAV4",
        ("Toyota", "Sedan"): "Toyota Camry",
        ("Toyota", "Coupe"): "Toyota GR Supra",
        ("Toyota", "Convertible"): "Toyota MR2 Spyder",
        ("Toyota", "Hatchback"): "Toyota Corolla Hatch",
        ("Toyota", "Wagon"): "Toyota Prius v Wagon",
        ("Toyota", "Minivan"): "Toyota Sienna Minivan",
        ("Toyota", "Pickup"): "Toyota Hilux Pickup",
        ("Toyota", "Hybrid"): "Toyota Prius Hybrid",
        ("Toyota", "Electric"): "Toyota bZ4X EV",

        ("Honda", "SUV"): "Honda CR-V",
        ("Honda", "Sedan"): "Honda Accord",
        ("Honda", "Coupe"): "Honda Civic Coupe",
        ("Honda", "Convertible"): "Honda S2000 Roadster",
        ("Honda", "Hatchback"): "Honda Civic Hatch",
        ("Honda", "Wagon"): "Honda Accord Tourer",
        ("Honda", "Minivan"): "Honda Odyssey Minivan",
        ("Honda", "Pickup"): "Honda Ridgeline Pickup",
        ("Honda", "Hybrid"): "Honda Accord Hybrid",
        ("Honda", "Electric"): "Honda Prologue EV",

        ("Ford", "SUV"): "Ford Explorer",
        ("Ford", "Sedan"): "Ford Fusion Sedan",
        ("Ford", "Coupe"): "Ford Mustang GT",
        ("Ford", "Convertible"): "Ford Mustang Convertible",
        ("Ford", "Hatchback"): "Ford Focus Hatchback",
        ("Ford", "Wagon"): "Ford Focus Active Estate",
        ("Ford", "Minivan"): "Ford Transit Tourneo",
        ("Ford", "Pickup"): "Ford F-150 Lightning",
        ("Ford", "Hybrid"): "Ford Escape Hybrid",
        ("Ford", "Electric"): "Ford Mustang Mach-E EV",

        ("Chevrolet", "SUV"): "Chevrolet Tahoe",
        ("Chevrolet", "Sedan"): "Chevrolet Malibu",
        ("Chevrolet", "Coupe"): "Chevrolet Camaro",
        ("Chevrolet", "Convertible"): "Chevrolet Corvette Stingray",
        ("Chevrolet", "Hatchback"): "Chevrolet Bolt EV",
        ("Chevrolet", "Wagon"): "Chevrolet Cruze Wagon",
        ("Chevrolet", "Minivan"): "Chevrolet Express Passenger",
        ("Chevrolet", "Pickup"): "Chevrolet Silverado 1500",
        ("Chevrolet", "Hybrid"): "Chevrolet Volt Hybrid",
        ("Chevrolet", "Electric"): "Chevrolet Bolt EUV",

        ("Hyundai", "SUV"): "Hyundai Santa Fe",
        ("Hyundai", "Sedan"): "Hyundai Elantra",
        ("Hyundai", "Coupe"): "Hyundai Genesis Coupe",
        ("Hyundai", "Convertible"): "Hyundai Veloster Spyder",
        ("Hyundai", "Hatchback"): "Hyundai i30 Hatchback",
        ("Hyundai", "Wagon"): "Hyundai i30 Tourer Wagon",
        ("Hyundai", "Minivan"): "Hyundai Staria Minivan",
        ("Hyundai", "Pickup"): "Hyundai Santa Cruz Pickup",
        ("Hyundai", "Hybrid"): "Hyundai Tucson Hybrid",
        ("Hyundai", "Electric"): "Hyundai Ioniq 5 EV"
    }

    # Generate entries
    print("Generating and seeding 100 listings...")
    insert_query = """
        INSERT INTO car_listings (brand, category, model, price, type, intent, availability_date, source)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    base_date = datetime.now()
    
    # We loop over all combinations of brands and categories (10 x 10 = 100 listings)
    count = 0
    for brand in brands:
        for category in categories:
            # Model Name
            model_name = model_mappings.get((brand, category), f"{brand} {category}")
            
            # Determine buy/rent intent (alternating or logical)
            # Make sure we have a rich distribution of both
            intent = "rent" if (brands.index(brand) + categories.index(category)) % 2 == 0 else "buy"
            
            # Price setting based on intent
            if intent == "rent":
                # Rent is $400 - $2500 per month
                if category in ["Coupe", "Convertible", "Electric"]:
                    price = random.randint(1200, 2500)
                else:
                    price = random.randint(400, 1100)
            else:
                # Buy is $25,000 - $140,000
                if category in ["Coupe", "Convertible", "Electric"]:
                    price = random.randint(70000, 140000)
                else:
                    price = random.randint(25000, 65000)
                    
            # Availability date: staggered between available now and next 60 days
            days_offset = random.choice([0, 0, 0, 5, 10, 15, 20, 30, 45, 60])
            avail_date = (base_date + timedelta(days=days_offset)).strftime('%Y-%m-%d')
            
            # Dealer/Rental Source
            if intent == "rent":
                source = random.choice(["Enterprise Luxury Car Rental", "Hertz Prestige Fleet", "Sixt Premium Mobility", "Avis Signature Series"])
            else:
                source = random.choice([f"{brand} Direct Dealership", "CarMax Certified Premium", "AutoNation Elite Vehicles", "Hendrick Automotive Group"])
                
            cursor.execute(insert_query, (brand, category, model_name, price, category, intent, avail_date, source))
            count += 1

    conn.commit()
    print(f"Successfully seeded {count} cars into table 'car_listings'.")
    
    cursor.close()
    conn.close()

if __name__ == "__main__":
    seed_database()
