-- ============================================================
-- YMMO - Données de démonstration
-- ============================================================

-- Agences (siège + 12 agences)
INSERT INTO agences (nom, adresse, ville, code_postal, telephone, email, description) VALUES
('Ymmo Siège - Aix-en-Provence', '12 Cours Mirabeau', 'Aix-en-Provence', '13100', '04 42 00 00 00', 'siege@ymmo.fr', 'Siège social Ymmo'),
('Ymmo Paris 8e', '45 Avenue des Champs-Élysées', 'Paris', '75008', '01 40 00 00 01', 'paris8@ymmo.fr', 'Agence Ymmo Paris 8ème'),
('Ymmo Lyon Part-Dieu', '23 Rue de la République', 'Lyon', '69003', '04 72 00 00 02', 'lyon@ymmo.fr', 'Agence Ymmo Lyon'),
('Ymmo Marseille', '14 Rue de la Canebière', 'Marseille', '13001', '04 91 00 00 03', 'marseille@ymmo.fr', 'Agence Ymmo Marseille'),
('Ymmo Bordeaux', '8 Place des Quinconces', 'Bordeaux', '33000', '05 56 00 00 04', 'bordeaux@ymmo.fr', 'Agence Ymmo Bordeaux'),
('Ymmo Toulouse', '20 Rue d''Alsace Lorraine', 'Toulouse', '31000', '05 61 00 00 05', 'toulouse@ymmo.fr', 'Agence Ymmo Toulouse'),
('Ymmo Nice', '3 Promenade des Anglais', 'Nice', '06000', '04 93 00 00 06', 'nice@ymmo.fr', 'Agence Ymmo Nice'),
('Ymmo Nantes', '16 Rue du Commerce', 'Nantes', '44000', '02 40 00 00 07', 'nantes@ymmo.fr', 'Agence Ymmo Nantes'),
('Ymmo Strasbourg', '7 Place Kléber', 'Strasbourg', '67000', '03 88 00 00 08', 'strasbourg@ymmo.fr', 'Agence Ymmo Strasbourg'),
('Ymmo Montpellier', '9 Place de la Comédie', 'Montpellier', '34000', '04 67 00 00 09', 'montpellier@ymmo.fr', 'Agence Ymmo Montpellier'),
('Ymmo Rennes', '5 Place du Parlement', 'Rennes', '35000', '02 99 00 00 10', 'rennes@ymmo.fr', 'Agence Ymmo Rennes'),
('Ymmo Grenoble', '11 Place Victor Hugo', 'Grenoble', '38000', '04 76 00 00 11', 'grenoble@ymmo.fr', 'Agence Ymmo Grenoble'),
('Ymmo Lille', '2 Grande Place', 'Lille', '59000', '03 20 00 00 12', 'lille@ymmo.fr', 'Agence Ymmo Lille');

-- Utilisateurs (mdp: "Ymmo2024!" hashé en bcrypt)
-- Pour la démo, le hash correspond à "Ymmo2024!"
INSERT INTO utilisateurs (email, mot_de_passe, role, prenom, nom, telephone, agence_id) VALUES
('admin@ymmo.fr',     '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMAAoTHWXG8tNwn0lP1.WEJxqG', 'super_admin',   'Jean',    'Dupont',   '06 00 00 00 00', 1),
('marie.martin@ymmo.fr', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMAAoTHWXG8tNwn0lP1.WEJxqG', 'admin_agence', 'Marie',   'Martin',   '06 00 00 01 00', 2),
('pierre.durand@ymmo.fr','$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMAAoTHWXG8tNwn0lP1.WEJxqG', 'agent',        'Pierre',  'Durand',   '06 00 00 02 00', 2),
('sophie.leblanc@ymmo.fr','$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMAAoTHWXG8tNwn0lP1.WEJxqG','agent',        'Sophie',  'Leblanc',  '06 00 00 03 00', 3),
('thomas.bernard@ymmo.fr','$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMAAoTHWXG8tNwn0lP1.WEJxqG','agent',        'Thomas',  'Bernard',  '06 00 00 04 00', 4),
('client1@mail.com',  '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMAAoTHWXG8tNwn0lP1.WEJxqG', 'client',        'Lucas',   'Moreau',   '06 10 00 00 01', NULL),
('client2@mail.com',  '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMAAoTHWXG8tNwn0lP1.WEJxqG', 'client',        'Emma',    'Simon',    '06 10 00 00 02', NULL),
('client3@mail.com',  '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMAAoTHWXG8tNwn0lP1.WEJxqG', 'client',        'Hugo',    'Laurent',  '06 10 00 00 03', NULL);

-- Biens immobiliers
INSERT INTO biens (titre, description, type_bien, type_transaction, statut, prix, surface, nb_pieces, nb_chambres, nb_salles_bain, parking, balcon, jardin, annee_construction, dpe, adresse, ville, code_postal, latitude, longitude, agence_id, agent_id, en_vedette, vues) VALUES
('Appartement lumineux Marais 3P', 'Magnifique appartement haussmannien au cœur du Marais. Parquet en chêne, moulures, luminosité exceptionnelle. Immeuble de caractère avec gardien.', 'appartement', 'vente', 'disponible', 680000, 72, 3, 2, 1, 0, 1, 0, 1890, 'C', '14 Rue des Francs-Bourgeois', 'Paris', '75004', 48.8563, 2.3539, 2, 3, 1, 243),
('Maison familiale avec jardin', 'Belle maison individuelle sur 3 niveaux avec grand jardin arboré de 350m². Cuisine équipée, salon lumineux, 4 chambres. Quartier calme et résidentiel.', 'maison', 'vente', 'disponible', 485000, 145, 6, 4, 2, 1, 0, 1, 1998, 'B', '8 Impasse des Roses', 'Lyon', '69003', 45.7640, 4.8357, 3, 4, 1, 187),
('Studio meublé Vieux-Port', 'Studio entièrement rénové avec vue partielle sur le Vieux-Port. Kitchenette équipée, salle de douche. Idéal investissement locatif.', 'studio', 'location', 'disponible', 750, 22, 1, 0, 1, 0, 0, 0, 1965, 'D', '3 Quai des Belges', 'Marseille', '13001', 43.2965, 5.3765, 4, 5, 0, 98),
('Villa contemporaine Côte d''Azur', 'Somptueuse villa contemporaine avec piscine à débordement, vue mer panoramique. Matériaux premium, domotique intégrée. Terrain 800m².', 'villa', 'vente', 'disponible', 1850000, 280, 7, 5, 3, 2, 2, 1, 2018, 'A', '25 Avenue des Mimosas', 'Nice', '06200', 43.7102, 7.2620, 7, 3, 1, 512),
('T2 Bordeaux Chartrons', 'Appartement T2 rénové dans le quartier prisé des Chartrons. Double séjour, chambre spacieuse, parquet bois. Proche tramway et commerces.', 'appartement', 'vente', 'disponible', 245000, 55, 2, 1, 1, 0, 1, 0, 1930, 'D', '18 Rue Notre-Dame', 'Bordeaux', '33000', 44.8378, -0.5792, 5, 5, 0, 134),
('Maison Toulousaine avec piscine', 'Authentique maison toulousaine en briques roses avec piscine chauffée. Grand séjour, cuisine ouverte. 5 chambres dont une suite parentale.', 'maison', 'vente', 'offre_en_cours', 520000, 185, 7, 5, 2, 2, 0, 1, 1972, 'C', '45 Route de Revel', 'Toulouse', '31400', 43.5880, 1.4442, 6, 5, 0, 89),
('Local commercial Centre-ville', 'Local commercial en rez-de-chaussée, vitrine double, arrière-boutique et réserve. Emplacement numéro 1. Bail commercial 3/6/9.', 'local_commercial', 'location', 'disponible', 2200, 85, NULL, NULL, 1, 0, 0, 0, 1955, 'E', '12 Place de la Comédie', 'Montpellier', '34000', 43.6097, 3.8763, 10, 4, 0, 67),
('Appartement T4 Strasbourg', 'Grand appartement T4 proche Cathédrale. Cuisine équipée, 3 chambres, cave et garage. Copropriété bien entretenue. Quartier historique.', 'appartement', 'vente', 'disponible', 390000, 98, 4, 3, 1, 1, 0, 0, 1975, 'C', '7 Rue du Vieux-Marché', 'Strasbourg', '67000', 48.5734, 7.7521, 9, 4, 0, 156),
('Terrain constructible Nantes', 'Terrain à bâtir de 600m² dans lotissement récent. Toutes viabilités en limite. CU positif. Quartier résidentiel calme. Idéal maison individuelle.', 'terrain', 'vente', 'disponible', 98000, 600, NULL, NULL, NULL, 0, 0, 0, NULL, NULL, 'Route des Ponts', 'Nantes', '44300', 47.2184, -1.5536, 8, 4, 0, 45),
('Appartement T3 Grenoble Hypercentre', 'T3 refait à neuf au 3ème étage avec ascenseur. Vue sur la Bastille. Double vitrage, isolation thermique. Balcon filant, cave.', 'appartement', 'vente', 'disponible', 295000, 68, 3, 2, 1, 0, 1, 0, 1968, 'B', '5 Place Victor Hugo', 'Grenoble', '38000', 45.1875, 5.7245, 12, 4, 1, 203),
('Maison de ville Rennes', 'Charmante maison de ville en plein centre de Rennes. 3 niveaux, jardin privatif, combles aménageables. Nombreux commerces à pied.', 'maison', 'vente', 'disponible', 335000, 110, 5, 3, 2, 0, 0, 1, 1920, 'D', '3 Rue Saint-Mélaine', 'Rennes', '35000', 48.1173, -1.6778, 11, 4, 0, 118),
('Bureau open-space Lille', 'Plateau de bureaux lumineux en centre d''affaires. Climatisation, fibre optique, salles de réunion. Parking privatif. Idéal PME.', 'bureau', 'location', 'disponible', 3500, 120, NULL, NULL, 2, 6, 0, 0, 2005, 'B', '10 Place du Théâtre', 'Lille', '59800', 50.6292, 3.0573, 13, 5, 0, 82),
('Appartement neuf Aix T2', 'Programme neuf BBC. T2 avec terrasse de 15m², cuisine ouverte, parquet continu. Parking en sous-sol inclus. Livraison T3 2025.', 'appartement', 'vente', 'disponible', 285000, 50, 2, 1, 1, 1, 1, 0, 2025, 'A', '22 Boulevard du Roi René', 'Aix-en-Provence', '13100', 43.5297, 5.4474, 1, 3, 1, 167),
('Immeuble de rapport Paris 20e', 'Immeuble entier de 6 appartements loués, rendement brut 5,2%. Travaux récents (toiture, façade). Excellent emplacement.', 'immeuble', 'vente', 'disponible', 1200000, 380, 6, 10, 6, 0, 0, 0, 1910, 'E', '56 Rue de Belleville', 'Paris', '75020', 48.8699, 2.3850, 2, 3, 0, 78),
('Villa Bordelaise vignoble', 'Propriété viticole avec château XVIIIe, chai, vignes AOC Bordeaux. 3,5 hectares. Rénovée avec goût. Idéal résidence principale ou B&B.', 'villa', 'vente', 'disponible', 980000, 320, 8, 6, 4, 4, 2, 1, 1782, 'D', 'Lieu-dit Château des Pins', 'Bordeaux', '33370', 44.8950, -0.4950, 5, 5, 1, 421);

-- Images des biens
INSERT INTO images_biens (bien_id, url, est_principale, ordre) VALUES
(1,  'https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=800', 1, 0),
(1,  'https://images.unsplash.com/photo-1502005229762-cf1b2da7c5d6?w=800', 0, 1),
(2,  'https://images.unsplash.com/photo-1568605114967-8130f3a36994?w=800', 1, 0),
(2,  'https://images.unsplash.com/photo-1570129477492-45c003edd2be?w=800', 0, 1),
(3,  'https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=800', 1, 0),
(4,  'https://images.unsplash.com/photo-1613490493576-7fde63acd811?w=800', 1, 0),
(4,  'https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=800', 0, 1),
(5,  'https://images.unsplash.com/photo-1493809842364-78817add7ffb?w=800', 1, 0),
(6,  'https://images.unsplash.com/photo-1512917774080-9991f1c4c750?w=800', 1, 0),
(7,  'https://images.unsplash.com/photo-1497366216548-37526070297c?w=800', 1, 0),
(8,  'https://images.unsplash.com/photo-1484154218962-a197022b5858?w=800', 1, 0),
(9,  'https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=800', 1, 0),
(10, 'https://images.unsplash.com/photo-1522771739844-6a9f6d5f14af?w=800', 1, 0),
(11, 'https://images.unsplash.com/photo-1449844908441-8829872d2607?w=800', 1, 0),
(12, 'https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800', 1, 0),
(13, 'https://images.unsplash.com/photo-1574362848149-11496d93a7c7?w=800', 1, 0),
(14, 'https://images.unsplash.com/photo-1460317442991-0ec209397118?w=800', 1, 0),
(15, 'https://images.unsplash.com/photo-1590766740743-0bb25f38cc08?w=800', 1, 0);

-- Transactions historiques (pour l'analyse de données)
INSERT INTO type_transactions (bien_id, acheteur_id, agent_id, agence_id, prix_vente, date_signature, type_type_transaction, ville, type_bien, surface) VALUES
(1,  6, 3, 2,  650000, '2024-01-15', 'vente',    'Paris',        'appartement', 72),
(2,  7, 4, 3,  470000, '2024-02-20', 'vente',    'Lyon',         'maison',      145),
(3,  8, 5, 4,  720,    '2024-03-05', 'location', 'Marseille',    'studio',      22),
(4,  6, 3, 2,  1750000,'2024-03-18', 'vente',    'Nice',         'villa',       280),
(5,  7, 5, 5,  235000, '2024-04-10', 'vente',    'Bordeaux',     'appartement', 55),
(6,  8, 5, 6,  510000, '2024-04-25', 'vente',    'Toulouse',     'maison',      185),
(7,  6, 4, 10, 2100,   '2024-05-03', 'location', 'Montpellier',  'local_commercial', 85),
(8,  7, 4, 9,  380000, '2024-05-22', 'vente',    'Strasbourg',   'appartement', 98),
(9,  8, 4, 8,  95000,  '2024-06-14', 'vente',    'Nantes',       'terrain',     600),
(10, 6, 4, 12, 285000, '2024-06-30', 'vente',    'Grenoble',     'appartement', 68),
(11, 7, 4, 11, 325000, '2024-07-08', 'vente',    'Rennes',       'maison',      110),
(12, 8, 5, 13, 3400,   '2024-07-19', 'location', 'Lille',        'bureau',      120),
(13, 6, 3, 1,  278000, '2024-08-05', 'vente',    'Aix-en-Provence','appartement',50),
(14, 7, 3, 2,  1150000,'2024-08-28', 'vente',    'Paris',        'immeuble',    380),
(15, 8, 5, 5,  960000, '2024-09-12', 'vente',    'Bordeaux',     'villa',       320),
(1,  6, 3, 2,  695000, '2024-10-01', 'vente',    'Paris',        'appartement', 80),
(2,  7, 4, 3,  490000, '2024-10-15', 'vente',    'Lyon',         'maison',      160),
(5,  8, 5, 5,  255000, '2024-11-03', 'vente',    'Bordeaux',     'appartement', 60),
(8,  6, 4, 9,  400000, '2024-11-20', 'vente',    'Strasbourg',   'appartement', 105),
(10, 7, 4, 12, 310000, '2024-12-05', 'vente',    'Grenoble',     'appartement', 75),
(4,  8, 3, 7,  1900000,'2024-12-20', 'vente',    'Nice',         'villa',       300),
(13, 6, 3, 1,  295000, '2025-01-10', 'vente',    'Aix-en-Provence','appartement',52),
(11, 7, 4, 11, 345000, '2025-01-25', 'vente',    'Rennes',       'maison',      115),
(6,  8, 5, 6,  535000, '2025-02-08', 'vente',    'Toulouse',     'maison',      190),
(3,  6, 5, 4,  780,    '2025-02-20', 'location', 'Marseille',    'studio',      25),
(1,  7, 3, 2,  710000, '2025-03-05', 'vente',    'Paris',        'appartement', 78),
(15, 8, 5, 5,  1010000,'2025-03-18', 'vente',    'Bordeaux',     'villa',       330),
(9,  6, 4, 8,  102000, '2025-04-02', 'vente',    'Nantes',       'terrain',     650),
(12, 7, 5, 13, 3600,   '2025-04-15', 'location', 'Lille',        'bureau',      130),
(14, 8, 3, 2,  1250000,'2025-04-28', 'vente',    'Paris',        'immeuble',    400);

-- Demandes de contact
INSERT INTO demandes (bien_id, client_id, agent_id, nom_contact, email_contact, tel_contact, message, statut) VALUES
(1, 6, 3, 'Lucas Moreau', 'client1@mail.com', '06 10 00 00 01', 'Je suis très intéressé par cet appartement. Puis-je organiser une visite la semaine prochaine ?', 'en_cours'),
(4, 7, 3, 'Emma Simon', 'client2@mail.com', '06 10 00 00 02', 'Bonjour, pouvez-vous me donner plus d''informations sur cette villa ? Notamment la vue mer et les équipements.', 'nouvelle'),
(2, 8, 4, 'Hugo Laurent', 'client3@mail.com', '06 10 00 00 03', 'La maison m''intéresse beaucoup. Le jardin est-il entretenu ? Y a-t-il des travaux à prévoir ?', 'traitee');

-- Offres
INSERT INTO offres (bien_id, client_id, montant, message, statut) VALUES
(1, 6, 650000, 'Je propose 650 000€ pour cet appartement, sous réserve d''obtention de prêt.', 'en_attente'),
(4, 7, 1750000, 'Offre ferme à 1 750 000€, financement confirmé par notre banque.', 'en_attente');

-- Favoris
INSERT INTO favoris (client_id, bien_id) VALUES
(6, 1), (6, 4), (6, 13),
(7, 2), (7, 6), (7, 15),
(8, 3), (8, 10), (8, 11);
