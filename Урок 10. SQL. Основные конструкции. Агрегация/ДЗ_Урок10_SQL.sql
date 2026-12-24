SELECT payment_id, customer_id, staff_id, rental_id, amount, payment_date
	FROM public.payment;

--По таблице payments выберите клиентов (customer_id) по убыванию количества платежей (payment_id):
	SELECT payment_id, customer_id
    FROM public.payment
    ORDER BY payment_id DESC;


/*На основе данных полученной таблицы создайте новый признак «frequent_payer», который равен 1, если
количество платежей более 30 и равен 0 в противном случае */

	SELECT customer_id,
	CASE
		WHEN COUNT (payment_id)>30 THEN 1 ELSE 0 END AS frequent_payer,
	COUNT (payment_id)
    FROM public.payment
	GROUP BY customer_id
	ORDER BY 3 ASC;


  --По таблице payments выберите клиентов (customer_id) по убыванию суммы платежей (amount)
	SELECT customer_id,
	SUM (amount) AS amount_sum
    FROM public.payment
	GROUP BY customer_id
    ORDER BY SUM (amount) DESC;

/*На основе данных полученной таблицы создайте новый признак «prospective_client», который равен 1, если сумма
платежей превышает меданное значение (нужно посчитать отдельно) и равен 0 в противном случае */

		SELECT customer_id,
		CASE
	WHEN SUM (amount) >99.74 THEN 1 ELSE 0 END AS prospective_client,
	SUM (amount) AS amount_sum
    FROM public.payment
	GROUP BY customer_id
    ORDER BY SUM (amount) DESC;
