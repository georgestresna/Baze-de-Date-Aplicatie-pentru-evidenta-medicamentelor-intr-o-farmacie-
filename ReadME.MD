============================================================
PROIECT BAZE DE DATE: APLICATIE GESTIUNE FARMACIE
Student: [Numele Tau Aici]
Grupa: [Grupa Ta]
============================================================

DESCRIERE:
Aplicație Web (Python Flask + MySQL) pentru gestiunea unei farmacii.
Include funcționalități pentru gestionarea stocurilor, clienților, 
emiterea rețetelor și generarea de rapoarte complexe.

CERINTE DE SISTEM:
- Python 3.x instalat
- Server MySQL (Localhost) pornit

STRUCTURA PROIECTULUI:
/templates      -> Fișierele HTML (Interfața grafică)
/static         -> Fișiere CSS (Design)
app.py          -> Codul sursă principal (Backend + Rute)
db.py           -> Modulul de conectare la baza de date
requirements.txt -> Lista dependențelor

============================================================
GHID DE INSTALARE SI RULARE:
============================================================

PASUL 1: CONFIGURAREA BAZEI DE DATE
1. Deschideți un terminal MySQL sau MySQL Workbench.
2. Rulați scriptul "script_creare.sql" pentru a crea structura.
3. Rulați scriptul "script_populare.sql" pentru a introduce datele de test.
4. Asigurați-vă că aveți un utilizator MySQL valid (ex: root sau student).

PASUL 2: PREGĂTIREA APLICAȚIEI PYTHON
1. Deschideți terminalul în folderul proiectului.
2. (Opțional) Creați un mediu virtual:
   python -m venv venv
   venv\Scripts\activate  (Windows) sau source venv/bin/activate (Linux/Mac)
3. Instalați bibliotecile necesare:
   pip install -r requirements.txt

PASUL 3: PORNIREA SERVIRULUI
1. Rulați comanda:
   python app.py
2. Aplicația va porni la adresa: http://127.0.0.1:5000

PASUL 4: UTILIZARE
1. Accesați adresa de mai sus în browser.
2. În ecranul de Login, introduceți credențialele dumneavoastră de MySQL.
   (Exemplu user: root / parola: [parola_ta] SAU user: student / parola: student123)
   Aplicația se conectează dinamic folosind aceste date.

============================================================
FUNCTIONALITATI IMPLEMENTATE (Conform barem):
- CRUD complet pentru tabelele Medicament si Client.
- Tranzacție complexă pentru Emitere Rețetă (Scădere stoc automată).
- Interogări complexe (Subcereri, JOIN-uri multiple, Agregări).
- Validări date (CNP, Telefon, Stoc).
- Dashboard cu alerte de stoc critic.
============================================================