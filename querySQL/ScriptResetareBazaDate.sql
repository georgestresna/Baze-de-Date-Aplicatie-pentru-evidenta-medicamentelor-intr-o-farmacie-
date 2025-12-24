-- Pas 1: Șterge datele din tabelele de joncțiune
DELETE FROM Medicament_Reteta;
DELETE FROM Medicament_Furnizor;

-- Pas 2: Șterge datele din tabelele "copil" (care au chei străine)
DELETE FROM Reteta;
DELETE FROM Medicament;

-- Pas 3: Șterge datele din tabelele "părinte"
DELETE FROM Categorie;
DELETE FROM Client;
DELETE FROM Furnizor;
GO

-- Pas 4 (Foarte important!): Resetează contoarele IDENTITY
DBCC CHECKIDENT ('[Reteta]', RESEED, 0);
DBCC CHECKIDENT ('[Medicament]', RESEED, 0);
DBCC CHECKIDENT ('[Categorie]', RESEED, 0);
DBCC CHECKIDENT ('[Client]', RESEED, 0);
DBCC CHECKIDENT ('[Furnizor]', RESEED, 0);
GO