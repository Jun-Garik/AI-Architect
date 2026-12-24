WITH genre_stats AS (
    SELECT 
        c.name AS genre,
        COUNT(r.rental_id) AS total_rentals,
        SUM(p.amount) AS total_sales
    FROM category c
    JOIN film_category D ON c.category_id = D.category_id
    JOIN film f ON D.film_id = f.film_id
    JOIN inventory i ON f.film_id = i.film_id
    JOIN rental r ON i.inventory_id = r.inventory_id
    JOIN payment p ON r.rental_id = p.rental_id
    WHERE p.amount > 0 
    GROUP BY c.name
)
SELECT 
    genre,
    total_rentals,
    total_sales,

    RANK() OVER (ORDER BY total_sales DESC) AS Ранг_продаж,
    CASE 
        WHEN total_sales >= 4500 THEN 'Супер-хит'
        WHEN total_sales BETWEEN 4000 AND 4500 THEN 'Высокий доход'
        ELSE 'Стабильный доход'
    END AS Бизнес_статус
FROM genre_stats
ORDER BY Ранг_продаж;
