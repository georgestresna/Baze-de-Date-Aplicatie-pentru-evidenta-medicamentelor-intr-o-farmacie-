USE GestiuneBD

CREATE TABLE Categorie (
    id_categorie        INT IDENTITY(1,1) PRIMARY KEY,
    varsta_administrare INT,
    mod_administrare    VARCHAR(50),
    risc                CHAR(1) CHECK (risc IN ('l', 'm', 'h'))
);

CREATE TABLE Medicament (
    id_medicament INT IDENTITY(1,1) PRIMARY KEY,
    denumire       VARCHAR(50),
    producator     VARCHAR(50),
    pret           DECIMAL(10,2),   
    stoc           INT NOT NULL DEFAULT 0,             
    id_categorie   INT   
    
    FOREIGN KEY (id_categorie) REFERENCES Categorie(id_categorie)
);

CREATE TABLE Client (
    id_client        INT IDENTITY(1,1) PRIMARY KEY,
    nume             VARCHAR(50) NOT NULL,
    prenume          VARCHAR(50) NOT NULL,
    cnp              CHAR(13) UNIQUE, 
    telefon          VARCHAR(20),
    toleranta_risc   CHAR(1) CHECK (toleranta_risc IN ('l', 'm', 'h')) 
);

CREATE TABLE Reteta (
    id_reteta     INT IDENTITY(1,1) PRIMARY KEY,
    id_client     INT, 
    data_emitere  DATE NOT NULL,
    medic_prescris VARCHAR(100), 
    
    FOREIGN KEY (id_client) REFERENCES Client(id_client)
);

CREATE TABLE Medicament_Reteta (
    id_reteta     INT NOT NULL,
    id_medicament INT NOT NULL,
    cantitate     INT NOT NULL DEFAULT 0, 

    PRIMARY KEY (id_reteta, id_medicament),

    FOREIGN KEY (id_reteta) REFERENCES Reteta(id_reteta),
    FOREIGN KEY (id_medicament) REFERENCES Medicament(id_medicament)
);

CREATE TABLE Furnizor (
    id_furnizor   INT IDENTITY(1,1) PRIMARY KEY,
    denumire_f    VARCHAR(100) NOT NULL,
    adresa        VARCHAR(255),
    telefon       VARCHAR(20)
);

CREATE TABLE Medicament_Furnizor (
    id_medicament     INT NOT NULL,
    id_furnizor       INT NOT NULL,
    cantitate_med     INT NOT NULL DEFAULT 0,

    PRIMARY KEY (id_medicament, id_furnizor),

    FOREIGN KEY (id_medicament) REFERENCES Medicament(id_medicament),
    FOREIGN KEY (id_furnizor) REFERENCES Furnizor(id_furnizor)
);