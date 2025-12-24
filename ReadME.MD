# DOCUMENTAȚIE PROIECT: Gestiune Farmacie (Farmacie Manager)

**Student:** Stresna George 
**Grupa:** 332AB
**Tehnologii:** Python (Flask), MySQL, HTML/CSS

---

## 1. Definirea Cerințelor
*(Cerința 1 din Barem)*

Scopul proiectului este dezvoltarea unei aplicații web pentru informatizarea activității dintr-o farmacie. Aplicația rezolvă problemele legate de evidența manuală a stocurilor și a pacienților.

### Funcționalități Principale

- **Gestiune Catalog:** Evidența medicamentelor, categoriilor și a clienților.
- **Tranzacții:** Emiterea rețetelor cu scădere automată din stoc.
- **Alerte:** Notificarea automată a farmacistului când un stoc devine critic.
- **Rapoarte:** Statistici complexe despre vânzări și pacienți.

---

## 2. Proiectarea Bazei de Date
*(Cerința 2: Minim 5 tabele, relații 1:N și N:N)*

Baza de date **GestiuneBD** conține **7 tabele normalizate**.

### Schema Relațională

- **Categorie** *(id_categorie PK)* - Tipul medicamentului (ex: Oral, Injectabil).
- **Furnizor** *(id_furnizor PK)* - Sursele de aprovizionare.
- **Medicament** *(id_medicament PK)* - Tabela principală.
  - Relație **1:N** cu Categorie.
- **Client** *(id_client PK)* - Datele pacienților (CNP, Telefon).
- **Reteta** *(id_reteta PK)* - Antetul rețetei emise.
  - Relație **1:N** cu Client.
- **Medicament_Reteta** *(Tabelă de legătură N:N)* - Conține detaliile rețetei (cantitate).
- **Medicament_Furnizor** *(Tabelă de legătură N:N)* - Legătura dintre medicamente și furnizori.

---

## 3. Operații CRUD (Insert, Update, Delete)
*(Cerința 3: Manipulare date pe minim 2 tabele)*

Aplicația permite gestionarea completă a entităților **Medicament** și **Client** prin interfață grafică.

### A. Tabela MEDICAMENT

- **Create:** Adăugare medicament cu selecția categoriei dintr-un meniu dropdown (fără ID-uri manuale).
- **Update:** Formular pre-completat pentru modificarea prețului sau stocului.
- **Delete:** Ștergere protejată (nu se pot șterge medicamente care apar pe rețete deja emise).

### B. Tabela CLIENT

- **Create:** Înregistrare pacient cu validare backend (CNP 13 cifre, Telefon numeric).
- **Update:** Modificarea datelor de contact.
- **Delete:** Ștergerea pacienților inactivi.

### Exemplu cod Python (Backend) pentru Update

```python
query = """UPDATE Client SET nume=%s, prenume=%s, telefon=%s WHERE id_client=%s"""
cursor.execute(query, (nume, prenume, telefon, id_client))
```

---

## 4. Interogări Simple (JOIN)
*(Cerința 4: Minim 6 interogări cu JOIN)*

Au fost implementate **6 interogări distincte** care unesc tabele pentru a afișa informații relevante utilizatorului.

### 1. Listare Medicamente *(Pagina Medicamente)*
Afișează detaliile categoriei (mod administrare) lângă medicament.

```sql
SELECT m.*, c.mod_administrare, c.risc
FROM Medicament m 
JOIN Categorie c ON m.id_categorie = c.id_categorie
```

### 2. Alerte Stoc Critic *(Dashboard)*
Afișează medicamentele pe terminate împreună cu tipul lor.

```sql
SELECT m.denumire, m.stoc, c.mod_administrare
FROM Medicament m 
JOIN Categorie c ON m.id_categorie = c.id_categorie
WHERE m.stoc < 50
```

### 3. Ultimele Rețete Emise *(Dashboard)*
Afișează numele pacientului care a primit rețeta.

```sql
SELECT r.data_emitere, c.nume, c.prenume
FROM Reteta r 
JOIN Client c ON r.id_client = c.id_client
ORDER BY r.data_emitere DESC LIMIT 5
```

### 4. Raport Istoric Rețete *(Pagina Rapoarte)*
Filtrare rețete după dată.

```sql
SELECT r.*, c.nume, c.prenume
FROM Reteta r 
JOIN Client c ON r.id_client = c.id_client
WHERE r.data_emitere >= %s
```

### 5. Detaliere Rețetă *(Funcționalitate Master-Detail)*
Afișează lista medicamentelor de pe o rețetă specifică.

```sql
SELECT m.denumire, mr.cantitate, m.pret
FROM Medicament_Reteta mr 
JOIN Medicament m ON mr.id_medicament = m.id_medicament
WHERE mr.id_reteta = %s
```

### 6. Top Prețuri *(Subcerere + Join)*
Afișează descrierea categoriei în raportul de prețuri.

```sql
SELECT m.denumire, c.mod_administrare
FROM Medicament m 
JOIN Categorie c ON m.id_categorie = c.id_categorie
...
```

---

## 5. Interogări Complexe (Subcereri)
*(Cerința 5: Minim 4 interogări cu Subcereri)*

Aceste interogări se regăsesc în secțiunea **"Rapoarte"** și răspund la întrebări de business.

### 1. Medicamente peste prețul mediu *(Subcerere Simplă)*
Identifică produsele premium.

```sql
SELECT denumire, pret 
FROM Medicament
WHERE pret > (SELECT AVG(pret) FROM Medicament)
```

### 2. Clienți Inactivi *(Subcerere cu NOT IN)*
Găsește pacienții care nu au cumpărat nicio rețetă.

```sql
SELECT nume, prenume 
FROM Client
WHERE id_client NOT IN (SELECT DISTINCT id_client FROM Reteta)
```

### 3. Categorii Diversificate *(Subcerere cu Agregare & HAVING)*
Categoriile care conțin cel puțin 2 tipuri de medicamente.

```sql
SELECT mod_administrare 
FROM Categorie
WHERE id_categorie IN (
    SELECT id_categorie 
    FROM Medicament
    GROUP BY id_categorie 
    HAVING COUNT(*) >= 2
)
```

### 4. Cel mai scump medicament per Categorie *(Subcerere Corelată)*
Compară prețul medicamentului curent cu maximul categoriei sale.

```sql
SELECT m.denumire, m.pret
FROM Medicament m
WHERE m.pret = (
    SELECT MAX(pret)
    FROM Medicament m2
    WHERE m2.id_categorie = m.id_categorie
)
```

---

## 6. Funcționalități Avansate & Validări

### Tranzacții SQL
Emiterea rețetei este **atomică**. Dacă un medicament din listă nu are stoc suficient, întreaga rețetă este anulată (**ROLLBACK**) pentru a preveni inconsistența datelor. Stocul se scade automat doar la succes (**COMMIT**).

### Validări
- Backend-ul verifică lungimea CNP-ului (13 caractere) și formatul numeric al telefonului.
- Protecție împotriva duplicării CNP-urilor la inserare.

---

## 7. Concluzii

Acest proiect a fost un exercițiu foarte util pentru a înțelege cum funcționează o bază de date într-o aplicație reală. Pe lângă crearea tabelelor și a relațiilor dintre ele, am reușit să implementez o interfață funcțională prin care se pot gestiona medicamentele și pacienții.

Cel mai important aspect este că aplicația nu doar stochează date, ci le și prelucrează corect: stocul scade automat când se emite o rețetă, iar rapoartele ne arată exact situația vânzărilor folosind interogări complexe. Practic, am unit partea de SQL cu programarea în Python pentru a face un sistem complet funcțional.