UPDATE Inventory
SET inventory_car_color = 'Silver'
WHERE inventory_car_vin = '1HGCM82633A004352';

UPDATE Inventory
SET inventory_car_color = 'Black'
WHERE inventory_car_vin = '5XYP34A10NG112233';

UPDATE Inventory
SET inventory_car_color = 'Blue'
WHERE inventory_car_vin = '1FTFW1E84NFA98765';

UPDATE Sale
SET
    sale_down_payment = 4600.00,
    sale_monthly_payment = 700.00,
    sale_term_months = 36
WHERE inventory_car_id = 3
  AND sale_date = '2026-12-01';