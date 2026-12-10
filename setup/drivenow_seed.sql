PRAGMA foreign_keys = ON;

INSERT INTO User (
    user_first_name,
    user_last_name,
    user_email,
    user_password_hash,
    user_role
) VALUES
    ('Customer', 'One', 'customer.one@email.com', 'pw_hash_0', 'Customer'),
    ('SalesRep', 'One', 'salesrep.one@email.com', 'pw_hash_1', 'SalesRep');

INSERT INTO CarType (car_type_body_style)
VALUES
    ('Sedan'),
    ('SUV'),
    ('Truck');

INSERT INTO Inventory (
    car_type_id,
    inventory_car_vin,
    inventory_car_make,
    inventory_car_model,
    inventory_car_year,
    inventory_car_mileage,
    inventory_car_price,
    inventory_car_status
) VALUES
    (1, '1HGCM82633A004352', 'Honda', 'Accord', 2022, 24500, 21500.00, 'Available'),
    (2, '5XYP34A10NG112233', 'Kia', 'Telluride', 2023, 15200, 34900.00, 'Available'),
    (3, '1FTFW1E84NFA98765', 'Ford', 'F-150', 2021, 38900, 29800.00, 'Sold');

INSERT INTO TestDrive (
    inventory_car_id,
    customer_id,
    sales_rep_id,
    test_drive_scheduled_time,
    test_drive_status
) VALUES
    (1, 1, 2, '2026-12-05 14:00', 'Scheduled'),
    (2, 1, 2, '2026-12-06 11:30', 'Completed');

INSERT INTO Sale (
    inventory_car_id,
    customer_id,
    sales_rep_id,
    sale_price,
    sale_payment_type,
    sale_date
) VALUES
    (3, 1, 2, 29800.00, 'Finance', '2026-12-01');