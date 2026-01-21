CREATE TABLE IF NOT EXISTS `user` (
	`id_user` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`name_user` VARCHAR(120) NOT NULL,
	`surname_user` VARCHAR(120) NOT NULL,
	`email_user` VARCHAR(120) NOT NULL,
	`password_user` VARCHAR(255) NOT NULL,
	`user_role` ENUM('ADMIN', 'EMPLOYEE', 'CLIENT') NOT NULL DEFAULT 'CLIENT',
	PRIMARY KEY(`id_user`)
);


CREATE TABLE IF NOT EXISTS `client` (
	`id_client` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`id_user` INTEGER NOT NULL,
	`gender_client` ENUM('M', 'F', 'OTHER'),
	`birthday_client` DATE,
	`id_personal_adress` INTEGER NOT NULL,
	`id_professional_adress` INTEGER,
	`phone_number` VARCHAR(120),
	`review_title` VARCHAR(255),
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


CREATE TABLE IF NOT EXISTS `adress` (
	`id_adress` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`zipp_code` VARCHAR(120) NOT NULL,
	`street_name` VARCHAR(120) NOT NULL,
	`city_name` VARCHAR(120) NOT NULL,
	`country_name` VARCHAR(120) NOT NULL,
	PRIMARY KEY(`id_adress`)
);


CREATE TABLE IF NOT EXISTS `room` (
	`id_room` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`number_room` INTEGER NOT NULL,
	`id_type` INTEGER NOT NULL,
	`is_available` BOOLEAN NOT NULL,
	PRIMARY KEY(`id_room`)
);


CREATE TABLE IF NOT EXISTS `room_type` (
	`id_type` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`price_room` INTEGER NOT NULL,
	`capacity_room` INTEGER NOT NULL,
	`size_room` INTEGER NOT NULL,
	`type_name` VARCHAR(255) NOT NULL,
	PRIMARY KEY(`id_type`)
);


CREATE TABLE IF NOT EXISTS `option` (
	`id_option` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`price_option` INTEGER NOT NULL,
	`name_option` VARCHAR(255) NOT NULL,
	`price_mode` ENUM('PER_NIGHT', 'PER_PERSON_PER_NIGHT', 'ONE_TIME', 'PER_WEEK') NOT NULL,
	PRIMARY KEY(`id_option`)
);


CREATE TABLE IF NOT EXISTS `option_room_type` (
	`id` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`id_type` INTEGER NOT NULL,
	`id_option` INTEGER NOT NULL,
	PRIMARY KEY(`id`)
);


CREATE TABLE IF NOT EXISTS `booking` (
	`id_booking` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`id_client` INTEGER NOT NULL,
	`id_room` INTEGER NOT NULL,
	`begin_date` DATE NOT NULL,
	`end_date` DATE NOT NULL,
	`number_of_persons` INTEGER NOT NULL,
	`booking_price` INTEGER NOT NULL,
	`is_payed` BOOLEAN NOT NULL,
	`is_pro` BOOLEAN NOT NULL,
	`id_promocode` INTEGER NOT NULL,
	`payment_status` ENUM('PENDING', 'AUTHORIZED', 'CAPTURED', 'CANCELLED', 'REFUNDED') NOT NULL,
	`payment_token` VARCHAR(255) NOT NULL,
	PRIMARY KEY(`id_booking`)
);


CREATE TABLE IF NOT EXISTS `option_booking` (
	`id_option_booking` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`id_booking` INTEGER NOT NULL,
	`id_option` INTEGER NOT NULL,
	`option_quantity` INTEGER NOT NULL,
	PRIMARY KEY(`id_option_booking`)
);


CREATE TABLE IF NOT EXISTS `promocode` (
	`id_pomocode` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`name_promocode` VARCHAR(255) NOT NULL,
	`reduction` FLOAT NOT NULL,
	`start_date` DATE NOT NULL,
	`end_date` DATE NOT NULL,
	PRIMARY KEY(`id_pomocode`)
);


CREATE TABLE IF NOT EXISTS `news` (
	`id_news` INTEGER NOT NULL AUTO_INCREMENT UNIQUE,
	`news_title` VARCHAR(255) NOT NULL,
	`news_text` VARCHAR(255) NOT NULL,
	`publication_date` DATE NOT NULL,
	`is_published` BOOLEAN NOT NULL,
	PRIMARY KEY(`id_news`)
);



ALTER TABLE `client`
ADD CONSTRAINT `fk_client_user`
FOREIGN KEY (`id_user`) REFERENCES `user`(`id_user`)
ON UPDATE NO ACTION ON DELETE NO ACTION;

ALTER TABLE `client`
ADD CONSTRAINT `fk_client_personal_adress`
FOREIGN KEY (`id_personal_adress`) REFERENCES `adress`(`id_adress`)
ON UPDATE NO ACTION ON DELETE NO ACTION;

ALTER TABLE `client`
ADD CONSTRAINT `fk_client_professional_adress`
FOREIGN KEY (`id_professional_adress`) REFERENCES `adress`(`id_adress`)
ON UPDATE NO ACTION ON DELETE NO ACTION;

ALTER TABLE `booking`
ADD CONSTRAINT `fk_booking_client`
FOREIGN KEY (`id_client`) REFERENCES `client`(`id_client`)
ON UPDATE NO ACTION ON DELETE NO ACTION;

ALTER TABLE `booking`
ADD CONSTRAINT `fk_booking_room`
FOREIGN KEY (`id_room`) REFERENCES `room`(`id_room`)
ON UPDATE NO ACTION ON DELETE NO ACTION;

ALTER TABLE `booking`
ADD CONSTRAINT `fk_booking_promocode`
FOREIGN KEY (`id_promocode`) REFERENCES `promocode`(`id_pomocode`)
ON UPDATE NO ACTION ON DELETE NO ACTION;

ALTER TABLE `option_booking`
ADD CONSTRAINT `fk_option_booking_booking`
FOREIGN KEY (`id_booking`) REFERENCES `booking`(`id_booking`)
ON UPDATE NO ACTION ON DELETE NO ACTION;


ALTER TABLE `option_booking`
ADD CONSTRAINT `fk_option_booking_option`
FOREIGN KEY (`id_option`) REFERENCES `option`(`id_option`)
ON UPDATE NO ACTION ON DELETE NO ACTION;

ALTER TABLE `room`
ADD CONSTRAINT `fk_room_room_type`
FOREIGN KEY (`id_type`) REFERENCES `room_type`(`id_type`)
ON UPDATE NO ACTION ON DELETE NO ACTION;

ALTER TABLE `option_room_type`
ADD CONSTRAINT `fk_option_room_type_room_type`
FOREIGN KEY (`id_type`) REFERENCES `room_type`(`id_type`)
ON UPDATE NO ACTION ON DELETE NO ACTION;

ALTER TABLE `option_room_type`
ADD CONSTRAINT `fk_option_room_type_option`
FOREIGN KEY (`id_option`) REFERENCES `option`(`id_option`)
ON UPDATE NO ACTION ON DELETE NO ACTION;

