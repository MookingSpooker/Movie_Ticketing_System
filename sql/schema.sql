-- MySQL 8.0.16+. Run this script with an empty database selected.

-- Catalog and accounts
CREATE TABLE languages (
    language_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
) ENGINE = InnoDB;

CREATE TABLE genres (
    genre_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
) ENGINE = InnoDB;

CREATE TABLE movies (
    movie_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    release_date DATE NOT NULL,
    duration_min SMALLINT UNSIGNED NOT NULL,
    description TEXT NOT NULL,
    CONSTRAINT chk_movies_duration CHECK (duration_min > 0),
    KEY idx_movies_title (title)
) ENGINE = InnoDB;

CREATE TABLE theaters (
    theater_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    capacity SMALLINT UNSIGNED NOT NULL,
    supports_3d BOOLEAN NOT NULL DEFAULT FALSE,
    enhanced_sound BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT chk_theaters_capacity CHECK (capacity > 0),
    CONSTRAINT chk_theaters_supports_3d CHECK (supports_3d IN (FALSE, TRUE)),
    CONSTRAINT chk_theaters_enhanced_sound CHECK (enhanced_sound IN (FALSE, TRUE))
) ENGINE = InnoDB;

CREATE TABLE users (
    user_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150),
    address VARCHAR(255),
    email VARCHAR(254) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('customer', 'administrator') NOT NULL,
    CONSTRAINT chk_users_customer_details
        CHECK (role <> 'customer' OR (name IS NOT NULL AND address IS NOT NULL))
) ENGINE = InnoDB;

-- Load at least one genre and exactly one original language per catalog movie.
CREATE TABLE movie_genres (
    movie_id INT UNSIGNED NOT NULL,
    genre_id INT UNSIGNED NOT NULL,
    PRIMARY KEY (movie_id, genre_id),
    KEY idx_movie_genres_genre (genre_id),
    CONSTRAINT fk_movie_genres_movie FOREIGN KEY (movie_id) REFERENCES movies (movie_id),
    CONSTRAINT fk_movie_genres_genre FOREIGN KEY (genre_id) REFERENCES genres (genre_id)
) ENGINE = InnoDB;

CREATE TABLE movie_languages (
    movie_id INT UNSIGNED NOT NULL,
    language_id INT UNSIGNED NOT NULL,
    is_original BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (movie_id, language_id),
    KEY idx_movie_languages_language (language_id),
    -- Only original-language rows contribute a movie ID to this unique index.
    UNIQUE KEY uq_movie_languages_original ((CASE WHEN is_original = TRUE THEN movie_id END)),
    CONSTRAINT chk_movie_languages_is_original CHECK (is_original IN (FALSE, TRUE)),
    CONSTRAINT fk_movie_languages_movie FOREIGN KEY (movie_id) REFERENCES movies (movie_id),
    CONSTRAINT fk_movie_languages_language FOREIGN KEY (language_id) REFERENCES languages (language_id)
) ENGINE = InnoDB;

-- Screening times use the cinema's local time (Europe/Rome).
-- The application checks opening hours and overlaps when adding a screening.
CREATE TABLE screenings (
    screening_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    movie_id INT UNSIGNED NOT NULL,
    theater_id INT UNSIGNED NOT NULL,
    language_id INT UNSIGNED NOT NULL,
    starts_at DATETIME NOT NULL,
    tickets_sold SMALLINT UNSIGNED NOT NULL DEFAULT 0,
    UNIQUE KEY uq_screenings_theater_start (theater_id, starts_at),
    KEY idx_screenings_start (starts_at),
    CONSTRAINT fk_screenings_theater FOREIGN KEY (theater_id) REFERENCES theaters (theater_id),
    CONSTRAINT fk_screenings_movie_language
        FOREIGN KEY (movie_id, language_id) REFERENCES movie_languages (movie_id, language_id)
) ENGINE = InnoDB;

CREATE TABLE payment_methods (
    payment_method_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNSIGNED NOT NULL,
    payment_type ENUM('credit_card', 'debit_card') NOT NULL,
    card_number VARCHAR(19) NOT NULL, -- Synthetic card number
    billing_address VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE KEY uq_payment_methods_owner (user_id, payment_method_id),
    CONSTRAINT chk_payment_methods_is_active CHECK (is_active IN (FALSE, TRUE)),
    CONSTRAINT fk_payment_methods_user FOREIGN KEY (user_id) REFERENCES users (user_id)
) ENGINE = InnoDB;

-- The booking transaction checks the customer role, active payment method,
-- sales cutoff, and available capacity, then inserts the purchase and updates tickets_sold.
CREATE TABLE purchases (
    purchase_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNSIGNED NOT NULL,
    screening_id INT UNSIGNED NOT NULL,
    payment_method_id INT UNSIGNED NOT NULL,
    ticket_quantity SMALLINT UNSIGNED NOT NULL,
    unit_price DECIMAL(6,2) NOT NULL,
    total_amount DECIMAL(12,2) NOT NULL,
    KEY idx_purchases_user_payment_method (user_id, payment_method_id),
    KEY idx_purchases_screening (screening_id),
    CONSTRAINT chk_purchases_quantity CHECK (ticket_quantity > 0),
    CONSTRAINT chk_purchases_unit_price CHECK (unit_price > 0),
    CONSTRAINT chk_purchases_total CHECK (total_amount = ticket_quantity * unit_price),
    CONSTRAINT fk_purchases_user FOREIGN KEY (user_id) REFERENCES users (user_id),
    CONSTRAINT fk_purchases_screening FOREIGN KEY (screening_id) REFERENCES screenings (screening_id),
    CONSTRAINT fk_purchases_owned_payment_method
        FOREIGN KEY (user_id, payment_method_id) REFERENCES payment_methods (user_id, payment_method_id)
) ENGINE = InnoDB;
