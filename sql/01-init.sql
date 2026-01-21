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




-- INSERTS DES DONNEES (fictives) 


-- 1. TABLE `user`
INSERT INTO `user` (`name_user`, `surname_user`, `email_user`, `password_user`, `user_role`) VALUES
('Alice', 'Dupont', 'alice.dupont@mail.com', 'password1', 'ADMIN'),
('Bob', 'Martin', 'bob.martin@mail.com', 'password2', 'EMPLOYEE'),
('Clara', 'Lefevre', 'clara.lefevre@mail.com', 'password3', 'CLIENT'),
('David', 'Petit', 'david.petit@mail.com', 'password4', 'CLIENT'),
('Eva', 'Moreau', 'eva.moreau@mail.com', 'password5', 'EMPLOYEE');

-- 2. TABLE `adress`
INSERT INTO `adress` (`zipp_code`, `street_name`, `city_name`, `country_name`) VALUES
('75001', 'Rue de Rivoli', 'Paris', 'France'),
('69001', 'Rue de la République', 'Lyon', 'France'),
('13001', 'Cours Julien', 'Marseille', 'France'),
('31000', 'Rue Saint-Rome', 'Toulouse', 'France'),
('44000', 'Rue de la Bourse', 'Nantes', 'France');

-- 3. TABLE `client`
INSERT INTO `client` (`id_user`, `gender_client`, `birthday_client`, `id_personal_adress`, `id_professional_adress`, `phone_number`, `review_title`, `review_text`, `review_note`, `nb_booking`, `gdpr_consent_date`, `data_retention_limit`, `is_anonymized`, `review_created_at`, `revew_is_published`) VALUES
(3, 'F', '1990-05-12', 1, 2, '0612345678', 'Super séjour', 'Très bon hôtel', 5, 3, '2023-01-01', '2024-01-01', 0, '2023-02-01', 1),
(3, 'F', '1985-09-30', 2, 3, '0623456789', 'Bien', 'Confortable', 4, 2, '2023-03-01', '2024-03-01', 0, '2023-04-01', 1),
(5, 'M', '1975-02-20', 3, NULL, '0634567890', 'Correct', 'Rien à dire', 3, 1, '2023-05-01', '2024-05-01', 0, '2023-06-01', 1),
(5, 'M', '1980-07-15', 4, 5, '0645678901', 'Excellent', 'Service top', 5, 4, '2023-07-01', '2024-07-01', 0, '2023-08-01', 1),
(3, 'F', '1995-12-10', 5, NULL, '0656789012', 'Moyen', 'Pas mal', 3, 2, '2023-09-01', '2024-09-01', 0, '2023-10-01', 1);

-- 4. TABLE `room_type`
INSERT INTO `room_type` (`price_room`, `capacity_room`, `size_room`, `type_name`) VALUES
(100, 2, 20, 'Standard'),
(150, 3, 30, 'Deluxe'),
(200, 4, 40, 'Suite'),
(80, 1, 15, 'Single'),
(120, 2, 25, 'Double');

-- 5. TABLE `room`
INSERT INTO `room` (`number_room`, `id_type`, `is_available`) VALUES
(101, 1, 1),
(102, 2, 1),
(103, 3, 0),
(104, 4, 1),
(105, 5, 0);

-- 6. TABLE `option`
INSERT INTO `option` (`price_option`, `name_option`, `price_mode`) VALUES
(20, 'Petit déjeuner', 'PER_PERSON_PER_NIGHT'),
(50, 'Spa', 'PER_PERSON_PER_NIGHT'),
(10, 'Parking', 'ONE_TIME'),
(100, 'Visite guidée', 'ONE_TIME'),
(200, 'Location voiture', 'PER_WEEK');

-- 7. TABLE `option_room_type`
INSERT INTO `option_room_type` (`id_type`, `id_option`) VALUES
(1, 1),
(2, 2),
(3, 3),
(4, 4),
(5, 5);

-- 8. TABLE `promocode`
INSERT INTO `promocode` (`name_promocode`, `reduction`, `start_date`, `end_date`) VALUES
('SUMMER23', 10.0, '2023-06-01', '2023-08-31'),
('WINTER23', 15.0, '2023-12-01', '2024-02-28'),
('SPRING23', 5.0, '2023-03-01', '2023-05-31'),
('AUTUMN23', 20.0, '2023-09-01', '2023-11-30'),
('NEWYEAR24', 25.0, '2023-12-31', '2024-01-31');

-- 9. TABLE `booking`
INSERT INTO `booking` (`id_client`, `id_room`, `begin_date`, `end_date`, `number_of_persons`, `booking_price`, `is_payed`, `is_pro`, `id_promocode`, `payment_status`, `payment_token`) VALUES
(1, 1, '2024-01-10', '2024-01-15', 2, 500, 1, 0, 1, 'CAPTURED', 'TOKEN123'),
(2, 2, '2024-02-05', '2024-02-10', 3, 750, 0, 1, 2, 'PENDING', 'TOKEN124'),
(3, 3, '2024-03-01', '2024-03-05', 1, 200, 1, 0, 3, 'AUTHORIZED', 'TOKEN125'),
(4, 4, '2024-04-12', '2024-04-16', 1, 150, 1, 1, 4, 'REFUNDED', 'TOKEN126'),
(5, 5, '2024-05-20', '2024-05-25', 2, 600, 0, 0, 5, 'CANCELLED', 'TOKEN127');

-- 10. TABLE `option_booking`
INSERT INTO `option_booking` (`id_booking`, `id_option`, `option_quantity`) VALUES
(1, 1, 2),
(2, 2, 3),
(3, 3, 1),
(4, 4, 1),
(5, 5, 1);

-- 11. TABLE `news`
INSERT INTO `news` (`news_title`, `news_text`, `publication_date`, `is_published`) VALUES
('Ouverture saison 2024', 'Nous sommes prêts pour accueillir nos clients.', '2024-01-01', 1),
('Nouvelle suite Deluxe', 'Découvrez notre nouvelle suite avec vue mer.', '2024-02-15', 1),
('Promotion été', 'Réservez maintenant et bénéficiez de -10%.', '2024-03-01', 1),
('Travaux rénovation', 'Le hall de l’hôtel sera rénové.', '2024-03-20', 0),
('Concours photo', 'Participez à notre concours Instagram.', '2024-04-01', 1);
