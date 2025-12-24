-- 1. INSERARE CATEGORII
INSERT INTO Categorie (varsta_administrare, mod_administrare, risc)
VALUES
(18, 'Oral', 'l'),          -- ID 1
(6, 'Oral', 'm'),           -- ID 2
(65, 'Injectabil', 'h'),    -- ID 3
(0, 'Topic', 'l');          -- ID 4
GO

-- 2. INSERARE CLIENTI
INSERT INTO Client (nume, prenume, cnp, telefon, toleranta_risc)
VALUES
('Popescu', 'Ion', '1500520400123', '0722000111', 'l'),    -- ID 1
('Vasilescu', 'Vasile', '1451015400333', '0755000333', 'h'), -- ID 2
('Dumitru', 'Elena', '2480301400987', '0766111222', 'm'),   -- ID 3
('Ionescu', 'Maria', '2851010400222', '0744000222', 'm'),   -- ID 4
('Georgescu', 'Ana', '2900105400444', '0733000444', 'm'),   -- ID 5
('Stancu', 'Radu', '1750615400555', '0721000666', 'h'),      -- ID 6
('Marinescu', 'George', '1801225400777', '0723000888', 'l'),-- ID 7
('Popa', 'Andrei', '5020101400666', '0770000999', 'l'),      -- ID 8
('Dinu', 'Ioana', '6000520400111', '0771222333', 'm'),       -- ID 9
('Stan', 'David', '5150810400222', '0799123123', 'l'),      -- ID 10
('Ene', 'Sofia', '6181205400333', '0799456456', 'm'),       -- ID 11
('Radu', 'Matei', '5240101400444', '0799789789', 'h');      -- ID 12
GO

-- 3. INSERARE FURNIZORI
INSERT INTO Furnizor (denumire_f, adresa, telefon)
VALUES
('PharmaDist S.R.L.', 'Str. Victoriei 10, Bucuresti', '0213100000'), -- ID 1
('MedLine S.A.', 'Bd. Unirii 5, Cluj-Napoca', '0264400000'),      -- ID 2
('Global Drugs Inc.', 'Str. Pacurari 22, Iasi', '0232200000');     -- ID 3
GO

-- 4. INSERARE MEDICAMENTE
INSERT INTO Medicament (denumire, producator, pret, stoc, id_categorie)
VALUES
('Vitamina C 1000mg', 'Biofarm', 25.50, 200, 1), -- ID 1
('Nurofen Junior', 'Reckitt', 35.00, 150, 2), -- ID 2
('Aspenter', 'Terapia', 15.20, 300, 3), -- ID 3
('Crema Galbenele', 'Tis Farmaceutic', 12.00, 50, 4), -- ID 4
('Augmentin 1g', 'GSK', 45.80, 75, 1), -- ID 5
('Paracetamol 500mg', 'Zentiva', 8.00, 500, 1), -- ID 6
('Tador', 'Berlin-Chemie', 22.00, 0, 1); -- ID 7
GO

-- 5. INSERARE RETETE (Bloc unic, combinat)
-- Am pus ambele tale blocuri de Reteta intr-unul singur.
-- ID-urile vor fi generate automat de la 1 la 11.
INSERT INTO Reteta (id_client, data_emitere, medic_prescris)
VALUES
(1, '2025-11-10', 'Dr. Marinescu'), -- ID 1 (Pt. Client 1)
(2, '2025-11-11', 'Dr. Popa'),      -- ID 2 (Pt. Client 2)
(1, '2025-11-15', 'Dr. Marinescu'), -- ID 3 (Pt. Client 1)
(4, '2025-11-15', 'Dr. Iancu'),     -- ID 4 (Pt. Client 4)
(1, '2025-10-20', 'Dr. Marinescu'), -- ID 5 (Pt. Client 1)
(3, '2025-10-21', 'Dr. Anghel'),    -- ID 6 (Pt. Client 3)
(5, '2025-11-05', 'Dr. Popa'),      -- ID 7 (Pt. Client 5)
(8, '2025-11-10', 'Dr. Ionescu'),   -- ID 8 (Pt. Client 8)
(11, '2025-11-12', 'Dr. Pediatru'), -- ID 9 (Pt. Client 11)
(1, '2025-11-15', 'Dr. Marinescu'), -- ID 10 (Pt. Client 1)
(12, '2025-11-15', 'Dr. Pediatru'); -- ID 11 (Pt. Client 12)
GO

-- 6. INSERARE MEDICAMENT_FURNIZOR
INSERT INTO Medicament_Furnizor (id_medicament, id_furnizor, cantitate_med)
VALUES
(1, 1, 1000), 
(1, 2, 500),  
(2, 1, 300),  
(3, 3, 4000), 
(5, 1, 250),  
(6, 2, 5000), 
(7, 3, 100);  
GO

-- 7. INSERARE MEDICAMENT_RETETA (Bloc unic, combinat și corectat)
-- Acum ID-urile retetelor (1-11) se potrivesc
INSERT INTO Medicament_Reteta (id_reteta, id_medicament, cantitate)
VALUES
-- Am combinat toate inregistrarile din blocurile tale
(1, 3, 1),  -- Reteta 1 -> Aspenter
(1, 6, 2),  -- Reteta 1 -> Paracetamol
(2, 3, 1),  -- Reteta 2 -> Aspenter
(3, 5, 1),  -- Reteta 3 -> Augmentin
(4, 6, 1),  -- Reteta 4 -> Paracetamol
(4, 4, DEFAULT), -- Reteta 4 -> Crema Galbenele (Test DEFAULT 0)
(5, 2, 1),  -- Reteta 5 -> Nurofen Junior
(6, 5, 2),  -- Reteta 6 -> Augmentin
(7, 2, 1),  -- Reteta 7 -> Nurofen Junior
-- Am adaugat si inregistrarile care lipseau din primul tau bloc
(2, 5, 1),  -- Reteta 2 -> Augmentin
(3, 7, 1);  -- Reteta 3 -> Tador (stoc 0)
GO