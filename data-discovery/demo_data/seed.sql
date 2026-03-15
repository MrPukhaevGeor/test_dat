CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(150),
    age INTEGER,
    city VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS orders (
    order_id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    product VARCHAR(200),
    amount NUMERIC(10,2),
    status VARCHAR(50),
    created_at DATE
);

CREATE TABLE IF NOT EXISTS products (
    product_id SERIAL PRIMARY KEY,
    name VARCHAR(200),
    category VARCHAR(100),
    price NUMERIC(10,2),
    stock INTEGER,
    sku VARCHAR(50)
);

INSERT INTO users (name, email, age, city) VALUES
    ('Alice Johnson', 'alice@example.com', 29, 'New York'),
    ('Bob Smith', 'bob@example.com', 34, 'Los Angeles'),
    ('Carol White', 'carol@example.com', 27, 'Chicago'),
    ('David Brown', 'david@example.com', 41, 'Houston'),
    ('Eva Green', 'eva@example.com', 23, 'Phoenix')
ON CONFLICT DO NOTHING;

INSERT INTO products (name, category, price, stock, sku) VALUES
    ('Laptop Pro 15', 'Electronics', 1299.99, 45, 'LP-15-2024'),
    ('Wireless Phone X', 'Electronics', 799.00, 120, 'WP-X-2024'),
    ('Noise Cancelling Headphones', 'Audio', 199.50, 88, 'NCH-2024'),
    ('27-inch Monitor', 'Electronics', 449.00, 32, 'MON-27-2024'),
    ('Mechanical Keyboard', 'Peripherals', 89.99, 200, 'MK-2024')
ON CONFLICT DO NOTHING;

INSERT INTO orders (user_id, product, amount, status, created_at) VALUES
    (1, 'Laptop Pro 15', 1299.99, 'delivered', '2024-01-15'),
    (2, 'Wireless Phone X', 799.00, 'shipped', '2024-01-16'),
    (1, 'Noise Cancelling Headphones', 199.50, 'pending', '2024-01-17'),
    (3, '27-inch Monitor', 449.00, 'delivered', '2024-01-18'),
    (4, 'Mechanical Keyboard', 89.99, 'cancelled', '2024-01-19')
ON CONFLICT DO NOTHING;
