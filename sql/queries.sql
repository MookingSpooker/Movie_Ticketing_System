-- Query 1, Screening search with all five filters.
-- Expected on a fresh seed: screening 8, theater 4, 35 seats available

SELECT s.screening_id, m.title, m.release_date, s.starts_at,
        t.theater_id, l.name AS screening_language,
        t.capacity - s.tickets_sold AS available_seats,
        t.supports_3d, t.enhanced_sound
FROM screenings AS s
JOIN movies AS m ON m.movie_id = s.movie_id
JOIN theaters AS t ON t.theater_id = s.theater_id
JOIN languages AS l ON l.language_id = s.language_id
WHERE m.title LIKE '%Revengers%' ESCAPE '!'
    AND EXISTS (
        SELECT 1
        FROM movie_genres AS mg
        JOIN genres AS g ON g.genre_id = mg.genre_id
        WHERE mg.movie_id = s.movie_id AND g.name = 'Action'
    )
    AND l.name = 'English'
    AND DATE(s.starts_at) = '2027-01-11'
    AND HOUR(s.starts_at) = 12
    AND MINUTE(s.starts_at) = 0
ORDER BY s.starts_at, s.screening_id;


-- Query 2, Purchase history for demo customer 2
-- src/ticketing/purchase_history.py binds the signed-in customer's ID through WHERE p.user_id = %s.
-- Expected on a fresh seed: purchases 5, 2, and 1 in that order

SELECT p.purchase_id, m.title, s.theater_id, s.starts_at,
        l.name AS screening_language, p.ticket_quantity, p.total_amount
FROM purchases AS p
JOIN screenings AS s ON s.screening_id = p.screening_id
JOIN movies AS m ON m.movie_id = s.movie_id
JOIN languages AS l ON l.language_id = s.language_id
WHERE p.user_id = 2
ORDER BY s.starts_at DESC, p.purchase_id DESC;


-- Query 3, Screening schedule with available seats.
-- Expected on a fresh seed: 15 screenings; screening 15 has 1 seat available.

SELECT s.screening_id, t.theater_id, m.title, l.name AS screening_language,
       s.starts_at, m.duration_min, t.capacity, s.tickets_sold,
       t.capacity - s.tickets_sold AS available_seats
FROM screenings AS s
JOIN movies AS m ON m.movie_id = s.movie_id
JOIN theaters AS t ON t.theater_id = s.theater_id
JOIN languages AS l ON l.language_id = s.language_id
ORDER BY s.starts_at, t.theater_id;


-- Query 4, Revenue by movie based on recorded purchases.
-- Expected on a fresh seed: the top movie sold 22 tickets for EUR 354.00.

SELECT m.title,
       COALESCE(SUM(p.ticket_quantity), 0) AS tickets_sold,
       COALESCE(SUM(p.total_amount), 0.00) AS revenue
FROM movies AS m
LEFT JOIN screenings AS s ON s.movie_id = m.movie_id
LEFT JOIN purchases AS p ON p.screening_id = s.screening_id
GROUP BY m.movie_id, m.title
ORDER BY revenue DESC, m.title, m.movie_id;


-- Query 5, Movies with occupancy above a threshold (percent).
-- At 15%, the fresh seed returns one movie: 22 tickets out of 80 seats (27.50%).

SET @occupancy_threshold_percent = 15.00;

SELECT m.movie_id, m.title, COUNT(*) AS screening_count,
       SUM(s.tickets_sold) AS tickets_sold, SUM(t.capacity) AS total_capacity,
       ROUND(100.00 * SUM(s.tickets_sold) / SUM(t.capacity), 2) AS occupancy_percent
FROM screenings AS s
JOIN movies AS m ON m.movie_id = s.movie_id
JOIN theaters AS t ON t.theater_id = s.theater_id
GROUP BY m.movie_id, m.title
-- Compare the unrounded occupancy by multiplying both sides by total capacity.
HAVING 100.00 * SUM(s.tickets_sold) > @occupancy_threshold_percent * SUM(t.capacity)
ORDER BY occupancy_percent DESC, m.title, m.movie_id;
