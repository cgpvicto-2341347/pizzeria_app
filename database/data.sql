USE pizzeria;

-- ================================
-- INSERTION DES TYPES DE CROÛTES
-- ================================
INSERT INTO croutes (nom_croute) VALUES
('Classique'),
('Mince'),
('Épaisse');

-- ================================
-- INSERTION DES SAUCES
-- ================================
INSERT INTO sauces (nom_sauce) VALUES
('Tomate'),
('Spaghetti'),
('Alfredo');

-- ================================
-- INSERTION DES GARNITURES
-- ================================
INSERT INTO garnitures (nom_garniture) VALUES
('Pepperoni'),
('Champignons'),
('Oignons'),
('Poivrons'),
('Olives'),
('Anchois'),
('Bacon'),
('Poulet'),
('Maïs'),
('Fromage'),
('Piments forts');

-- ================================
-- INSERTION DES CLIENTS
-- ================================
INSERT INTO clients (nom, telephone, adresse) VALUES
('Claude Mbessa', '819-555-1234', '257 rue des Érables, Victoriaville'),
('Marie Tremblay', '819-555-5487', '420 rue des Lilas, Québec'),
('Jean-Pierre Lavoie', '418-555-9988', '89 boulevard Charest, Québec');

-- ================================
-- INSERTION DES COMMANDES
-- Le trigger after_commande_insert
-- ajoute automatiquement dans livraisons_en_attente
-- ================================
INSERT INTO commandes (id_client, statut) VALUES
(1, 'en_attente'),
(2, 'en_preparation'),
(3, 'en_attente');

-- ================================
-- INSERTION DES PIZZAS
-- ================================
-- Commande 1 -> 2 pizzas
INSERT INTO pizzas (id_commande, id_croute, id_sauce, prix) VALUES
(1, 1, 1, 17.99),   -- Pizza 1
(1, 2, 3, 19.49);  -- Pizza 2

-- Commande 2 -> 1 pizza
INSERT INTO pizzas (id_commande, id_croute, id_sauce, prix) VALUES
(2, 3, 1, 16.75);  -- Pizza 3

-- Commande 3 -> 2 pizzas
INSERT INTO pizzas (id_commande, id_croute, id_sauce, prix) VALUES
(3, 1, 2, 18.50),  -- Pizza 4
(3, 2, 1, 14.99);  -- Pizza 5

-- ================================
-- INSERTION DES GARNITURES POUR CHAQUE PIZZA
-- (max 4 par pizza : respect du trigger)
-- ================================

-- Pizza 1 
INSERT INTO pizza_garnitures (id_pizza, id_garniture) VALUES
(1, 1), -- Pepperoni
(1, 10), -- Fromage
(1, 2); -- Champignons

-- Pizza 2 
INSERT INTO pizza_garnitures (id_pizza, id_garniture) VALUES
(2, 4), -- Poivrons
(2, 3), -- Oignons
(2, 10), -- Fromage
(2, 5); -- Olives

-- Pizza 3 
INSERT INTO pizza_garnitures (id_pizza, id_garniture) VALUES
(3, 7), -- Bacon
(3, 10); -- Fromage

-- Pizza 4 
INSERT INTO pizza_garnitures (id_pizza, id_garniture) VALUES
(4, 8), -- Poulet
(4, 10), -- Fromage
(4, 11); -- Piments forts

-- Pizza 5 
INSERT INTO pizza_garnitures (id_pizza, id_garniture) VALUES
(5, 1), -- Pepperoni
(5, 3); -- Oignons