
CREATE TABLE customer_transactions (
    customer_id INTEGER,
    transaction_id VARCHAR,
    transaction_amount DECIMAL(12, 2),
    transaction_date DATE
);

INSERT INTO customer_transactions VALUES
    (101, 'T001', 1500, '2026-12-10'),
    (101, 'T002', 2500, '2026-12-15'),
    (102, 'T003', 800,  '2026-12-12'),
    (102, 'T004', 3000, '2026-12-18'),
    (103, 'T005', 1200, '2026-12-20'),
    (104, 'T006', 500,  '2026-12-21'),
    (105, 'T007', 1000, '2026-12-22'),
    (106, 'T008', 4000, '2026-12-10'),
    (106, 'T009', 500,  '2026-12-22');
