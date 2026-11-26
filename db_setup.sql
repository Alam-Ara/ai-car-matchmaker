-- Create Database
CREATE DATABASE IF NOT EXISTS car_matchmaker;
USE car_matchmaker;

-- Create car_listings table
CREATE TABLE IF NOT EXISTS car_listings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    model VARCHAR(100) NOT NULL,
    price INT NOT NULL, -- total purchase price or monthly rental price
    type VARCHAR(50) NOT NULL, -- SUV, Sedan, Coupe, Convertible
    intent VARCHAR(10) NOT NULL, -- buy, rent
    availability_date DATE NOT NULL,
    source VARCHAR(100) NOT NULL -- dealership, rental_agency
);

-- Create session_states table
CREATE TABLE IF NOT EXISTS session_states (
    session_id VARCHAR(100) PRIMARY KEY,
    intent VARCHAR(10) NULL,
    budget INT NULL,
    car_type VARCHAR(50) NULL,
    target_date DATE NULL,
    conversation_history TEXT NULL
);

-- Seed car_listings
TRUNCATE TABLE car_listings;

INSERT INTO car_listings (model, price, type, intent, availability_date, source) VALUES
-- Buy Listings (Dealership)
('BMW 330i Sedan', 45000, 'Sedan', 'buy', '2026-08-01', 'BMW of North America'),
('BMW M3 Competition', 82000, 'Sedan', 'buy', '2026-08-15', 'BMW Performance Center'),
('BMW X5 xDrive40i', 67500, 'SUV', 'buy', '2026-08-05', 'BMW of North America'),
('BMW X3 xDrive30i', 49000, 'SUV', 'buy', '2026-09-01', 'BMW Munich Dealership'),
('BMW i4 eDrive40', 57000, 'Sedan', 'buy', '2026-08-20', 'BMW EV Hub'),
('BMW iX xDrive50', 87000, 'SUV', 'buy', '2026-10-01', 'BMW EV Hub'),
('BMW M4 Coupe', 79000, 'Coupe', 'buy', '2026-08-10', 'BMW Performance Center'),
('BMW Z4 Roadster', 54000, 'Convertible', 'buy', '2026-08-25', 'BMW Convertible World'),
('BMW 530i Sedan', 58000, 'Sedan', 'buy', '2026-09-15', 'BMW of North America'),
('BMW 8 Series Coupe', 90000, 'Coupe', 'buy', '2026-08-02', 'BMW Luxury Elite'),
('BMW X7 xDrive40i', 82000, 'SUV', 'buy', '2026-11-01', 'BMW Luxury Elite'),
('BMW M850i Convertible', 105000, 'Convertible', 'buy', '2026-09-01', 'BMW Luxury Elite'),
('BMW 228i Gran Coupe', 38000, 'Sedan', 'buy', '2026-08-01', 'BMW Entry Sales'),
('BMW 430i Coupe', 48000, 'Coupe', 'buy', '2026-08-12', 'BMW of North America'),
('BMW X1 xDrive28i', 40500, 'SUV', 'buy', '2026-08-18', 'BMW Entry Sales'),
('Mercedes-Benz C300 Sedan', 46000, 'Sedan', 'buy', '2026-08-05', 'Mercedes Elite Benz'),
('Mercedes-Benz GLC 300', 49000, 'SUV', 'buy', '2026-09-10', 'Mercedes Elite Benz'),
('Audi A4 Sedan', 43000, 'Sedan', 'buy', '2026-08-08', 'Audi Premium Center'),
('Porsche 911 Carrera', 115000, 'Coupe', 'buy', '2026-09-20', 'Porsche Stuttgart Center'),

-- Rent Listings (Rental Agency)
('BMW 330i Sedan (Rental)', 650, 'Sedan', 'rent', '2026-08-01', 'Enterprise BMW Fleet'),
('BMW 530i Sedan (Rental)', 850, 'Sedan', 'rent', '2026-08-05', 'Hertz Prestige'),
('BMW X3 SUV (Rental)', 750, 'SUV', 'rent', '2026-08-02', 'Enterprise BMW Fleet'),
('BMW X5 SUV (Rental)', 1100, 'SUV', 'rent', '2026-08-15', 'Sixt Premium Rental'),
('BMW M4 Coupe (Rental)', 1500, 'Coupe', 'rent', '2026-09-01', 'Sixt Luxury Sports'),
('BMW i4 Sedan (Rental)', 950, 'Sedan', 'rent', '2026-08-10', 'Hertz Green Fleet'),
('BMW Z4 Roadster (Rental)', 1200, 'Convertible', 'rent', '2026-08-20', 'Sixt Premium Rental'),
('BMW iX SUV (Rental)', 1600, 'SUV', 'rent', '2026-09-15', 'Hertz Green Fleet'),
('BMW M8 Coupe (Rental)', 2500, 'Coupe', 'rent', '2026-10-01', 'Sixt Luxury Sports'),
('BMW X7 SUV (Rental)', 1800, 'SUV', 'rent', '2026-08-30', 'Hertz Prestige'),
('Tesla Model 3 (Rental)', 600, 'Sedan', 'rent', '2026-08-01', 'Sixt Green Fleet'),
('Audi Q5 SUV (Rental)', 780, 'SUV', 'rent', '2026-08-07', 'Enterprise Elite');
