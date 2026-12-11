-- iems_store_50.sql
-- Fake database for DBMS Access Governance assignment
-- 50 IEMs total
-- 1-15: CrowdRecap - Best IEMs according to Reddit, 6,745 users, Sep 2025-Sep 2026
-- 16-50: Popular IEMs from expert lists - Crinacle, SoundMavericks, Geekman India 2026
-- Score for 1-15 = Reddit positive % / 10. Score for 16-50 = expert score / 10.
-- Run this whole file in MySQL Workbench. Use this file instead of the 15-only file.

DROP DATABASE IF EXISTS iems_store;
CREATE DATABASE iems_store;
USE iems_store;

CREATE TABLE brands (
  brand_id INT PRIMARY KEY,
  brand_name VARCHAR(50),
  country VARCHAR(30)
);

CREATE TABLE iems (
  iem_id INT PRIMARY KEY,
  model VARCHAR(50),
  brand_id INT,
  driver_type VARCHAR(30),
  price_inr INT,
  stock INT,
  category VARCHAR(20),
  tier VARCHAR(5),
  score DECIMAL(3,1),
  reddit_positive INT,
  reddit_users INT,
  source VARCHAR(20),
  FOREIGN KEY (brand_id) REFERENCES brands(brand_id)
);

CREATE TABLE customers (
  customer_id INT PRIMARY KEY,
  name VARCHAR(50),
  email VARCHAR(60) UNIQUE,
  phone VARCHAR(15) UNIQUE
);

CREATE TABLE orders (
  order_id INT PRIMARY KEY,
  customer_id INT,
  iem_id INT,
  quantity INT,
  order_date DATE,
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
  FOREIGN KEY (iem_id) REFERENCES iems(iem_id)
);

INSERT INTO brands VALUES
(1, '7Hz', 'China'),
(2, 'KEFINE', 'China'),
(3, 'AFUL', 'China'),
(4, 'Tanchjim', 'China'),
(5, 'ARTTI', 'China'),
(6, 'Simgot', 'China'),
(7, 'Kiwi Ears', 'China'),
(8, 'TRUTHEAR', 'China'),
(9, 'Tripowin', 'China'),
(10, 'ZiiGaat', 'China'),
(11, 'Moondrop', 'China'),
(12, 'KZ', 'China'),
(13, 'Letshuoer', 'China'),
(14, 'Sennheiser', 'Germany'),
(15, 'Final', 'Japan'),
(16, 'Thieaudio', 'China'),
(17, 'Dunu', 'China'),
(18, 'CCA', 'China'),
(19, 'QKZ', 'China'),
(20, 'Ikko', 'China'),
(21, 'Tangzu', 'China'),
(22, 'Twistura', 'China');

INSERT INTO iems VALUES
(1, 'Zero:2', 1, 'Dynamic', 1999, 60, 'Budget', 'S', 7.6, 76, 493, 'Reddit'),
(2, 'Klean', 2, 'Dynamic', 3999, 40, 'Budget', 'S', 8.1, 81, 228, 'Reddit'),
(3, 'Explorer', 3, 'Hybrid', 9999, 20, 'Mid', 'S', 7.6, 76, 251, 'Reddit'),
(4, 'Bunny', 4, 'Dynamic', 2999, 55, 'Budget', 'A', 8.0, 80, 199, 'Reddit'),
(5, 'T10', 5, 'Planar', 5499, 30, 'Mid', 'A', 8.0, 80, 202, 'Reddit'),
(6, 'EW300', 6, 'Hybrid', 5999, 30, 'Mid', 'A', 7.3, 73, 332, 'Reddit'),
(7, 'Astral', 7, 'Hybrid', 24999, 10, 'Premium', 'A', 8.0, 80, 182, 'Reddit'),
(8, 'PURE', 8, 'Dynamic', 6499, 25, 'Mid', 'B', 7.7, 77, 211, 'Reddit'),
(9, 'EM6L', 6, 'Hybrid', 8999, 20, 'Mid', 'B', 7.7, 77, 132, 'Reddit'),
(10, 'Cadenza II', 7, 'Dynamic', 2999, 50, 'Budget', 'B', 8.0, 80, 148, 'Reddit'),
(11, 'ZERO:RED', 8, 'Dynamic', 5499, 35, 'Mid', 'B', 6.8, 68, 350, 'Reddit'),
(12, 'Cadenza', 7, 'Dynamic', 2999, 45, 'Budget', 'B', 8.0, 80, 136, 'Reddit'),
(13, 'Vivace', 9, 'Dynamic', 2499, 40, 'Budget', 'B', 9.1, 91, 53, 'Reddit'),
(14, 'Odyssey 2', 10, 'Hybrid', 18999, 12, 'Premium', 'B', 7.4, 74, 102, 'Reddit'),
(15, 'SuperMix 4', 6, 'Hybrid', 12999, 15, 'Premium', 'B', 7.3, 73, 194, 'Reddit'),
(16, 'Chu 2', 11, 'Dynamic', 2199, 50, 'Budget', 'A', 8.7, NULL, NULL, 'Expert'),
(17, 'Aria 2', 11, 'Dynamic', 8999, 20, 'Mid', 'A', 8.7, NULL, NULL, 'Expert'),
(18, 'Blessing 3', 11, 'Hybrid', 27999, 8, 'Premium', 'S', 8.9, NULL, NULL, 'Expert'),
(19, 'Salnotes Zero', 1, 'Dynamic', 1699, 60, 'Budget', 'B', 7.9, NULL, NULL, 'Expert'),
(20, 'Hexa', 8, 'Hybrid', 7999, 25, 'Mid', 'A', 8.8, NULL, NULL, 'Expert'),
(21, 'Nova', 8, 'Hybrid', 13999, 12, 'Premium', 'A', 8.5, NULL, NULL, 'Expert'),
(22, 'EA500 LM', 6, 'Dynamic', 6999, 30, 'Mid', 'A', 8.6, NULL, NULL, 'Expert'),
(23, 'ZS10 Pro X', 12, 'Hybrid', 3499, 40, 'Budget', 'B', 7.5, NULL, NULL, 'Expert'),
(24, 'Waner S.G', 21, 'Dynamic', 1899, 55, 'Budget', 'B', 8.4, NULL, NULL, 'Expert'),
(25, 'S12 Pro', 13, 'Planar', 12999, 15, 'Premium', 'A', 8.5, NULL, NULL, 'Expert'),
(26, 'IE 200', 14, 'Dynamic', 14999, 12, 'Premium', 'S', 9.0, NULL, NULL, 'Expert'),
(27, 'Zero: BLUE2', 8, 'Dynamic', 5999, 35, 'Mid', 'S', 9.1, NULL, NULL, 'Expert'),
(28, 'GATE', 8, 'Dynamic', 1999, 50, 'Budget', 'B', 8.5, NULL, NULL, 'Expert'),
(29, 'VR3000', 15, 'Dynamic', 8999, 18, 'Mid', 'A', 8.8, NULL, NULL, 'Expert'),
(30, 'Delci AE', 2, 'Dynamic', 7499, 22, 'Mid', 'A', 8.4, NULL, NULL, 'Expert'),
(31, 'Hype 4', 16, 'Hybrid', 32999, 6, 'Premium', 'S', 9.0, NULL, NULL, 'Expert'),
(32, 'Performer 5', 3, 'Hybrid', 17999, 10, 'Premium', 'A', 8.6, NULL, NULL, 'Expert'),
(33, 'Kato', 11, 'Dynamic', 15999, 10, 'Premium', 'A', 8.5, NULL, NULL, 'Expert'),
(34, 'Titan S', 17, 'Dynamic', 4999, 30, 'Budget', 'B', 8.2, NULL, NULL, 'Expert'),
(35, 'ZSN Pro X', 12, 'Hybrid', 1499, 70, 'Budget', 'C', 7.0, NULL, NULL, 'Expert'),
(36, 'Trio', 18, 'Dynamic', 2999, 45, 'Budget', 'B', 7.8, NULL, NULL, 'Expert'),
(37, 'Hades', 19, 'Dynamic', 3999, 35, 'Budget', 'B', 7.9, NULL, NULL, 'Expert'),
(38, 'Quartet', 7, 'Hybrid', 8999, 20, 'Mid', 'A', 8.3, NULL, NULL, 'Expert'),
(39, 'OH10', 20, 'Hybrid', 14999, 12, 'Premium', 'A', 8.4, NULL, NULL, 'Expert'),
(40, 'Timeless II', 1, 'Planar', 18999, 10, 'Premium', 'A', 8.6, NULL, NULL, 'Expert'),
(41, 'S08', 13, 'Planar', 8999, 20, 'Mid', 'B', 8.0, NULL, NULL, 'Expert'),
(42, 'One', 4, 'Dynamic', 2499, 40, 'Budget', 'B', 7.8, NULL, NULL, 'Expert'),
(43, 'EW200', 6, 'Dynamic', 3999, 40, 'Budget', 'A', 8.2, NULL, NULL, 'Expert'),
(44, 'Hola', 8, 'Dynamic', 1999, 55, 'Budget', 'B', 7.6, NULL, NULL, 'Expert'),
(45, 'SSR', 11, 'Dynamic', 3499, 35, 'Budget', 'B', 7.5, NULL, NULL, 'Expert'),
(46, 'Zetian Wu', 21, 'Planar', 12999, 14, 'Premium', 'A', 8.4, NULL, NULL, 'Expert'),
(47, 'MagicOne', 3, 'BA', 11999, 12, 'Premium', 'A', 8.3, NULL, NULL, 'Expert'),
(48, 'Orchestra Lite', 7, 'BA', 19999, 8, 'Premium', 'A', 8.5, NULL, NULL, 'Expert'),
(49, 'IE 600', 14, 'Dynamic', 54999, 5, 'Premium', 'S', 9.2, NULL, NULL, 'Expert'),
(50, 'Delta', 22, 'Dynamic', 4499, 30, 'Budget', 'A', 8.3, NULL, NULL, 'Expert');

INSERT INTO customers VALUES
(1, 'Aarav Sharma', 'aarav@gmail.com', '9876500001'),
(2, 'Priya Nair', 'priya@gmail.com', '9876500002'),
(3, 'Rohan Mehta', 'rohan@gmail.com', '9876500003');

INSERT INTO orders VALUES
(1, 1, 1, 1, '2026-11-01'),
(2, 2, 5, 1, '2026-11-05'),
(3, 3, 4, 2, '2026-11-10'),
(4, 1, 11, 1, '2026-11-12');

CREATE USER IF NOT EXISTS 'rahul_dev'@'localhost' IDENTIFIED BY 'dev123';
CREATE USER IF NOT EXISTS 'anaya_support'@'localhost' IDENTIFIED BY 'support123';
CREATE USER IF NOT EXISTS 'vikram_analyst'@'localhost' IDENTIFIED BY 'analyst123';
CREATE USER IF NOT EXISTS 'meera_manager'@'localhost' IDENTIFIED BY 'manager123';
CREATE USER IF NOT EXISTS 'old_service'@'localhost' IDENTIFIED BY 'service123';

GRANT SELECT, INSERT, UPDATE ON iems_store.iems TO 'rahul_dev'@'localhost';
GRANT SELECT ON iems_store.iems TO 'anaya_support'@'localhost';
GRANT SELECT ON iems_store.customers TO 'anaya_support'@'localhost';
GRANT SELECT ON iems_store.iems TO 'vikram_analyst'@'localhost';
GRANT SELECT ON iems_store.orders TO 'vikram_analyst'@'localhost';
GRANT SELECT, UPDATE ON iems_store.iems TO 'meera_manager'@'localhost';
GRANT SELECT, INSERT, UPDATE, DELETE ON iems_store.* TO 'old_service'@'localhost';

FLUSH PRIVILEGES;
