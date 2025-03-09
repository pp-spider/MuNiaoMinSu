city_top10_price_sql = """
SELECT
	*
FROM(
	SELECT
		cname,
		name,
		position,
		price,
		type,
		house,
		rent,
		bed,
		bed_num,
		ROW_NUMBER() over(partition by cname order by price desc) as rk
	FROM homestay
)t
WHERE rk<=10;
"""