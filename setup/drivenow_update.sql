ALTER TABLE Inventory ADD COLUMN inventory_car_color TEXT;

ALTER TABLE Sale ADD COLUMN sale_down_payment REAL;
ALTER TABLE Sale ADD COLUMN sale_monthly_payment REAL;
ALTER TABLE Sale ADD COLUMN sale_term_months INTEGER;