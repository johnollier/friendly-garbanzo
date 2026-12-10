psql -h <your-endpoint>.eu-north-1.rds.amazonaws.com \
     -U <master-username> \
     -d <database-name> \
     -p 5432


-- Create the user with a strong password
CREATE USER garbanzo_user WITH PASSWORD 'zzz';


-- Connect to the target database first
\c your_database_name

-- Grant connect privilege
GRANT CONNECT ON DATABASE your_database_name TO garbanzo_user;

-- Grant usage on the schema
GRANT USAGE ON SCHEMA public TO garbanzo_user;

-- For a read-only app user:
GRANT SELECT ON ALL TABLES IN SCHEMA public TO garbanzo_user;

-- For a read-write app user:
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO garbanzo_user;

-- Grant sequence usage (needed for auto-increment/serial columns)
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO garbanzo_user;

-- Ensure future tables are also accessible
ALTER DEFAULT PRIVILEGES IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO garbanzo_user;
