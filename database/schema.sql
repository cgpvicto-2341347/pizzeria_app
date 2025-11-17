-- Script de création de la base de données pour la pizzeria
-- Bases de Données 2 - Gestion de Pizzeria
-- J'utilise INDEX ici au cas où les commandes deviennent importantes, je vais pouvoir gérer
-- plus efficacement les commandes en attentes.

-- Création de la base de données
DROP DATABASE IF EXISTS pizzeria;
CREATE DATABASE pizzeria;
USE pizzeria;

-- Table des types de croûtes
CREATE TABLE croutes (
    id_croute INT PRIMARY KEY AUTO_INCREMENT,
    nom_croute VARCHAR(50) NOT NULL UNIQUE
) 

-- Table des types de sauces
CREATE TABLE sauces (
    id_sauce INT PRIMARY KEY AUTO_INCREMENT,
    nom_sauce VARCHAR(50) NOT NULL UNIQUE
) 

-- Table des garnitures
CREATE TABLE garnitures (
    id_garniture INT PRIMARY KEY AUTO_INCREMENT,
    nom_garniture VARCHAR(50) NOT NULL UNIQUE
) 

-- Table des clients
CREATE TABLE clients (
    id_client INT PRIMARY KEY AUTO_INCREMENT,
    nom VARCHAR(100) NOT NULL,
    telephone VARCHAR(20) NOT NULL,
    adresse TEXT NOT NULL,
    date_inscription TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_telephone (telephone)
) 

-- Table des commandes
CREATE TABLE commandes (
    id_commande INT PRIMARY KEY AUTO_INCREMENT,
    id_client INT NOT NULL,
    date_commande TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    statut VARCHAR(20) DEFAULT 'en_attente',
    FOREIGN KEY (id_client) REFERENCES clients(id_client) ON DELETE CASCADE,
    INDEX idx_statut (statut),
    INDEX idx_date (date_commande),
    CONSTRAINT chk_statut CHECK (statut IN ('en_attente', 'en_preparation', 'en_livraison', 'livree', 'annulee'))
) 

-- Table des pizzas (détails de chaque pizza dans une commande)
CREATE TABLE pizzas (
    id_pizza INT PRIMARY KEY AUTO_INCREMENT,
    id_commande INT NOT NULL,
    id_croute INT NOT NULL,
    id_sauce INT NOT NULL,
    prix DECIMAL(10, 2) NOT NULL DEFAULT 15.99,
    FOREIGN KEY (id_commande) REFERENCES commandes(id_commande) ON DELETE CASCADE,
    FOREIGN KEY (id_croute) REFERENCES croutes(id_croute),
    FOREIGN KEY (id_sauce) REFERENCES sauces(id_sauce)
) 

-- Table de liaison entre pizzas et garnitures 
CREATE TABLE pizza_garnitures (
    id_pizza INT NOT NULL,
    id_garniture INT NOT NULL,
    PRIMARY KEY (id_pizza, id_garniture),
    FOREIGN KEY (id_pizza) REFERENCES pizzas(id_pizza) ON DELETE CASCADE,
    FOREIGN KEY (id_garniture) REFERENCES garnitures(id_garniture)
) 

-- Table des commandes en attente de livraison
CREATE TABLE livraisons_en_attente (
    id_livraison INT PRIMARY KEY AUTO_INCREMENT,
    id_commande INT NOT NULL UNIQUE,
    date_ajout TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_commande) REFERENCES commandes(id_commande) ON DELETE CASCADE,
    INDEX idx_date_ajout (date_ajout)
) 

-- Déclencheur pour ajouter automatiquement les nouvelles commandes à la liste de livraisons
DELIMITER $$

CREATE TRIGGER after_commande_insert
AFTER INSERT ON commandes
FOR EACH ROW
BEGIN
    -- Ajouter la nouvelle commande à la liste des livraisons en attente
    INSERT INTO livraisons_en_attente (id_commande) 
    VALUES (NEW.id_commande);
END$$

DELIMITER ;

-- Déclencheur pour vérifier le nombre maximum de garnitures (4 maximum)
DELIMITER $$

CREATE TRIGGER before_garniture_insert
BEFORE INSERT ON pizza_garnitures
FOR EACH ROW
BEGIN
    DECLARE nb_garnitures INT;
    
    -- Compter le nombre de garnitures déjà présentes pour cette pizza
    SELECT COUNT(*) INTO nb_garnitures
    FROM pizza_garnitures
    WHERE id_pizza = NEW.id_pizza;
    
    -- Si déjà 4 garnitures, empêcher l'ajout
    IF nb_garnitures >= 4 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Une pizza ne peut avoir plus de 4 garnitures';
    END IF;
END$$

DELIMITER ;

-- Vue pour afficher les commandes complètes avec détails
CREATE VIEW vue_commandes_completes AS
SELECT 
    c.id_commande,
    c.date_commande,
    c.statut,
    cl.nom AS nom_client,
    cl.telephone,
    cl.adresse,
    cr.nom_croute,
    s.nom_sauce,
    p.prix,
    GROUP_CONCAT(g.nom_garniture SEPARATOR ', ') AS garnitures
FROM commandes c
JOIN clients cl ON c.id_client = cl.id_client
JOIN pizzas p ON c.id_commande = p.id_commande
JOIN croutes cr ON p.id_croute = cr.id_croute
JOIN sauces s ON p.id_sauce = s.id_sauce
LEFT JOIN pizza_garnitures pg ON p.id_pizza = pg.id_pizza
LEFT JOIN garnitures g ON pg.id_garniture = g.id_garniture
GROUP BY c.id_commande, p.id_pizza, c.date_commande, c.statut, 
         cl.nom, cl.telephone, cl.adresse, cr.nom_croute, s.nom_sauce, p.prix;

-- Procédure stockée pour compléter une livraison
DELIMITER $$

CREATE PROCEDURE completer_livraison(IN p_id_commande INT)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Erreur lors de la complétion de la livraison';
    END;
    
    START TRANSACTION;
    
    -- Mettre à jour le statut de la commande
    UPDATE commandes 
    SET statut = 'livree' 
    WHERE id_commande = p_id_commande;
    
    -- Retirer de la liste des livraisons en attente
    DELETE FROM livraisons_en_attente 
    WHERE id_commande = p_id_commande;
    
    COMMIT;
END$$

DELIMITER ;




