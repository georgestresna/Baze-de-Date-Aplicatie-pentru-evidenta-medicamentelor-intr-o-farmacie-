-- 1. INSERARE CATEGORII
INSERT INTO Categorie (varsta_administrare, mod_administrare, risc)
VALUES
(18, 'Oral', 'l'),
(6, 'Oral', 'm'),
(65, 'Injectabil', 'h'),
(0, 'Topic', 'l');

-- 2. INSERARE CLIENTI
INSERT INTO Client (nume, prenume, cnp, telefon, toleranta_risc)
VALUES
('Popescu', 'Ion', '1500520400123', '0722000111', 'l'),
('Vasilescu', 'Vasile', '1451015400333', '0755000333', 'h'),
('Dumitru', 'Elena', '2480301400987', '0766111222', 'm'),
('Ionescu', 'Maria', '2851010400222', '0744000222', 'm'),
('Georgescu', 'Ana', '2900105400444', '0733000444', 'm'),
('Stancu', 'Radu', '1750615400555', '0721000666', 'h'),
('Marinescu', 'George', '1801225400777', '0723000888', 'l'),
('Popa', 'Andrei', '5020101400666', '0770000999', 'l'),
('Dinu', 'Ioana', '6000520400111', '0771222333', 'm'),
('Stan', 'David', '5150810400222', '0799123123', 'l'),
('Ene', 'Sofia', '6181205400333', '0799456456', 'm'),
('Radu', 'Matei', '5240101400444', '0799789789', 'h');

-- 3. INSERARE FURNIZORI
INSERT INTO Furnizor (denumire_f, adresa, telefon)
VALUES
('PharmaDist S.R.L.', 'Str. Victoriei 10, Bucuresti', '0213100000'),
('MedLine S.A.', 'Bd. Unirii 5, Cluj-Napoca', '0264400000'),
('Global Drugs Inc.', 'Str. Pacurari 22, Iasi', '0232200000');

-- 4. INSERARE MEDICAMENTE
INSERT INTO Medicament (denumire, producator, pret, stoc, id_categorie)
VALUES
('Vitamina C 1000mg', 'Biofarm', 25.50, 200, 1),
('Nurofen Junior', 'Reckitt', 35.00, 150, 2),
('Aspenter', 'Terapia', 15.20, 300, 3),
('Crema Galbenele', 'Tis Farmaceutic', 12.00, 50, 4),
('Augmentin 1g', 'GSK', 45.80, 75, 1),
('Paracetamol 500mg', 'Zentiva', 8.00, 500, 1),
('Tador', 'Berlin-Chemie', 22.00, 0, 1);

-- 5. INSERARE RETETE
INSERT INTO Reteta (id_client, data_emitere, medic_prescris)
VALUES
(1, '2025-11-10', 'Dr. Marinescu'),
(2, '2025-11-11', 'Dr. Popa'),
(1, '2025-11-15', 'Dr. Marinescu'),
(4, '2025-11-15', 'Dr. Iancu'),
(1, '2025-10-20', 'Dr. Marinescu'),
(3, '2025-10-21', 'Dr. Anghel'),
(5, '2025-11-05', 'Dr. Popa'),
(8, '2025-11-10', 'Dr. Ionescu'),
(11, '2025-11-12', 'Dr. Pediatru'),
(1, '2025-11-15', 'Dr. Marinescu'),
(12, '2025-11-15', 'Dr. Pediatru');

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

-- 7. INSERARE MEDICAMENT_RETETA
INSERT INTO Medicament_Reteta (id_reteta, id_medicament, cantitate)
VALUES
(1, 3, 1),
(1, 6, 2),
(2, 3, 1),
(3, 5, 1),
(4, 6, 1),
(4, 4, 0),
(5, 2, 1),
(6, 5, 2),
(7, 2, 1),
(2, 5, 1),
(3, 7, 1);
