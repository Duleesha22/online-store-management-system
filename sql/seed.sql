-- Optional sample data for local testing.
INSERT INTO categories (category_name, description)
VALUES
    ('Electronics', 'Electronic devices and accessories'),
    ('Books', 'Printed and digital books')
ON CONFLICT (category_name) DO NOTHING;

INSERT INTO products (product_name, description, price, stock_quantity, category_id)
SELECT 'Wireless Mouse', '2.4 GHz wireless mouse', 2500.00, 25, id
FROM categories WHERE category_name = 'Electronics'
ON CONFLICT DO NOTHING;

INSERT INTO products (product_name, description, price, stock_quantity, category_id)
SELECT 'Python Basics', 'Beginner programming book', 3200.00, 12, id
FROM categories WHERE category_name = 'Books'
ON CONFLICT DO NOTHING;
