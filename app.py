import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px
import pdfplumber
from requests import get
from bs4 import BeautifulSoup as bs

st.set_page_config(page_title="Data Collection", layout="wide")

DB = 'data_collection.db'

KOBO_URL = "https://ee.kobotoolbox.org/x/wQvu2FAf"
GOOGLE_URL = "https://docs.google.com/forms/d/e/1FAIpQLSfgdxG0emE92DG58qCABh6-zhR54bmpWakS18ac3kSBqsC9WA/viewform"


def charger(table):
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query(f'SELECT * FROM {table}', conn)
    conn.close()
    return df


#Scrapers (bon c'est les même métohds vu en classe hein )
def separer_titre(df):
    # sépare le titre : année, marque, modèle
    annee = []
    marque = []
    modele = []
    for t in df['title']:
        mots = t.split()
        an = None
        for mot in mots:
            if mot.isdigit() and len(mot) == 4:
                an = mot
                mots.remove(mot)
                break
        annee.append(an)
        marque.append(mots[0].upper())
        modele.append(' '.join(mots[1:]))
    df['annee'] = pd.to_numeric(annee, errors='coerce')
    df['marque'] = marque
    df['modele'] = modele
    return df.drop(columns=['title'])


def scraper_books(nb_pages):
    notes = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
    df = pd.DataFrame()
    for index_page in range(1, nb_pages + 1):
        url = f'https://books.toscrape.com/catalogue/page-{index_page}.html'
        page_source = get(url)
        soup_page = bs(page_source.content, 'html.parser')
        containers = soup_page.find_all('li', 'col-xs-6 col-sm-4 col-md-3 col-lg-3')
        data = []
        for container in containers:
            url_container = 'https://books.toscrape.com/catalogue/' + container.find('a')['href']
            container_src = get(url_container)
            soup_container = bs(container_src.content, 'html.parser')
            try:
                title = soup_container.find('h1').text
                price = soup_container.find('p', 'price_color').text.strip('£')
                gen_info = soup_container.find('p', 'instock availability').text.strip().split()
                instock = ' '.join(gen_info[:2])
                number_product = gen_info[2].strip('(')
                rating = notes[soup_container.find('p', 'star-rating')['class'][1]]
                desc = soup_container.find('div', id='product_description')
                if desc:
                    description = desc.find_next_sibling('p').text
                else:
                    description = None
                category = soup_container.find('ul', 'breadcrumb').find_all('a')[2].text
                cells = soup_container.find('table').find_all('td')
                tax = cells[4].text.strip('£')
                nb_reviews = cells[6].text
                dic = {
                    'title': title, 'price': price, 'instock': instock,
                    'number_product': number_product, 'rating': rating,
                    'nb_reviews': nb_reviews, 'description': description,
                    'category': category, 'tax': tax
                }
                data.append(dic)
            except:
                pass
        DF = pd.DataFrame(data)
        df = pd.concat([df, DF], axis=0).reset_index(drop=True)
    if df.empty:
        return df
    # nettoyage
    for col in ['price', 'tax', 'number_product', 'nb_reviews']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    return df.drop_duplicates().reset_index(drop=True)


def scraper_gaaraas(nb_pages):
    df = pd.DataFrame()
    for index_page in range(1, nb_pages + 1):
        url = f'https://www.gaaraas.com/fr/users/dakar-auto?page={index_page}'
        page_source = get(url)
        soup_page = bs(page_source.content, 'html.parser')
        containers = soup_page.find_all('div', 'ad-specification')
        if len(containers) == 0:
            break
        data = []
        for container in containers:
            try:
                title = container.find('h4')['title']
                region = container.find('div', 'location').text.strip()
                prix_tag = container.find('span', 'price')
                if prix_tag:
                    prix = prix_tag.text.strip()
                else:
                    prix = None
                km_tag = container.find('div', 'ad-vehicle-mileage')
                if km_tag:
                    km = km_tag.find('div', 'value').text.strip()
                else:
                    km = None
                boite = container.find('div', 'transmission').find('span').text.strip()
                dic = {
                    'title': title, 'prix': prix, 'kilometrage': km,
                    'boite_vitesses': boite, 'region': region
                }
                data.append(dic)
            except:
                pass
        DF = pd.DataFrame(data)
        df = pd.concat([df, DF], axis=0).reset_index(drop=True)
    if df.empty:
        return df
    # nettoyage
    df = separer_titre(df)
    df['prix'] = pd.to_numeric(df['prix'].str.replace(r'\s', '', regex=True), errors='coerce')
    df['kilometrage'] = pd.to_numeric(df['kilometrage'].str.replace('km', '').str.replace(r'\s', '', regex=True), errors='coerce')
    df = df.drop_duplicates().reset_index(drop=True)
    return df[['marque', 'modele', 'annee', 'prix', 'kilometrage', 'boite_vitesses', 'region']]


def scraper_dakar_auto(nb_pages):
    df = pd.DataFrame()
    for index_page in range(1, nb_pages + 1):
        url = f'https://dakar-auto.com/senegal/motos-and-scooters-3?page={index_page}'
        page_source = get(url)
        soup_page = bs(page_source.content, 'html.parser')
        containers = soup_page.find_all('div', 'listing-card')
        if len(containers) == 0:
            break
        data = []
        for container in containers:
            try:
                title = container.find('h2').text.strip()
                etat = container.find('small', 'badge').text.strip()
                prix = container.find('h3', 'listing-card__header__price').text.strip()
                km = None
                for li in container.find_all('li', 'listing-card__attribute'):
                    if 'km' in li.text:
                        km = li.text.strip()
                image = 'https://dakar-auto.com' + container.find('img')['src']
                dic = {
                    'title': title, 'prix': prix, 'kilometrage': km,
                    'image': image, 'etat': etat
                }
                data.append(dic)
            except:
                pass
        DF = pd.DataFrame(data)
        df = pd.concat([df, DF], axis=0).reset_index(drop=True)
    if df.empty:
        return df
    # nettoyage
    df = separer_titre(df)
    df['prix'] = pd.to_numeric(df['prix'].str.replace(r'\D', '', regex=True), errors='coerce')
    df['kilometrage'] = pd.to_numeric(df['kilometrage'].str.replace('km', '').str.replace(r'\s', '', regex=True), errors='coerce')
    df = df.drop_duplicates().reset_index(drop=True)
    return df[['marque', 'modele', 'annee', 'prix', 'kilometrage', 'image', 'etat']]


MOIS = {'janvier': 1, 'fevrier': 2, 'mars': 3, 'avril': 4, 'mai': 5, 'juin': 6,
        'juillet': 7, 'aout': 8, 'septembre': 9, 'octobre': 10, 'novembre': 11, 'decembre': 12}


def scraper_meteo(fichiers, annee):
    colonnes = ["station", "tmax_maxmax", "tmax_minmax", "tmin_maxmin", "tmin_minmin"]
    df = pd.DataFrame()
    for fichier in fichiers:
        nom_mois = fichier.name.replace('climato_', '').replace('.pdf', '').lower()
        try:
            with pdfplumber.open(fichier) as pdf:
                tables = pdf.pages[7].extract_tables()
            DF = pd.DataFrame(tables[0][2:], columns=colonnes)
            DF['annee'] = annee
            DF['mois'] = MOIS[nom_mois]
            df = pd.concat([df, DF], axis=0).reset_index(drop=True)
        except Exception as e:
            st.warning(f"{fichier.name} ignoré : {e}")
    return df


SOURCES = {
    'Books to Scrape': ('books', scraper_books),
    'Gaaraas': ('gaaraas', scraper_gaaraas),
    'Dakar-auto (motos)': ('dakar_auto', scraper_dakar_auto),
    'Bulletins météo': ('meteo', None),
}

# ---------------- Menu ----------------
menu = st.sidebar.radio("Navigation", ["Scraper", "Données brutes (téléchargement)", "Dashboard", "Évaluation"])

# ---------------- 1. Scraper ----------------
if menu == "Scraper":
    st.title("Scraper des données")
    source = st.selectbox("Source", list(SOURCES.keys()))
    if source == 'Bulletins météo':
        st.write("Importez des bulletins PDF (noms du type climato_avril.pdf) : le tableau de la page 8 est extrait.")
        annee_pdf = st.number_input("Année des bulletins", 2000, 2030, 2021)
        fichiers = st.file_uploader("Bulletins PDF", type="pdf", accept_multiple_files=True)
        if fichiers and st.button("Extraire les données"):
            df = scraper_meteo(fichiers, int(annee_pdf))
            st.success(f"{df.shape[0]} lignes, {df.shape[1]} colonnes")
            st.dataframe(df)
            st.download_button("Télécharger en CSV", df.to_csv(index=False).encode('utf-8'),
                               file_name="meteo_scrape.csv", mime="text/csv")
        st.stop()
    max_pages = 100 if source == 'Books to Scrape' else 100
    nb_pages = st.slider("Nombre de pages", 1, max_pages, 2)
    if source == 'Books to Scrape':
        st.caption("Books : 21 requêtes par page, donc compter environ 10 secondes par page.")
    if st.button("Lancer le scraping"):
        with st.spinner("Scraping en cours..."):
            df = SOURCES[source][1](nb_pages)
        st.success(f"{df.shape[0]} lignes, {df.shape[1]} colonnes")
        st.dataframe(df)
        st.download_button("Télécharger en CSV", df.to_csv(index=False).encode('utf-8'),
                           file_name=f"{SOURCES[source][0]}_scrape.csv", mime="text/csv")

# ---------------- 2. Données brutes ----------------
elif menu == "Données brutes (téléchargement)":
    st.title("Télécharger les données brutes (Web Scraper, non nettoyées)")
    for nom, (cle, _) in SOURCES.items():
        df = charger(f'{cle}_raw')
        st.subheader(nom)
        st.write(f"{df.shape[0]} lignes, {df.shape[1]} colonnes")
        st.dataframe(df.head(10))
        st.download_button(f"Télécharger {cle}_raw.csv", df.to_csv(index=False).encode('utf-8'),
                           file_name=f"{cle}_raw.csv", mime="text/csv", key=cle)

# ---------------- 3. Dashboard ----------------
elif menu == "Dashboard":
    st.title("Dashboard des données nettoyées")
    source = st.selectbox("Source", list(SOURCES.keys()))
    cle = SOURCES[source][0]
    df = charger(f'{cle}_clean')

    c1, c2, c3 = st.columns(3)
    c1.metric("Lignes", df.shape[0])
    c2.metric("Colonnes", df.shape[1])
    c3.metric("Valeurs manquantes", int(df.isna().sum().sum()))

    if cle == 'books':
        st.subheader("Prix des livres (variable numérique : histogramme)")
        st.plotly_chart(px.histogram(df, x='price', nbins=30), use_container_width=True)
        st.subheader("Répartition des notes (variable ordinale : barres)")
        st.plotly_chart(px.bar(df['rating'].value_counts().sort_index().reset_index(), x='rating', y='count'), use_container_width=True)
        st.subheader("Top 15 catégories (variable catégorielle)")
        st.plotly_chart(px.bar(df['category'].value_counts().head(15).reset_index(), x='count', y='category', orientation='h'), use_container_width=True)
        st.subheader("Prix moyen par note")
        st.plotly_chart(px.bar(df.groupby('rating')['price'].mean().reset_index(), x='rating', y='price'), use_container_width=True)
    elif cle == 'meteo':
        st.subheader("Température maximale moyenne par mois (variable numérique)")
        par_mois = df.groupby(['annee', 'mois'])['tmax_maxmax'].mean().reset_index()
        par_mois['annee'] = par_mois['annee'].astype(str)
        st.plotly_chart(px.line(par_mois, x='mois', y='tmax_maxmax', color='annee', markers=True), use_container_width=True)
        st.subheader("Température maximale moyenne par station (variable catégorielle)")
        st.plotly_chart(px.bar(df.groupby('station')['tmax_maxmax'].mean().sort_values().reset_index(), x='tmax_maxmax', y='station', orientation='h'), use_container_width=True)
        st.subheader("Distribution des températures maximales")
        st.plotly_chart(px.histogram(df, x='tmax_maxmax', nbins=30), use_container_width=True)
        st.subheader("Tmin en fonction de Tmax")
        st.plotly_chart(px.scatter(df, x='tmax_maxmax', y='tmin_minmin', color=df['annee'].astype(str)), use_container_width=True)
        st.subheader("Températures par année (boîtes à moustaches)")
        st.plotly_chart(px.box(df, x=df['annee'].astype(str), y='tmax_maxmax'), use_container_width=True)
    else:
        st.subheader("Top 10 marques (variable catégorielle)")
        st.plotly_chart(px.bar(df['marque'].value_counts().head(10).reset_index(), x='count', y='marque', orientation='h'), use_container_width=True)
        st.subheader("Distribution des prix (variable numérique)")
        st.plotly_chart(px.histogram(df.dropna(subset=['prix']), x='prix', nbins=40), use_container_width=True)
        st.subheader("Prix en fonction du kilométrage")
        st.plotly_chart(px.scatter(df.dropna(subset=['prix', 'kilometrage']), x='kilometrage', y='prix', color='marque'), use_container_width=True)
        st.subheader("Prix moyen par marque (top 10)")
        top = df['marque'].value_counts().head(10).index
        st.plotly_chart(px.bar(df[df['marque'].isin(top)].groupby('marque')['prix'].mean().reset_index(), x='marque', y='prix'), use_container_width=True)
        if cle == 'gaaraas':
            st.subheader("Type de boîte de vitesses")
            st.plotly_chart(px.pie(df, names='boite_vitesses'), use_container_width=True)
            st.subheader("Annonces par région")
            st.plotly_chart(px.bar(df['region'].value_counts().reset_index(), x='region', y='count'), use_container_width=True)
        else:
            st.subheader("État du véhicule")
            st.plotly_chart(px.pie(df, names='etat'), use_container_width=True)
        st.subheader("Répartition par année")
        st.plotly_chart(px.histogram(df.dropna(subset=['annee']), x='annee'), use_container_width=True)

# ---------------- 4. Évaluation ----------------
elif menu == "Évaluation":
    st.title("Évaluer l'application")
    st.write("Merci de remplir l'un des deux formulaires d'évaluation :")
    st.link_button("Formulaire Kobo", KOBO_URL)
    st.link_button("Formulaire Google Forms", GOOGLE_URL)
