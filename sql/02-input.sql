
SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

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

-- 3. TABLE `client` (1 client = 1 user, uniquement les users avec role CLIENT)
INSERT INTO `client` (`id_user`, `gender_client`, `birthday_client`, `id_personal_adress`, `id_professional_adress`, `phone_number`, `review_title`, `review_text`, `review_note`, `nb_booking`, `gdpr_consent_date`, `data_retention_limit`, `is_anonymized`, `review_created_at`, `revew_is_published`) VALUES
(3, 'F', '1985-09-30', 1, 2, 612345678, 'Super séjour', 'Très bon hôtel', 5, 3, '2023-01-01', '2024-01-01', 0, '2023-02-01', 1),
(4, 'M', '1975-02-20', 3, NULL, 634567890, 'Correct', 'Rien à dire', 3, 1, '2023-05-01', '2024-05-01', 0, '2023-06-01', 1);

-- 4. TABLE `room_type`
INSERT INTO `room_type` (`price_room`, `capacity_room`, `size_room`, `type_name`) VALUES
(100, 2, 20, 'Standard'),
(150, 3, 30, 'Deluxe'),
(200, 4, 40, 'Suite'),
(80, 1, 15, 'Single'),
(120, 2, 25, 'Double');

-- 5. TABLE `room`
INSERT INTO `room` (`room_number`, `id_type`, `is_available`) VALUES
(101, 1, 1),
(102, 2, 1),
(103, 3, 0),
(104, 4, 1),
(105, 5, 0);

-- 6. TABLE `service`
INSERT INTO `service` (`price_service`, `name_service`, `price_mode`) VALUES
(20, "Petit déjeuner", 'PER_PERSON_PER_NIGHT'),
(50, 'Spa', 'PER_PERSON_PER_NIGHT'),
(10, 'Parking', 'ONE_TIME'),
(100, 'Visite guidée', 'ONE_TIME'),
(200, 'Location voiture', 'PER_WEEK');

-- 7. TABLE `service_room_type`
INSERT INTO `service_room_type` (`id_type`, `id_service`) VALUES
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

-- 9. TABLE `booking` (id_client 1=Clara, 2=David)
INSERT INTO `booking` (`id_client`, `id_room`, `begin_date`, `end_date`, `person_count`, `booking_price`, `is_payed`, `is_pro`, `id_promocode`, `payment_status`, `payment_token`) VALUES
(1, 1, '2024-01-10', '2024-01-15', 2, 500, 1, 0, 1, 'CAPTURED', 'TOKEN123'),
(2, 2, '2024-02-05', '2024-02-10', 3, 750, 0, 1, 2, 'PENDING', 'TOKEN124'),
(1, 3, '2024-03-01', '2024-03-05', 1, 200, 1, 0, 3, 'AUTHORIZED', 'TOKEN125'),
(2, 4, '2024-04-12', '2024-04-16', 1, 150, 1, 1, 4, 'REFUNDED', 'TOKEN126'),
(1, 5, '2024-05-20', '2024-05-25', 2, 600, 0, 0, 5, 'CANCELLED', 'TOKEN127');

-- 10. TABLE `service_booking`
INSERT INTO `service_booking` (`id_booking`, `id_service`, `service_quantity`) VALUES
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
