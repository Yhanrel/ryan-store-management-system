USE ryan_store_api;

INSERT IGNORE INTO ryan_sms_categories (name) VALUES
  ('Beverages'), ('Snacks'), ('Canned Goods'), ('Household'),
  ('Personal Care'), ('Rice & Grains'), ('Condiments'), ('Frozen Goods');

INSERT INTO ryan_sms_products (name, category_id, price, stock)
SELECT 'Bottled Water 500ml', c.id, 15.00, 50
FROM ryan_sms_categories c
WHERE c.name = 'Beverages'
  AND NOT EXISTS (SELECT 1 FROM ryan_sms_products p WHERE p.name = 'Bottled Water 500ml');

INSERT INTO ryan_sms_products (name, category_id, price, stock)
SELECT 'Potato Chips 60g', c.id, 25.00, 30
FROM ryan_sms_categories c
WHERE c.name = 'Snacks'
  AND NOT EXISTS (SELECT 1 FROM ryan_sms_products p WHERE p.name = 'Potato Chips 60g');

INSERT INTO ryan_sms_products (name, category_id, price, stock)
SELECT 'Canned Sardines 155g', c.id, 32.00, 24
FROM ryan_sms_categories c
WHERE c.name = 'Canned Goods'
  AND NOT EXISTS (SELECT 1 FROM ryan_sms_products p WHERE p.name = 'Canned Sardines 155g');

INSERT INTO ryan_sms_products (name, category_id, price, stock)
SELECT 'Rice 1kg', c.id, 58.00, 20
FROM ryan_sms_categories c
WHERE c.name = 'Rice & Grains'
  AND NOT EXISTS (SELECT 1 FROM ryan_sms_products p WHERE p.name = 'Rice 1kg');

INSERT INTO ryan_sms_stock_batches
  (product_id, batch_code, received_quantity, remaining_quantity, received_at, received_by_name)
SELECT p.id, CONCAT('SAMPLE-OPENING-', p.id), p.stock, p.stock, NOW(), 'Sample catalog seed'
FROM ryan_sms_products p
LEFT JOIN ryan_sms_stock_batches b
  ON b.product_id = p.id AND b.batch_code = CONCAT('SAMPLE-OPENING-', p.id)
WHERE p.name IN ('Bottled Water 500ml', 'Potato Chips 60g', 'Canned Sardines 155g', 'Rice 1kg')
  AND b.id IS NULL;

INSERT INTO ryan_sms_customers (name, contact, address)
SELECT 'Walk-in Customer Sample', '0000000000', NULL
WHERE NOT EXISTS (
  SELECT 1 FROM ryan_sms_customers WHERE contact = '0000000000' AND name = 'Walk-in Customer Sample'
);
