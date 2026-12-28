CREATE DATABASE IF NOT EXISTS ryan_store_api
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ryan_store_api;

CREATE TABLE IF NOT EXISTS ryan_sms_users (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    role ENUM('Admin','Cashier','Staff') NOT NULL DEFAULT 'Staff',
    status ENUM('Active','Inactive') NOT NULL DEFAULT 'Active',
    date_added DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ryan_sms_categories (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ryan_sms_products (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(180) NOT NULL,
    category_id INT UNSIGNED NOT NULL,
    price DECIMAL(12,2) NOT NULL,
    stock INT UNSIGNED NOT NULL DEFAULT 0,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_ryan_sms_products_category FOREIGN KEY (category_id) REFERENCES ryan_sms_categories(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ryan_sms_customers (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    contact VARCHAR(40) NOT NULL,
    address VARCHAR(500) NULL,
    total_purchases DECIMAL(12,2) NOT NULL DEFAULT 0,
    last_purchase DATETIME NULL,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ryan_sms_sales (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    sale_code VARCHAR(40) NOT NULL UNIQUE,
    customer_id INT UNSIGNED NULL,
    customer_name VARCHAR(150) NOT NULL,
    item_count INT UNSIGNED NOT NULL,
    subtotal DECIMAL(12,2) NOT NULL,
    discount DECIMAL(12,2) NOT NULL DEFAULT 0,
    total DECIMAL(12,2) NOT NULL,
    cashier_id INT UNSIGNED NULL,
    cashier_name VARCHAR(150) NOT NULL,
    idempotency_key CHAR(36) NOT NULL,
    request_hash CHAR(64) NOT NULL,
    status ENUM('Completed','Voided') NOT NULL DEFAULT 'Completed',
    payment_method ENUM('Cash','Card','Mobile Wallet','Other') NOT NULL DEFAULT 'Cash',
    void_reason VARCHAR(500) NULL,
    voided_by INT UNSIGNED NULL,
    voided_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_ryan_sms_sales_idempotency (idempotency_key),
    INDEX idx_ryan_sms_sales_created_at (created_at),
    INDEX idx_ryan_sms_sales_cashier_created (cashier_id, created_at),
    CONSTRAINT fk_ryan_sms_sales_customer FOREIGN KEY (customer_id) REFERENCES ryan_sms_customers(id) ON DELETE SET NULL,
    CONSTRAINT fk_ryan_sms_sales_cashier FOREIGN KEY (cashier_id) REFERENCES ryan_sms_users(id) ON DELETE SET NULL,
    CONSTRAINT fk_ryan_sms_sales_voided_by FOREIGN KEY (voided_by) REFERENCES ryan_sms_users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ryan_sms_sale_items (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    sale_id BIGINT UNSIGNED NOT NULL,
    product_id INT UNSIGNED NULL,
    product_name VARCHAR(180) NOT NULL,
    quantity INT UNSIGNED NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,
    CONSTRAINT fk_ryan_sms_sale_items_sale FOREIGN KEY (sale_id) REFERENCES ryan_sms_sales(id) ON DELETE CASCADE,
    CONSTRAINT fk_ryan_sms_sale_items_product FOREIGN KEY (product_id) REFERENCES ryan_sms_products(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ryan_sms_stock_batches (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    product_id INT UNSIGNED NOT NULL,
    batch_code VARCHAR(80) NOT NULL,
    received_quantity INT UNSIGNED NOT NULL,
    remaining_quantity INT UNSIGNED NOT NULL,
    received_at DATETIME NOT NULL,
    received_by INT UNSIGNED NULL,
    received_by_name VARCHAR(150) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_ryan_sms_batch_product_code (product_id, batch_code),
    INDEX idx_ryan_sms_batches_fifo (product_id, received_at, id),
    CONSTRAINT fk_ryan_sms_batches_product FOREIGN KEY (product_id) REFERENCES ryan_sms_products(id),
    CONSTRAINT fk_ryan_sms_batches_receiver FOREIGN KEY (received_by) REFERENCES ryan_sms_users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ryan_sms_sale_batch_deductions (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    sale_id BIGINT UNSIGNED NOT NULL,
    sale_item_id BIGINT UNSIGNED NOT NULL,
    batch_id BIGINT UNSIGNED NOT NULL,
    quantity INT UNSIGNED NOT NULL,
    CONSTRAINT fk_ryan_sms_deductions_sale FOREIGN KEY (sale_id) REFERENCES ryan_sms_sales(id) ON DELETE CASCADE,
    CONSTRAINT fk_ryan_sms_deductions_item FOREIGN KEY (sale_item_id) REFERENCES ryan_sms_sale_items(id) ON DELETE CASCADE,
    CONSTRAINT fk_ryan_sms_deductions_batch FOREIGN KEY (batch_id) REFERENCES ryan_sms_stock_batches(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ryan_sms_inventory_movements (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    product_id INT UNSIGNED NULL,
    product_name VARCHAR(180) NOT NULL,
    movement_type ENUM('initial','adjustment','sale','void') NOT NULL,
    quantity_change BIGINT NOT NULL,
    reference_sale_id BIGINT UNSIGNED NULL,
    reason VARCHAR(500) NOT NULL,
    actor_id INT UNSIGNED NULL,
    actor_name VARCHAR(150) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ryan_sms_movements_product_created (product_id, created_at),
    INDEX idx_ryan_sms_movements_sale (reference_sale_id),
    CONSTRAINT fk_ryan_sms_movements_product FOREIGN KEY (product_id) REFERENCES ryan_sms_products(id) ON DELETE SET NULL,
    CONSTRAINT fk_ryan_sms_movements_sale FOREIGN KEY (reference_sale_id) REFERENCES ryan_sms_sales(id) ON DELETE SET NULL,
    CONSTRAINT fk_ryan_sms_movements_actor FOREIGN KEY (actor_id) REFERENCES ryan_sms_users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ryan_sms_audit_logs (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    actor_id INT UNSIGNED NULL,
    actor_name VARCHAR(150) NOT NULL,
    action VARCHAR(80) NOT NULL,
    entity_type VARCHAR(60) NOT NULL,
    entity_id VARCHAR(80) NULL,
    details TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ryan_sms_audit_created (created_at),
    INDEX idx_ryan_sms_audit_entity (entity_type, entity_id),
    CONSTRAINT fk_ryan_sms_audit_actor FOREIGN KEY (actor_id) REFERENCES ryan_sms_users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ryan_sms_login_attempts (
    ip_hash CHAR(64) NOT NULL,
    username_hash CHAR(64) NOT NULL,
    failed_attempts SMALLINT UNSIGNED NOT NULL DEFAULT 0,
    window_started_at DATETIME NOT NULL,
    locked_until DATETIME NULL,
    PRIMARY KEY (ip_hash, username_hash),
    INDEX idx_ryan_sms_login_attempt_window (window_started_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ryan_sms_password_reset_requests (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    username_input VARCHAR(80) NOT NULL,
    username_hash CHAR(64) NOT NULL,
    ip_hash CHAR(64) NOT NULL,
    status ENUM('Pending','Resolved') NOT NULL DEFAULT 'Pending',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_by INT UNSIGNED NULL,
    resolved_at DATETIME NULL,
    INDEX idx_ryan_sms_reset_status_created (status, created_at),
    INDEX idx_ryan_sms_reset_ip_created (ip_hash, created_at),
    CONSTRAINT fk_ryan_sms_reset_resolver FOREIGN KEY (resolved_by) REFERENCES ryan_sms_users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

INSERT IGNORE INTO ryan_sms_categories (name) VALUES
    ('Beverages'), ('Snacks'), ('Canned Goods'), ('Household'),
    ('Personal Care'), ('Rice & Grains'), ('Condiments'), ('Frozen Goods');
