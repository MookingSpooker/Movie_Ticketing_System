-- Query 1, Screening search with all five filters.
-- Expected on a fresh seed: screaning 8, theater 4, 35 seats available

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