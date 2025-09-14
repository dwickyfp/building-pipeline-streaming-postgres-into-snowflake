# pip install psycopg2-binary
import os
import random
from datetime import datetime, timedelta, timezone

import psycopg2
from psycopg2.extras import execute_values

# ===== KONFIGURASI =====
PG_DSN = {
    "host": os.getenv("PGHOST", "localhost"),
    "port": int(os.getenv("PGPORT", "5657")),
    "dbname": os.getenv("PGDATABASE", "postgres"),
    "user": os.getenv("PGUSER", "postgres"),
    "password": os.getenv("PGPASSWORD", "postgres"),
}

TABLE = "public.transactions"
ROW_COUNT = 5000
BATCH_SIZE = 1000

STATUSES = ["PENDING", "PAID", "FAILED"]
PAYMENT_METHODS = ["CARD", "CASH", "EWALLET", "BANK_TRANSFER"]
MERCHANTS = ["Tokopedia", "Shopee", "Bukalapak", "Blibli", "Lazada"]

NOW = datetime.now(timezone.utc)
DAYS_BACK = 30

def rand_row():
    created_at = NOW - timedelta(days=random.randint(0, DAYS_BACK))
    updated_at = created_at + timedelta(minutes=random.randint(0, 1440))
    return (
        random.randint(1, 10000),                    # user_id
        random.choice(MERCHANTS),                    # merchant_name
        round(random.uniform(5000, 5000000), 2),     # amount
        "IDR",                                       # currency
        random.choice(STATUSES),                     # status
        random.choice(PAYMENT_METHODS),              # payment_method
        random.choice([True, False, False, False]),  # is_refunded (20% True)
        created_at,
        updated_at,
    )

def ensure_table(conn):
    ddl = """
    CREATE TABLE IF NOT EXISTS public.transactions (
        id              SERIAL PRIMARY KEY,
        user_id         BIGINT NOT NULL,
        merchant_name   VARCHAR(100) NOT NULL,
        amount          NUMERIC(12,2) NOT NULL,
        currency        VARCHAR(3) NOT NULL DEFAULT 'IDR',
        status          VARCHAR(20) NOT NULL,
        payment_method  VARCHAR(20) NOT NULL,
        is_refunded     BOOLEAN NOT NULL DEFAULT FALSE,
        created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
        updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
    );
    """
    with conn.cursor() as cur:
        cur.execute(ddl)
    conn.commit()

def bulk_insert(conn, rows):
    sql = f"""
    INSERT INTO {TABLE} 
    (user_id, merchant_name, amount, currency, status, payment_method, is_refunded, created_at, updated_at)
    VALUES %s;
    """
    with conn.cursor() as cur:
        execute_values(cur, sql, rows, page_size=BATCH_SIZE)
    conn.commit()

def main():
    conn = psycopg2.connect(**PG_DSN)
    try:
        ensure_table(conn)
        total = 0
        remaining = ROW_COUNT
        while remaining > 0:
            n = min(BATCH_SIZE, remaining)
            rows = [rand_row() for _ in range(n)]
            bulk_insert(conn, rows)
            total += n
            remaining -= n
            print(f"Inserted {total}/{ROW_COUNT}")
        print("✅ Selesai seeding data.")
    finally:
        conn.close()

if __name__ == "__main__":
    main()