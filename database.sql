CREATE DATABASE IF NOT EXISTS findit_db;
USE findit_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    type ENUM('lost', 'found') NOT NULL,
    item_name VARCHAR(150) NOT NULL,
    description TEXT,
    category VARCHAR(100) NOT NULL,
    color VARCHAR(80),
    brand VARCHAR(100),
    location VARCHAR(180) NOT NULL,
    item_date DATE NOT NULL,
    image VARCHAR(255),
    status ENUM('active', 'matched', 'resolved') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_items_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS matches (
    id INT AUTO_INCREMENT PRIMARY KEY,
    lost_item_id INT NOT NULL,
    found_item_id INT NOT NULL,
    match_score DECIMAL(5,2) NOT NULL,
    match_status ENUM('pending', 'accepted', 'rejected') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_matches_lost_item
        FOREIGN KEY (lost_item_id) REFERENCES items(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_matches_found_item
        FOREIGN KEY (found_item_id) REFERENCES items(id)
        ON DELETE CASCADE,
    CONSTRAINT unique_item_match UNIQUE (lost_item_id, found_item_id)
);
