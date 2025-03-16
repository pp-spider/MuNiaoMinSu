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

price_range_count = """
SELECT
	price_area,
	COUNT(1) AS cnt	
FROM(
	SELECT
	    DISTINCT hid,
		CASE 
			WHEN price<=100 THEN 100
			WHEN 100<price AND price<=500 THEN 500
			WHEN 500<price AND price<=1000 THEN 1000
			WHEN 1000<price AND price<=2000 THEN 2000
			WHEN 2000<price AND price<=5000 THEN 5000
			WHEN 5000<price AND price<=10000 THEN 10000
			WHEN 10000<price THEN 10001
			ELSE NULL
		END AS price_area
	FROM homestay_new
)t
GROUP BY price_area
ORDER BY price_area
"""

price_min_avg_max = """
SELECT
    COUNT(DISTINCT hid) AS total,
	ROUND(MAX(price), 2) AS Max_price,
	ROUND(MIN(price), 2) AS Min_price,
	ROUND(AVG(price), 2) AS Avg_price
FROM homestay_new;
"""

sentiment_data = """
SELECT
	# `name`,
	# cname,
	`comment`,
	concat(round((c_v / c_iv)*100, 2), '%') as comment_rate
FROM(
	SELECT
	    DISTINCT  hid,
		`name`,
		cname,
		SUM(case when JSON_LENGTH(`comment`) != 0 THEN 1 ELSE 0 END) over() as c_v, 
		count(1) over() as c_iv,
		`comment`
	FROM homestay_new
)t
WHERE JSON_LENGTH(`comment`) != 0;
"""


sentiment_data_ = """
SELECT
	concat(round((SELECT
		count(DISTINCT hid)
	FROM homestay_new
	WHERE JSON_LENGTH(`comment`)!=0
		)/count(DISTINCT hid)*100, 2), '%')
FROM homestay_new;
"""


comment_label = """
SELECT
    DISTINCT hid,
    `comment`,
    comment_words,
    label,
    created
FROM comment_label
"""

room_type_rate = """
WITH tmp as (
	SELECT
		*
	FROM(
		SELECT
		    DISTINCT hid,
			type,
			JSON_LENGTH(`comment`) as comment_l,
			round(hygiene_score*0.3+attitude_score*0.3+picture_matching_score*0.2+facilities_score*0.2, 2) AS complicated_score
		FROM homestay_new
	)t
	ORDER BY complicated_score DESC , comment_l DESC
	LIMIT 1000
)
SELECT
	type,
	count(*) as cnt,
	concat(round(count(*)/1000*100, 2), "%") as rate
FROM tmp
GROUP BY type
"""

pop_top_4_avg_price = """
WITH `tmp` as (
	SELECT
		*
	FROM(
		SELECT
		  DISTINCT hid,
			type,
			price,
			JSON_LENGTH(`comment`) as comment_l,
			round(hygiene_score*0.3+attitude_score*0.3+picture_matching_score*0.2+facilities_score*0.2, 2) AS complicated_score
		FROM homestay_new
	)t
	ORDER BY complicated_score DESC , comment_l DESC
	LIMIT 1000
)
SELECT
	type,
	count(*) as cnt,
	round(sum(price)/count(*),2) as avg_price,
	concat(round(count(*)/1000*100, 2), "%") as rate
FROM tmp
GROUP BY type
ORDER BY cnt DESC
LIMIT 4
"""

map_room_data = """
SELECT
	province,
	count(*) as cnt
FROM(
	SELECT
		DISTINCT hid,
		province
	FROM homestay_new
)t
GROUP BY province
"""

top_4_province_avg_price = """
SELECT
	province,
	COUNT(*) as cnt,
	round(AVG(price), 2) as avg_price
FROM(
	SELECT
		DISTINCT hid,
		province,
		price
	FROM homestay_new
)t
GROUP BY province
ORDER BY cnt desc
LIMIT 4
"""