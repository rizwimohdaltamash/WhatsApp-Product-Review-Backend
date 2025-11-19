-- PostgreSQL Schema for WhatsApp Product Review Collector
-- 
-- To create tables, run:
--   psql -d whatsapp_reviews -f backend/db/schema.sql
--
-- Or from psql prompt:
--   \i backend/db/schema.sql

CREATE TABLE reviews (
  id serial PRIMARY KEY,
  contact_number text NOT NULL,
  user_name text,
  product_name text,
  product_review text,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE sessions (
  id serial PRIMARY KEY,
  contact_number text UNIQUE NOT NULL,
  state text DEFAULT 'ASK_PRODUCT',
  temp_product text,
  temp_name text,
  last_updated timestamptz DEFAULT now()
);
