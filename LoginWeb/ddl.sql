DROP TABLE if EXISTS homestay_new;
CREATE TABLE homestay_new(
	hid INT COMMENT '民宿ID',
	province VARCHAR(255) COMMENT '省份名称',
	city VARCHAR(255) COMMENT '城市名称',
	cname VARCHAR(20) COMMENT '所在城市名称',
	`name` VARCHAR(200) COMMENT '民宿名称',
	position VARCHAR(50) COMMENT '所在位置',
	url VARCHAR(150) COMMENT 'url链接',
	price INT COMMENT '价格',
	good_ration FLOAT COMMENT '好评率',
	total_score FLOAT COMMENT '总得分',
	hygiene_score FLOAT COMMENT '卫生得分',
	attitude_score FLOAT COMMENT '态度得分',
	picture_matching_score FLOAT COMMENT '图片吻合度',
	facilities_score FLOAT COMMENT '设施装潢',
	type VARCHAR(20) COMMENT '类型',
	house VARCHAR(20) COMMENT '房子布局',
	rent VARCHAR(20) COMMENT '租聘类型',
	bed VARCHAR(100) COMMENT '床类型',
	bed_num INT COMMENT '床数量',
	people_num INT COMMENT '最大限住人数',
	toilet_num INT COMMENT '卫生间数',
	area INT COMMENT '占地面积',
	surrounding_facilities VARCHAR(1000) COMMENT '周边设施',
	bus_line VARCHAR(1000) COMMENT '周边交通工具',
	room_comments_num INT COMMENT '评论数',
	room_master_info_url VARCHAR(150) COMMENT '房东url地址',
	room_master_info_name VARCHAR(20) COMMENT '房东昵称',
	room_master_comment_num INT COMMENT '房东评价数',
	orders JSON COMMENT '民宿其他信息',
	installation JSON COMMENT '房子内部设施',
	`comment` JSON COMMENT '民宿评论',
	created VARCHAR(200) COMMENT '入库日期'
)COMMENT '民宿表';


DROP TABLE IF EXISTS room_master_new;
CREATE TABLE room_master_new(
	master_id INT,
	`name` VARCHAR(50),
	good_ration FLOAT,
	reply_ration FLOAT,
	reciveOrder_ration FLOAT,
	hids JSON,
	created VARCHAR(200) COMMENT '入库日期'
) COMMENT '房东表';

DROP TABLE IF EXISTS comment_label;
CREATE TABLE IF NOT EXISTS comment_label(
	`id` INT AUTO_INCREMENT PRIMARY KEY,
  `hid` INT COMMENT '民宿id',
	`comment` TEXT COMMENT '评论',
	`comment_words` TEXT COMMENT '评论分词',
	`label` INT COMMENT '评论情感标签',
	`created` VARCHAR(255) COMMENT '创建时间'
)COMMENT '评论情感分析表' ;
