CREATE TABLE IF NOT EXISTS `user` (
	`id_user` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`name_user` VARCHAR(40) NOT NULL,
	`surname_user` VARCHAR(40) NOT NULL,
	`email_user` VARCHAR(50) NOT NULL UNIQUE,
	`password_user` VARCHAR(30) NOT NULL,
	`user_role` ENUM('ADMIN', 'EMPLOYEE', 'CLIENT') NOT NULL DEFAULT 'CLIENT',
	PRIMARY KEY(`id_user`)
);
CREATE INDEX idx_user_name ON user(name_user);
CREATE INDEX idx_surname_user ON user(surname_user);
CREATE INDEX idx_email_user ON user(email_user);

CREATE TABLE IF NOT EXISTS `client` (
	`id_client` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`id_user` INTEGER NOT NULL,
	`gender_client` ENUM('M', 'F', 'OTHER'),
	`birthday_client` DATE,
	`id_personal_adress` INTEGER NOT NULL,
	`id_professional_adress` INTEGER,
	`phone_number` INTEGER,
	`review_title` VARCHAR(30),
	`review_text` VARCHAR(255),
	`review_note` INTEGER,
	`nb_booking` INTEGER NOT NULL,
	`gdpr_consent_date` DATE NOT NULL,
	`data_retention_limit` DATE NOT NULL,
	`is_anonymized` BOOLEAN NOT NULL,
	`review_created_at` DATE,
	`revew_is_published` BOOLEAN NOT NULL,
	PRIMARY KEY(`id_client`)
);

CREATE INDEX idx_birthday_client ON client(birthday_client);
CREATE INDEX idx_phone_number ON client(phone_number);
CREATE INDEX idx_nb_booking ON client(nb_booking);
CREATE INDEX idx_data_retention_limit ON client(data_retention_limit);


CREATE TABLE IF NOT EXISTS `adress` (
	`id_adress` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`zipp_code` VARCHAR(32) NOT NULL,
	`street_name` VARCHAR(60) NOT NULL,
	`city_name` VARCHAR(90) NOT NULL,
	`country_name` VARCHAR(55) NOT NULL,
	PRIMARY KEY(`id_adress`)
);

CREATE INDEX idx_country_name ON adress(country_name);


CREATE TABLE IF NOT EXISTS `room` (
	`id_room` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`room_number` INTEGER NOT NULL,
	`id_type` INTEGER NOT NULL,
	`is_available` BOOLEAN NOT NULL,
	PRIMARY KEY(`id_room`)
);

CREATE INDEX idx_room_number ON room(room_number);
CREATE INDEX idx_id_type ON room(id_type);


CREATE TABLE IF NOT EXISTS `room_type` (
	`id_type` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`price_room` INTEGER NOT NULL,
	`capacity_room` INTEGER NOT NULL,
	`size_room` INTEGER NOT NULL,
	`type_name` VARCHAR(30) NOT NULL,
	PRIMARY KEY(`id_type`)
);

CREATE INDEX idx_capacity_room ON room_type(capacity_room);


CREATE TABLE IF NOT EXISTS `service` (
	`id_service` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`price_service` INTEGER NOT NULL,
	`name_service` VARCHAR(30) NOT NULL,
	`price_mode` ENUM('PER_NIGHT', 'PER_PERSON_PER_NIGHT', 'ONE_TIME', 'PER_WEEK') NOT NULL DEFAULT 'ONE_TIME',
	PRIMARY KEY(`id_service`)
);

CREATE INDEX idx_name_service ON `service`(name_service);


CREATE TABLE IF NOT EXISTS `service_room_type` (
	`id` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`id_type` INTEGER NOT NULL,
	`id_service` INTEGER NOT NULL,
	PRIMARY KEY(`id`)
);


CREATE TABLE IF NOT EXISTS `booking` (
	`id_booking` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`id_client` INTEGER NOT NULL,
	`id_room` INTEGER NOT NULL,
	`begin_date` DATE NOT NULL,
	`end_date` DATE NOT NULL,
	`person_count` INTEGER NOT NULL,
	`booking_price` INTEGER NOT NULL,
	`is_payed` BOOLEAN NOT NULL,
	`is_pro` BOOLEAN NOT NULL,
	`id_promocode` INTEGER,
	`payment_status` ENUM('PENDING', 'AUTHORIZED', 'CAPTURED', 'CANCELLED', 'REFUNDED') NOT NULL,
	`payment_token` VARCHAR(16) NOT NULL,
	PRIMARY KEY(`id_booking`)
);

CREATE INDEX idx_begin_date ON booking(begin_date);
CREATE INDEX idx_end_date ON booking(end_date);
CREATE INDEX idx_booking_price ON booking(booking_price);
CREATE INDEX idx_payment_status ON booking(payment_status);

CREATE TABLE IF NOT EXISTS `service_booking` (
	`id_service_booking` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`id_booking` INTEGER NOT NULL,
	`id_service` INTEGER NOT NULL,
	`service_quantity` INTEGER NOT NULL,
	PRIMARY KEY(`id_service_booking`)
);


CREATE TABLE IF NOT EXISTS `promocode` (
	`id_pomocode` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`name_promocode` VARCHAR(30) NOT NULL,
	`reduction` FLOAT NOT NULL,
	`start_date` DATE NOT NULL,
	`end_date` DATE NOT NULL,
	PRIMARY KEY(`id_pomocode`)
);

CREATE INDEX idx_name_promocode ON promocode(name_promocode);
CREATE INDEX idx_start_date ON promocode(start_date);
CREATE INDEX idx_end_date_promocode ON promocode(end_date);


CREATE TABLE IF NOT EXISTS `news` (
	`id_news` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`news_title` VARCHAR(30) NOT NULL,
	`news_text` VARCHAR(255) NOT NULL,
	`publication_date` DATE NOT NULL,
	`is_published` BOOLEAN NOT NULL,
	PRIMARY KEY(`id_news`)
);

CREATE INDEX idx_publication_date ON news(publication_date);


ALTER TABLE `client`
ADD FOREIGN KEY(`id_user`) REFERENCES `user`(`id_user`);

ALTER TABLE `client`
ADD FOREIGN KEY(`id_personal_adress`) REFERENCES `adress`(`id_adress`);

ALTER TABLE `client`
ADD FOREIGN KEY(`id_professional_adress`) REFERENCES `adress`(`id_adress`);

ALTER TABLE `booking`
ADD FOREIGN KEY(`id_client`) REFERENCES `client`(`id_client`);

ALTER TABLE `booking`
ADD FOREIGN KEY(`id_room`) REFERENCES `room`(`id_room`);

ALTER TABLE `booking`
ADD FOREIGN KEY(`id_promocode`) REFERENCES `promocode`(`id_pomocode`);

ALTER TABLE `room`
ADD FOREIGN KEY(`id_type`) REFERENCES `room_type`(`id_type`);

ALTER TABLE `service_booking`
ADD FOREIGN KEY(`id_booking`) REFERENCES `booking`(`id_booking`);

ALTER TABLE `service_booking`
ADD FOREIGN KEY(`id_service`) REFERENCES `service`(`id_service`);

ALTER TABLE `service_room_type`
ADD FOREIGN KEY(`id_type`) REFERENCES `room_type`(`id_type`);

ALTER TABLE `service_room_type`
ADD FOREIGN KEY(`id_service`) REFERENCES `service`(`id_service`);

ALTER TABLE `client`
ADD CONSTRAINT check_review_note CHECK (review_note IS NULL OR review_note BETWEEN 1 AND 10);