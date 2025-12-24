from flask import Flask, render_template, request, redirect, url_for, session, flash
from db import get_db_connection
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = 'cheie_secreta_proiect_bd' # Necesar pentru sesiuni

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Testam conexiunea
        config = {'user': username, 'password': password, 'host': 'localhost'}
        conn = get_db_connection(config)
        
        if conn and conn.is_connected():
            conn.close()
            # Salvam datele in sesiune pentru a le folosi pe alte pagini
            session['logged_in'] = True
            session['db_user'] = username
            session['db_pass'] = password
            session['db_host'] = 'localhost' # Sau IP-ul tau de Linux daca e cazul
            flash('Te-ai conectat cu succes!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Conexiune esuata! Verifica userul si parola.', 'error')
            
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = get_db_connection({
        'user': session['db_user'], 'password': session['db_pass'], 'host': session['db_host']
    })
    
    stats = {'medicamente': 0, 'clienti': 0, 'retete': 0}
    stoc_critic = []
    ultimele_retete = []

    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            
            # 1. STATISTICI GENERALE (Count-uri)
            cursor.execute("SELECT COUNT(*) as nr FROM Medicament")
            stats['medicamente'] = cursor.fetchone()['nr']
            
            cursor.execute("SELECT COUNT(*) as nr FROM Client")
            stats['clienti'] = cursor.fetchone()['nr']
            
            cursor.execute("SELECT COUNT(*) as nr FROM Reteta")
            stats['retete'] = cursor.fetchone()['nr']

            # 2. ALERTE STOC CRITIC (Cele cu stoc sub 50 bucati, de exemplu)
            # 2. ALERTE STOC CRITIC (MODIFICAT PENTRU JOIN)
            # Acum afisam si Categoria medicamentului care e pe terminate
            cursor.execute("""
                SELECT m.denumire, m.stoc, m.producator, c.mod_administrare
                FROM Medicament m
                JOIN Categorie c ON m.id_categorie = c.id_categorie
                WHERE m.stoc < 50 
                ORDER BY m.stoc ASC
            """)
            stoc_critic = cursor.fetchall()

            # 3. ULTIMELE 5 RETETE EMISE
            cursor.execute("""
                SELECT r.data_emitere, r.medic_prescris, c.nume, c.prenume 
                FROM Reteta r
                JOIN Client c ON r.id_client = c.id_client
                ORDER BY r.data_emitere DESC, r.id_reteta DESC
                LIMIT 5
            """)
            ultimele_retete = cursor.fetchall()

        except Error as e:
            flash(f'Eroare dashboard: {e}', 'error')
        finally:
            cursor.close()
            conn.close()
    
    return render_template('dashboard.html', stats=stats, stoc_critic=stoc_critic, ultimele_retete=ultimele_retete)

@app.route('/logout')
def logout():
    session.clear()
    flash('Te-ai deconectat.', 'success')
    return redirect(url_for('login'))


@app.route('/medicamente', methods=['GET', 'POST'])
def medicamente():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    config = {
        'user': session['db_user'],
        'password': session['db_pass'],
        'host': session['db_host']
    }
    conn = get_db_connection(config)
    
    # Initializam variabilele
    medicamente = []
    categorii = []

    if conn:
        try:
            cursor = conn.cursor(dictionary=True)

            # --- LOGICA DE INSERT (Daca s-a apasat butonul Adauga) ---
            if request.method == 'POST':
                denumire = request.form['denumire']
                producator = request.form['producator']
                pret = request.form['pret']
                stoc = request.form['stoc']
                id_categorie = request.form['id_categorie']

                # Insert cu parametri variabili (previne SQL Injection)
                query_insert = """
                    INSERT INTO Medicament (denumire, producator, pret, stoc, id_categorie)
                    VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(query_insert, (denumire, producator, pret, stoc, id_categorie))
                conn.commit()
                flash('Medicament adăugat cu succes!', 'success')

            # --- LOGICA DE AFISARE (READ + JOIN) ---
            # 1. Luam categoriile pentru Dropdown (sa nu scrie userul ID-ul manual)
            cursor.execute("SELECT * FROM Categorie")
            categorii = cursor.fetchall()

            # 2. Luam medicamentele cu JOIN pentru a afisa detalii umane, nu ID-uri
            # Cerinta: "Nu afisati ID-ul... nu ar avea relevanta"
            query_select = """
                SELECT 
                    m.id_medicament, m.denumire, m.producator, m.pret, m.stoc,
                    c.mod_administrare, c.risc, c.varsta_administrare
                FROM Medicament m
                JOIN Categorie c ON m.id_categorie = c.id_categorie
                ORDER BY m.denumire
            """
            cursor.execute(query_select)
            medicamente = cursor.fetchall()

        except Error as e:
            flash(f'Eroare baza de date: {e}', 'error')
        finally:
            cursor.close()
            conn.close()

    return render_template('medicamente.html', medicamente=medicamente, categorii=categorii)


@app.route('/sterge_medicament/<int:id_med>', methods=['POST'])
def sterge_medicament(id_med):
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    config = {
        'user': session['db_user'],
        'password': session['db_pass'],
        'host': session['db_host']
    }
    conn = get_db_connection(config)
    
    if conn:
        try:
            cursor = conn.cursor()
            # Stergem medicamentul pe baza ID-ului primit in URL
            cursor.execute("DELETE FROM Medicament WHERE id_medicament = %s", (id_med,))
            conn.commit()
            flash('Medicamentul a fost șters cu succes.', 'success')
        except Error as e:
            # Aici prindem eroarea daca medicamentul e folosit intr-o reteta (Foreign Key constraint)
            flash(f'Eroare la ștergere (posibil utilizat în rețete): {e}', 'error')
        finally:
            cursor.close()
            conn.close()
            
    return redirect(url_for('medicamente'))

@app.route('/editeaza_medicament/<int:id_med>', methods=['GET', 'POST'])
def editeaza_medicament(id_med):
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    config = {
        'user': session['db_user'],
        'password': session['db_pass'],
        'host': session['db_host']
    }
    conn = get_db_connection(config)
    
    # Variabile pentru template
    medicament = None
    categorii = []

    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            
            # PASUL 1: Daca e POST, facem UPDATE-ul
            if request.method == 'POST':
                denumire = request.form['denumire']
                producator = request.form['producator']
                pret = request.form['pret']
                stoc = request.form['stoc']
                id_categorie = request.form['id_categorie']

                query_update = """
                    UPDATE Medicament 
                    SET denumire=%s, producator=%s, pret=%s, stoc=%s, id_categorie=%s
                    WHERE id_medicament=%s
                """
                cursor.execute(query_update, (denumire, producator, pret, stoc, id_categorie, id_med))
                conn.commit()
                flash('Medicamentul a fost actualizat!', 'success')
                return redirect(url_for('medicamente'))

            # PASUL 2: Daca e GET, aducem datele vechi pentru a pre-completa formularul
            # Avem nevoie si de lista de categorii pentru dropdown
            cursor.execute("SELECT * FROM Categorie")
            categorii = cursor.fetchall()

            cursor.execute("SELECT * FROM Medicament WHERE id_medicament = %s", (id_med,))
            medicament = cursor.fetchone()

        except Error as e:
            flash(f'Eroare: {e}', 'error')
        finally:
            cursor.close()
            conn.close()

    return render_template('edit_medicament.html', medicament=medicament, categorii=categorii)

# --- ZONA CLIENT ---

@app.route('/clienti', methods=['GET', 'POST'])
def clienti():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = get_db_connection({
        'user': session['db_user'], 'password': session['db_pass'], 'host': session['db_host']
    })
    
    lista_clienti = []

    if conn:
        try:
            cursor = conn.cursor(dictionary=True)

            if request.method == 'POST':
                nume = request.form['nume']
                prenume = request.form['prenume']
                cnp = request.form['cnp']
                telefon = request.form['telefon']
                toleranta = request.form['toleranta_risc']

                # --- ZONA DE VALIDARE (NOU) ---
                erori = []

                # 1. Validare CNP (Exact 13 caractere si doar cifre)
                if len(cnp) != 13:
                    erori.append("CNP-ul trebuie să aibă exact 13 caractere!")
                if not cnp.isdigit():
                    erori.append("CNP-ul trebuie să conțină doar cifre!")

                # 2. Validare Telefon (Doar cifre, minim 10)
                # (Optional: permitem spatii sau +, dar aici verificam strict cifre pt simplificare)
                if not telefon.isdigit():
                     erori.append("Telefonul trebuie să conțină doar cifre!")
                if len(telefon) < 10:
                     erori.append("Numărul de telefon este prea scurt!")

                # Daca avem erori, le afisam si NU facem insertul
                if erori:
                    for e in erori:
                        flash(e, 'error')
                else:
                    # Daca totul e corect, incercam inserarea in baza de date
                    try:
                        query = "INSERT INTO Client (nume, prenume, cnp, telefon, toleranta_risc) VALUES (%s, %s, %s, %s, %s)"
                        cursor.execute(query, (nume, prenume, cnp, telefon, toleranta))
                        conn.commit()
                        flash('Client adăugat cu succes!', 'success')
                    except Error as e:
                        # Aici prindem eroarea de duplicat (daca CNP exista deja)
                        if "Duplicate entry" in str(e):
                            flash(f'Eroare: CNP-ul {cnp} există deja în baza de date!', 'error')
                        else:
                            flash(f'Eroare SQL: {e}', 'error')

            # Listarea se face indiferent daca am avut erori sau succes la POST
            cursor.execute("SELECT * FROM Client ORDER BY nume, prenume")
            lista_clienti = cursor.fetchall()

        except Error as e:
            flash(f'Eroare DB: {e}', 'error')
        finally:
            cursor.close()
            conn.close()

    return render_template('clienti.html', clienti=lista_clienti)

@app.route('/sterge_client/<int:id_client>', methods=['POST'])
def sterge_client(id_client):
    if not session.get('logged_in'): return redirect(url_for('login'))
    
    conn = get_db_connection({'user': session['db_user'], 'password': session['db_pass'], 'host': session['db_host']})
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Client WHERE id_client = %s", (id_client,))
            conn.commit()
            flash('Client șters!', 'success')
        except Error as e:
            flash(f'Nu se poate șterge (are rețete asociate?): {e}', 'error')
        finally:
            conn.close()
    return redirect(url_for('clienti'))

@app.route('/editeaza_client/<int:id_client>', methods=['GET', 'POST'])
def editeaza_client(id_client):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    conn = get_db_connection({
        'user': session['db_user'], 'password': session['db_pass'], 'host': session['db_host']
    })
    
    client = None
    
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            
            # --- LOGICA DE UPDATE (POST) ---
            if request.method == 'POST':
                nume = request.form['nume']
                prenume = request.form['prenume']
                cnp = request.form['cnp']
                telefon = request.form['telefon']
                toleranta = request.form['toleranta_risc']
                
                # 1. VALIDARI (La fel ca la Insert)
                erori = []
                if len(cnp) != 13:
                    erori.append("CNP-ul trebuie să aibă exact 13 caractere!")
                if not cnp.isdigit():
                    erori.append("CNP-ul trebuie să conțină doar cifre!")
                if not telefon.isdigit():
                     erori.append("Telefonul trebuie să conțină doar cifre!")
                if len(telefon) < 10:
                     erori.append("Numărul de telefon este prea scurt!")
                
                if erori:
                    for e in erori:
                        flash(e, 'error')
                    # Nu facem update, codul va curge mai jos si va reincarca datele vechi din DB
                else:
                    try:
                        query = """UPDATE Client 
                                   SET nume=%s, prenume=%s, cnp=%s, telefon=%s, toleranta_risc=%s 
                                   WHERE id_client=%s"""
                        cursor.execute(query, (nume, prenume, cnp, telefon, toleranta, id_client))
                        conn.commit()
                        flash('Client actualizat cu succes!', 'success')
                        return redirect(url_for('clienti'))
                    except Error as e:
                        if "Duplicate entry" in str(e):
                            flash(f'Eroare: CNP-ul {cnp} aparține deja altui client!', 'error')
                        else:
                            flash(f'Eroare SQL: {e}', 'error')
            
            # --- LOGICA DE AFISARE (GET sau Dupa eroare la POST) ---
            # Aducem datele clientului (fie cele vechi, fie cele care n-au putut fi modificate)
            cursor.execute("SELECT * FROM Client WHERE id_client = %s", (id_client,))
            client = cursor.fetchone()
            
        except Error as e:
            flash(f'Eroare conexiune: {e}', 'error')
        finally:
            cursor.close()
            conn.close()
            
    return render_template('edit_client.html', client=client)

@app.route('/rapoarte', methods=['GET', 'POST'])
def rapoarte():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = get_db_connection({
        'user': session['db_user'], 'password': session['db_pass'], 'host': session['db_host']
    })
    
    rezultate = []
    coloane = []
    titlu_raport = ""
    mesaj = ""

    if conn:
        try:
            cursor = conn.cursor(dictionary=True)

            if request.method == 'POST':
                tip_raport = request.form.get('tip_raport')

                # --- RAPORT 1: COMPLEX (Subcerere) ---
                # Medicamente mai scumpe decat media
                if tip_raport == 'pret_peste_medie':
                    titlu_raport = "Medicamente cu preț peste medie"
                    query = """
                        SELECT denumire, producator, pret, stoc 
                        FROM Medicament 
                        WHERE pret > (SELECT AVG(pret) FROM Medicament)
                        ORDER BY pret DESC
                    """
                    cursor.execute(query)
                    rezultate = cursor.fetchall()
                    if rezultate: coloane = list(rezultate[0].keys())
                    # Calculam si media ca sa o afisam utilizatorului
                    cursor.execute("SELECT AVG(pret) as medie FROM Medicament")
                    media = cursor.fetchone()['medie']
                    mesaj = f"Prețul mediu calculat este: {media:.2f} RON"

                # --- RAPORT 2: COMPLEX (Subcerere cu NOT IN) ---
                # Clienti care nu au cumparat nimic (nu au retete)
                elif tip_raport == 'clienti_inactivi':
                    titlu_raport = "Clienți fără rețete (Inactivi)"
                    query = """
                        SELECT nume, prenume, telefon 
                        FROM Client 
                        WHERE id_client NOT IN (SELECT DISTINCT id_client FROM Reteta)
                    """
                    cursor.execute(query)
                    rezultate = cursor.fetchall()
                    if rezultate: coloane = list(rezultate[0].keys())


                # --- RAPORT 3: COMPLEX - ISTORIC RETETE CU DETALII (MASTER-DETAIL) ---
                elif tip_raport == 'retete_dupa_data':
                    data_aleasa = request.form.get('data_start')
                    titlu_raport = f"Rețete emise după data {data_aleasa}"
                    
                    # 1. Luam toate datele (JOIN complet intre 4 tabele)
                    query = """
                        SELECT 
                            r.id_reteta, r.data_emitere, r.medic_prescris,
                            c.nume, c.prenume, c.cnp,
                            m.denumire as nume_medicament, mr.cantitate, m.pret
                        FROM Reteta r
                        JOIN Client c ON r.id_client = c.id_client
                        JOIN Medicament_Reteta mr ON r.id_reteta = mr.id_reteta
                        JOIN Medicament m ON mr.id_medicament = m.id_medicament
                        WHERE r.data_emitere >= %s
                        ORDER BY r.data_emitere DESC, r.id_reteta
                    """
                    cursor.execute(query, (data_aleasa,))
                    rows = cursor.fetchall()
                    
                    # 2. Procesare Python: Grupăm medicamentele pe retete
                    # Transformam lista plata de randuri intr-o structura ierarhica
                    retete_dict = {}
                    
                    for row in rows:
                        id_r = row['id_reteta']
                        
                        if id_r not in retete_dict:
                            retete_dict[id_r] = {
                                'id_reteta': row['id_reteta'],
                                'data': row['data_emitere'],
                                'medic': row['medic_prescris'],
                                'client': f"{row['nume']} {row['prenume']}",
                                'cnp': row['cnp'],
                                'medicamente': [],
                                'total_pret': 0
                            }
                        
                        # Adaugam medicamentul in lista retetei
                        valoare_linie = row['cantitate'] * row['pret']
                        retete_dict[id_r]['medicamente'].append({
                            'nume': row['nume_medicament'],
                            'cantitate': row['cantitate'],
                            'pret_unitar': row['pret'],
                            'valoare': valoare_linie
                        })
                        retete_dict[id_r]['total_pret'] += valoare_linie
                    
                    # Convertim dictionarul inapoi in lista pentru HTML
                    rezultate = list(retete_dict.values())
                    # Marcam faptul ca acest raport are un format special
                    # (Folosim o variabila in sesiune sau verificam titlul in HTML)

                # --- RAPORT 4: COMPLEX (Subcerere cu Agregare) ---
                # Categoriile care contin cel putin 2 medicamente diferite
                elif tip_raport == 'categorii_populare':
                    titlu_raport = "Categorii cu diversitate mare (Minim 2 medicamente)"
                    query = """
                        SELECT mod_administrare, risc, varsta_administrare
                        FROM Categorie
                        WHERE id_categorie IN (
                            SELECT id_categorie 
                            FROM Medicament 
                            GROUP BY id_categorie 
                            HAVING COUNT(*) >= 2
                        )
                    """
                    cursor.execute(query)
                    rezultate = cursor.fetchall()
                    if rezultate: coloane = list(rezultate[0].keys())

                # --- RAPORT 5: COMPLEX (Subcerere Corelata) ---
                # Cel mai scump medicament din FIECARE categorie
                elif tip_raport == 'top_pret_per_categorie':
                    titlu_raport = "Cel mai scump medicament din fiecare categorie"
                    
                    # MODIFICARE: Folosim CONCAT pentru a crea o descriere completa a categoriei
                    query = """
                        SELECT 
                            m.denumire, 
                            m.pret, 
                            CONCAT(c.mod_administrare, ' (Vârsta min: ', c.varsta_administrare, ' ani, Risc: ', c.risc, ')') AS categorie_detaliata
                        FROM Medicament m
                        JOIN Categorie c ON m.id_categorie = c.id_categorie
                        WHERE m.pret = (
                            SELECT MAX(pret) 
                            FROM Medicament m2 
                            WHERE m2.id_categorie = m.id_categorie
                        )
                        ORDER BY m.pret DESC
                    """
                    cursor.execute(query)
                    rezultate = cursor.fetchall()
                    if rezultate: coloane = list(rezultate[0].keys())

        except Error as e:
            flash(f'Eroare SQL: {e}', 'error')
        finally:
            cursor.close()
            conn.close()

    return render_template('rapoarte.html', rezultate=rezultate, coloane=coloane, titlu=titlu_raport, mesaj=mesaj)

@app.route('/noua_reteta', methods=['GET', 'POST'])
def noua_reteta():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = get_db_connection({
        'user': session['db_user'], 'password': session['db_pass'], 'host': session['db_host']
    })

    clienti = []
    medicamente = []

    if conn:
        try:
            cursor = conn.cursor(dictionary=True)

            if request.method == 'POST':
                # 1. Preluam datele antetului (Reteta)
                id_client = request.form['id_client']
                medic_prescris = request.form['medic_prescris']
                data_emitere = request.form['data_emitere']
                
                # 2. Preluam listele de medicamente si cantitati (Arrays din HTML)
                med_ids = request.form.getlist('id_medicament[]')
                cantitati = request.form.getlist('cantitate[]')

                # VALIDARE PRELIMINARA
                if not med_ids or not cantitati:
                    flash("Trebuie să adaugi cel puțin un medicament!", "error")
                else:
                    try:
                        # --- INCEPE TRANZACTIA ---
                        # (Dezactivam autocommit pentru a putea da Rollback in caz de eroare)
                        conn.autocommit = False

                        # PASUL A: Inseram Reteta
                        sql_reteta = "INSERT INTO Reteta (id_client, data_emitere, medic_prescris) VALUES (%s, %s, %s)"
                        cursor.execute(sql_reteta, (id_client, data_emitere, medic_prescris))
                        id_reteta_noua = cursor.lastrowid # Luam ID-ul generat automat

                        # PASUL B: Procesam fiecare medicament de pe lista
                        for i in range(len(med_ids)):
                            id_med = med_ids[i]
                            cant = int(cantitati[i])

                            if cant > 0:
                                # Verificam stocul curent
                                cursor.execute("SELECT stoc, denumire FROM Medicament WHERE id_medicament = %s", (id_med,))
                                med_info = cursor.fetchone()

                                if med_info['stoc'] < cant:
                                    raise Exception(f"Stoc insuficient pentru {med_info['denumire']}! (Stoc: {med_info['stoc']})")

                                # Inseram in tabela de legatura (M:N)
                                sql_legatura = "INSERT INTO Medicament_Reteta (id_reteta, id_medicament, cantitate) VALUES (%s, %s, %s)"
                                cursor.execute(sql_legatura, (id_reteta_noua, id_med, cant))

                                # Scadem stocul
                                sql_update_stoc = "UPDATE Medicament SET stoc = stoc - %s WHERE id_medicament = %s"
                                cursor.execute(sql_update_stoc, (cant, id_med))

                        # Daca am ajuns aici fara erori, salvam tot
                        conn.commit()
                        flash('Rețeta a fost emisă și stocurile actualizate!', 'success')
                        return redirect(url_for('rapoarte')) # Sau redirect catre o pagina cu lista retetelor

                    except Exception as e:
                        conn.rollback() # ANULAM TOT DACA APARE O EROARE
                        flash(f'Eroare Tranzacție: {str(e)}', 'error')
                    finally:
                        conn.autocommit = True

            # PREGATIRE FORMULAR (GET)
            cursor.execute("SELECT * FROM Client ORDER BY nume")
            clienti = cursor.fetchall()

            # Luam doar medicamentele care au stoc pozitiv
            cursor.execute("SELECT * FROM Medicament WHERE stoc > 0 ORDER BY denumire")
            medicamente = cursor.fetchall()

        except Error as e:
            flash(f'Eroare DB: {e}', 'error')
        finally:
            cursor.close()
            conn.close()

    return render_template('emitere_reteta.html', clienti=clienti, medicamente=medicamente)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)