PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Sale;
DROP TABLE IF EXISTS TestDrive;
DROP TABLE IF EXISTS Inventory;
DROP TABLE IF EXISTS CarType;
DROP TABLE IF EXISTS User;

CREATE TABLE User (
    user_id INTEGER PRIMARY KEY,
    user_first_name TEXT,
    user_last_name TEXT,
    user_email TEXT UNIQUE,
    user_password_hash TEXT,
    user_role TEXT
);

CREATE TABLE CarType (
    car_type_id INTEGER PRIMARY KEY,
    car_type_body_style TEXT UNIQUE
);

CREATE TABLE Inventory (
    inventory_car_id INTEGER PRIMARY KEY,
    car_type_id INTEGER,
    inventory_car_vin TEXT UNIQUE,
    inventory_car_make TEXT,
    inventory_car_model TEXT,
    inventory_car_year INTEGER,
    inventory_car_mileage INTEGER,
    inventory_car_price REAL,
    inventory_car_status TEXT,
    FOREIGN KEY (car_type_id) REFERENCES CarType(car_type_id)
);

CREATE TABLE TestDrive (
    test_drive_id INTEGER PRIMARY KEY,
    inventory_car_id INTEGER,
    customer_id INTEGER,
    sales_rep_id INTEGER,
    test_drive_scheduled_time TEXT,
    test_drive_status TEXT,
    FOREIGN KEY (inventory_car_id) REFERENCES Inventory(inventory_car_id),
    FOREIGN KEY (customer_id) REFERENCES User(user_id),
    FOREIGN KEY (sales_rep_id) REFERENCES User(user_id)
);

CREATE TABLE Sale (
    sale_id INTEGER PRIMARY KEY,
    inventory_car_id INTEGER UNIQUE,
    customer_id INTEGER,
    sales_rep_id INTEGER,
    sale_price REAL,
    sale_payment_type TEXT,
    sale_date TEXT,
    FOREIGN KEY (inventory_car_id) REFERENCES Inventory(inventory_car_id),
    FOREIGN KEY (customer_id) REFERENCES User(user_id),
    FOREIGN KEY (sales_rep_id) REFERENCES User(user_id)
);