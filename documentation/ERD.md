# Entity relationship diagram

```mermaid
erDiagram
  USERS ||--o{ SALES : processes
  USERS ||--o{ STOCK_BATCHES : receives
  USERS ||--o{ INVENTORY_MOVEMENTS : records
  USERS ||--o{ AUDIT_LOGS : performs
  USERS ||--o{ PASSWORD_RESET_REQUESTS : resolves
  CUSTOMERS o|--o{ SALES : places
  CATEGORIES ||--o{ PRODUCTS : classifies
  PRODUCTS ||--o{ STOCK_BATCHES : contains
  PRODUCTS o|--o{ SALE_ITEMS : identifies
  SALES ||--|{ SALE_ITEMS : contains
  SALES ||--o{ INVENTORY_MOVEMENTS : references
  SALES ||--o{ SALE_BATCH_DEDUCTIONS : allocates
  SALE_ITEMS ||--o{ SALE_BATCH_DEDUCTIONS : consumes
  STOCK_BATCHES ||--o{ SALE_BATCH_DEDUCTIONS : deducted_from

  USERS {
    int id PK
    string username UK
    string password_hash
    string full_name
    enum role
    enum status
    datetime date_added
  }
  CATEGORIES {
    int id PK
    string name UK
  }
  PRODUCTS {
    int id PK
    int category_id FK
    string name
    decimal price
    int stock
    bool is_active
  }
  CUSTOMERS {
    int id PK
    string name
    string contact
    decimal total_purchases
    bool is_active
  }
  SALES {
    bigint id PK
    string sale_code UK
    int customer_id FK
    int cashier_id FK
    string idempotency_key UK
    string request_hash
    decimal total
    enum status
  }
  SALE_ITEMS {
    bigint id PK
    bigint sale_id FK
    int product_id FK
    int quantity
    decimal unit_price
  }
  STOCK_BATCHES {
    bigint id PK
    int product_id FK
    string batch_code
    int received_quantity
    int remaining_quantity
  }
  SALE_BATCH_DEDUCTIONS {
    bigint id PK
    bigint sale_id FK
    bigint sale_item_id FK
    bigint batch_id FK
    int quantity
  }
  INVENTORY_MOVEMENTS {
    bigint id PK
    int product_id FK
    bigint reference_sale_id FK
    int actor_id FK
    string movement_type
    bigint quantity_change
  }
  AUDIT_LOGS {
    bigint id PK
    int actor_id FK
    string entity_type
    string entity_id
    string action
  }
  LOGIN_ATTEMPTS {
    string ip_hash PK
    string username_hash PK
    int failed_attempts
    datetime locked_until
  }
  PASSWORD_RESET_REQUESTS {
    bigint id PK
    string username_hash
    int resolved_by FK
    enum status
  }
```

Database names and exact constraints are defined in [schema.sql](../database/schema.sql).

