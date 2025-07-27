DROP TABLE IF EXISTS vehicle;
DROP TABLE IF EXISTS listing;

CREATE TABLE vehicle (
  id TEXT PRIMARY KEY,
  make TEXT,
  model TEXT,
  badge TEXT,
  transmission_type TEXT,
  fuel_type TEXT,
  drive_type TEXT
);

CREATE TABLE listing (
  id TEXT PRIMARY KEY,
  vehicle_id TEXT,
  url TEXT,
  price INTEGER,
  kms INTEGER
);