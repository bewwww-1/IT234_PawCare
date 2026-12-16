PRAGMA foreign_keys = ON;
CREATE TABLE owners (
  owner_id INTEGER PRIMARY KEY AUTOINCREMENT,
  full_name TEXT NOT NULL,
  phone TEXT NOT NULL,
  email TEXT COLLATE NOCASE UNIQUE,
  address TEXT
);
CREATE TABLE pets (
  pet_id INTEGER PRIMARY KEY AUTOINCREMENT,
  owner_id INTEGER NOT NULL REFERENCES owners(owner_id),
  pet_name TEXT NOT NULL,
  species TEXT NOT NULL,
  breed TEXT,
  gender TEXT NOT NULL,
  birth_date TEXT,
  weight REAL CHECK(weight > 0)
);
CREATE TABLE veterinarians (
  vet_id INTEGER PRIMARY KEY AUTOINCREMENT,
  full_name TEXT NOT NULL,
  specialization TEXT NOT NULL,
  phone TEXT NOT NULL,
  email TEXT COLLATE NOCASE UNIQUE
);
CREATE TABLE appointments (
  appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
  pet_id INTEGER NOT NULL REFERENCES pets(pet_id),
  vet_id INTEGER NOT NULL REFERENCES veterinarians(vet_id),
  appointment_date TEXT NOT NULL,
  appointment_time TEXT NOT NULL,
  reason TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending','Confirmed','Completed','Cancelled'))
);
CREATE TABLE treatments (
  treatment_id INTEGER PRIMARY KEY AUTOINCREMENT,
  appointment_id INTEGER NOT NULL REFERENCES appointments(appointment_id),
  diagnosis TEXT NOT NULL,
  treatment_detail TEXT NOT NULL,
  medication TEXT,
  treatment_cost REAL NOT NULL CHECK(treatment_cost >= 0),
  treatment_date TEXT NOT NULL
);
CREATE UNIQUE INDEX vet_slot ON appointments(vet_id, appointment_date, appointment_time) WHERE status <> 'Cancelled';
