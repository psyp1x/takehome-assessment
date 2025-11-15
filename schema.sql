-- Create categories table with hierarchy
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    parent_id INTEGER REFERENCES categories(id)
);

-- Create products table
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(id)
);

-- Insert categories
-- Root: All Products (id 1)
INSERT INTO categories (name, parent_id) VALUES ('All Products', NULL);

-- Bakery (id 2)
INSERT INTO categories (name, parent_id) VALUES ('Bakery', 1);

-- Bread (id 3)
INSERT INTO categories (name, parent_id) VALUES ('Bread', 2);

-- Cookies (id 4)
INSERT INTO categories (name, parent_id) VALUES ('Cookies', 2);

-- Produce (id 5)
INSERT INTO categories (name, parent_id) VALUES ('Produce', 1);

-- Fruits (id 6)
INSERT INTO categories (name, parent_id) VALUES ('Fruits', 5);

-- Vegetables (id 7)
INSERT INTO categories (name, parent_id) VALUES ('Vegetables', 5);

-- Insert products
-- Bread category (3)
INSERT INTO products (name, price, category_id) VALUES ('Wheat Bread', 2.00, 3);
INSERT INTO products (name, price, category_id) VALUES ('Rye Bread', 3.10, 3);

-- Cookies category (4)
INSERT INTO products (name, price, category_id) VALUES ('Sugar Cookies', 1.50, 4);
INSERT INTO products (name, price, category_id) VALUES ('Oatmeal Cookies', 2.10, 4);
INSERT INTO products (name, price, category_id) VALUES ('Chocolate Chip Cookies', 2.30, 4);

-- Fruits category (6)
INSERT INTO products (name, price, category_id) VALUES ('Apples', 2.20, 6);
INSERT INTO products (name, price, category_id) VALUES ('Oranges', 3.10, 6);

-- Vegetables category (7)
INSERT INTO products (name, price, category_id) VALUES ('Celery', 1.60, 7);
