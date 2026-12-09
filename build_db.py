import os
import sqlite3
import pandas as pd

# supprimer l'ancienne base si elle existe
if os.path.exists('data_collection.db'):
    os.remove('data_collection.db')

# Créer une connexion avec la base de données (créée si elle n'existe pas)
conn = sqlite3.connect('data_collection.db')
# créer un curseur (permettant d'interagir avec la base de données)
c = conn.cursor()

# ---------- 1. Créer les tables des données nettoyées ----------
c.execute('''CREATE TABLE books_clean(
    title, price, instock, number_product, rating,
    nb_reviews, description, category, tax)''')

c.execute('''CREATE TABLE gaaraas_clean(
    marque, modele, annee, prix, kilometrage, boite_vitesses, region)''')

c.execute('''CREATE TABLE dakar_auto_clean(
    marque, modele, annee, prix, kilometrage, image, etat)''')

c.execute('''CREATE TABLE meteo_clean(
    station, tmax_maxmax, tmax_minmax, tmin_maxmin, tmin_minmin, annee, mois)''')

# ---------- 2. Insérer les données nettoyées ----------
tables = {
    'books_clean': ('books_clean.csv', 9),
    'gaaraas_clean': ('gaaraas_clean.csv', 7),
    'dakar_auto_clean': ('dakar_auto_clean.csv', 7),
    'meteo_clean': ('meteo_clean.csv', 7),
}

for table, (fichier, nb_colonnes) in tables.items():
    df = pd.read_csv(fichier)
    # remplacer les valeurs manquantes par None (NULL dans SQL)
    df = df.astype(object).where(df.notna(), None)
    requete = f'INSERT INTO {table} VALUES(' + ','.join(['?'] * nb_colonnes) + ')'
    for ligne in df.itertuples(index=False):
        c.execute(requete, tuple(ligne))
    # valider la requête
    conn.commit()


# les colonnes des CSV bruts ne sont pas connues à l'avance : to_sql crée la table
for table, fichier in {'books_raw': 'books_raw.csv',
                       'gaaraas_raw': 'gaaraas_raw.csv',
                       'dakar_auto_raw': 'dakar_auto_raw.csv',
                       'meteo_raw': 'meteo_raw.csv'}.items():
    pd.read_csv(fichier).to_sql(table, conn, index=False)

# ---------- 4. Vérification avec read_sql_query ----------
for table in ['books_clean', 'gaaraas_clean', 'dakar_auto_clean', 'meteo_clean',
              'books_raw', 'gaaraas_raw', 'dakar_auto_raw', 'meteo_raw']:
    df = pd.read_sql_query(f'SELECT COUNT(*) AS n FROM {table}', conn)
    print(table, '->', df['n'][0], 'lignes')

conn.close()
