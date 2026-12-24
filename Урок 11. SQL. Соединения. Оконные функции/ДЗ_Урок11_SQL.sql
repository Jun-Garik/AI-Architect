SELECT D.title, D.rental_duration, COUNT(distinct A.customer_id) AS Уник_клиенты,
AVG(EXTRACT (EPOCH FROM B.return_date - B.rental_date)::FLOAT/86400) AS Среднее_прод_проката,
SUM (A.amount) AS Сумма_денег
	FROM public.payment AS A
	JOIN public.rental AS B on A.rental_id = B.rental_id AND A.customer_id = B.customer_id
	JOIN public.inventory AS C on C.inventory_id = B.inventory_id
	JOIN public.film AS D on D. film_id = C.film_id
	GROUP BY D.title, D.rental_duration;

-- Доля просроченных прокатов:
	SELECT EE.title, SUM (EE.Просрочка) AS Просрочка,
	SUM (EE.Все_прокаты) AS Все_прокаты,
	SUM (EE.Просрочка)/SUM (EE.Все_прокаты) AS Доля_просрочки
	FROM 
	(SELECT D.title, D.rental_duration, A.customer_id,
	D.rental_duration - EXTRACT (EPOCH FROM (B.return_date - B.rental_date))::FLOAT/86400 AS Разница_проката,
EXTRACT (EPOCH FROM (B.return_date - B.rental_date))::FLOAT/86400 AS Время_проката,
CASE WHEN D.rental_duration - EXTRACT (EPOCH FROM (B.return_date - B.rental_date))::FLOAT/86400 <0 THEN 1 ELSE 0 END AS Просрочка,
COUNT(*) Все_прокаты
	FROM public.payment AS A
	JOIN public.rental AS B on A.rental_id = B.rental_id AND A.customer_id = B.customer_id
	JOIN public.inventory AS C on C.inventory_id = B.inventory_id
	JOIN public.film AS D on D. film_id = C.film_id
	GROUP BY D.title, D.rental_duration, A.customer_id, B.return_date, B.rental_date, D.rental_duration ) AS EE
	GROUP BY EE.title;

	--Количество клиентов, которые повторно брали в прокат фильм

	SELECT
		subquery.film_id,
	COUNT(DISTINCT subquery.customer_id) AS Повторные_клиенты_кол_во
	FROM (
    -- Этот подзапрос находит клиентов и фильмы, которые они брали 2 и более раз
    SELECT B.customer_id, C.film_id
    FROM public.rental AS B
    JOIN public.inventory AS C ON B.inventory_id = C.inventory_id
    GROUP BY B.customer_id, C.film_id
    HAVING COUNT(B.rental_id) > 1
) AS subquery
    GROUP BY subquery.film_id;