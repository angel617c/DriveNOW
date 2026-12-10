BEGIN TRANSACTION;

-- 1. Ensure common body styles exist
INSERT OR IGNORE INTO CarType (car_type_body_style) VALUES
    ('Sedan'),
    ('SUV'),
    ('Truck'),
    ('Coupe'),
    ('Hatchback'),
    ('Convertible'),
    ('Minivan');

-- 2. Insert 18 vehicles into Inventory (including inventory_car_color)
INSERT OR IGNORE INTO Inventory (
    car_type_id,
    inventory_car_vin,
    inventory_car_make,
    inventory_car_model,
    inventory_car_year,
    inventory_car_mileage,
    inventory_car_price,
    inventory_car_status,
    inventory_car_color
)
VALUES
    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Sedan'),
     '1HGCV1F34LA010001', 'Honda', 'Accord', 2022, 24500, 23900.00, 'Available', 'Midnight Blue'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Sedan'),
     '4T1G11AK5NU010002', 'Toyota', 'Camry', 2023, 18200, 25450.00, 'Available', 'Pearl White'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Sedan'),
     '5YJ3E1EA8NF010003', 'Tesla', 'Model 3', 2022, 19800, 29900.00, 'Available', 'Obsidian Black'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Sedan'),
     '3VW2B7BU9PM010004', 'Volkswagen', 'Jetta', 2023, 15400, 20800.00, 'Available', 'Platinum Gray'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'SUV'),
     '5XYP64HC1NG010005', 'Kia', 'Telluride', 2022, 28900, 34500.00, 'Available', 'Wolf Gray'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'SUV'),
     '2T3P1RFV4NW010006', 'Toyota', 'RAV4', 2023, 14100, 28750.00, 'Available', 'Magnetic Gray'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'SUV'),
     '7FARW2H58NE010007', 'Honda', 'CR-V', 2022, 22300, 26800.00, 'Available', 'Canyon River Blue'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'SUV'),
     '1FM5K8D89NGA10008', 'Ford', 'Explorer', 2022, 31200, 31900.00, 'Available', 'Agate Black'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'SUV'),
     'KM8R74DF1PU010009', 'Hyundai', 'Palisade', 2023, 12700, 36900.00, 'Available', 'Hyper White'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Truck'),
     '1FTFW1E84NFA10010', 'Ford', 'F-150', 2022, 26400, 37500.00, 'Available', 'Iconic Silver'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Truck'),
     '3GTU9EED7NG010011', 'GMC', 'Sierra 1500', 2022, 23100, 39200.00, 'Available', 'Onyx Black'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Truck'),
     '3TMCZ5AN8NM010012', 'Toyota', 'Tacoma', 2022, 21900, 33800.00, 'Available', 'Army Green'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Coupe'),
     '1FA6P8CF6N5010013', 'Ford', 'Mustang', 2022, 16500, 31400.00, 'Available', 'Race Red'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Coupe'),
     'WBA53AK05NC010014', 'BMW', '230i', 2022, 17900, 32900.00, 'Available', 'Alpine White'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Hatchback'),
     'JTDKN3DU5N0010015', 'Toyota', 'Prius', 2022, 25600, 23200.00, 'Available', 'Supersonic Red'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Hatchback'),
     'KNDJ23AU4N7010016', 'Kia', 'Soul', 2022, 19200, 18400.00, 'Available', 'Steel Gray'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Convertible'),
     'JM1NDAM71N0010017', 'Mazda', 'MX-5 Miata', 2022, 11400, 27600.00, 'Available', 'Soul Red Crystal'),

    ((SELECT car_type_id FROM CarType WHERE car_type_body_style = 'Minivan'),
     '5FNRL6H76NB010018', 'Honda', 'Odyssey', 2022, 27800, 32500.00, 'Available', 'Modern Steel');

COMMIT;