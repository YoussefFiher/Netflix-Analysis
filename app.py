import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter

# Charger les données
@st.cache_data
def load_data():
    df = pd.read_csv('data/netflix_titles_cleaned.csv')
    
    return df

df = load_data()

def styled_metric(label, value, icon="🎬", color="#FF4B4B"):
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, {color} 0%, #ffffff 100%);
            padding: 20px;
            border-radius: 15px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            text-align: center;
            color: #333;
            font-family: 'Segoe UI', sans-serif;
        ">
            <h3 style="margin: 0; font-size: 18px; opacity: 0.8;">{icon} {label}</h3>
            <p style="margin: 10px 0; font-size: 28px; font-weight: bold; color: #333;">
                {value}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


st.sidebar.title("🎬 Netflix App")
page = st.sidebar.radio("**Aller à**", ["🔍 Recherche", "📊 Dashboard Analysis"])

if page == "🔍 Recherche":
# 🎯 Titre principal
    st.markdown("<h1 style='text-align: center;'>🎬 Netflix Dashboard</h1>", unsafe_allow_html=True)

    # 🔍 Choix du type de recherche
    st.markdown("<h3 style='text-align: center;'>Rechercher par :</h3>", unsafe_allow_html=True)

    # Centrer le selectbox
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        search_type = st.selectbox("", ["Par titre", "Par acteur"], key="search_type")

    # Liste des titres et acteurs (nettoyés)
    all_titles = df['title'].unique().tolist()

    # Pour les acteurs : on sépare les chaînes comme "Actor 1, Actor 2"
    all_actors = []
    for cast in df['cast']:
        actors = [actor.strip() for actor in cast.split(",")]
        all_actors.extend(actors)
    all_actors = list(set(all_actors))  # Supprime les doublons
    all_actors.sort()  # Tri alphabétique


    if search_type == "Par titre":
        with col2:
            search_term = st.text_input("", placeholder="Ex: Dark, Inception, Money Heist", key="title_search")

        if search_term:
            suggestions = [t for t in all_titles if search_term.lower() in t.lower()]
            if suggestions:
                selected_title = st.selectbox("Sélecteur :", suggestions, key="title_suggestions", label_visibility="collapsed")
                item = df[df['title'] == selected_title].iloc[0]
                st.markdown("---")
                st.markdown(f"<h2 style='text-align: center;'>{item['title']}</h2>", unsafe_allow_html=True)
                col_left, col_right = st.columns([1, 2])
                with col_left:
                    st.write(f"**Type :** {item['type']}")
                    st.write(f"**Année :** {int(item['release_year']) if pd.notna(item['release_year']) else 'Inconnue'}")
                    st.write(f"**Pays :** {item['country']}")
                    st.write(f"**Classification :** {item['rating']}")
                    st.write(f"**Durée :** {item['duration']}")
                with col_right:
                    st.write(f"**Synopsis :** {item['description']}")
                    st.write(f"**Réalisateur :** {item['director']}")
                    st.write(f"**Acteurs :** {item['cast']}")
            else:
                st.markdown("<p style='text-align: center; color: red;'>❌ Aucun titre trouvé.</p>", unsafe_allow_html=True)

    elif search_type == "Par acteur":

        with col2:
            search_term = st.text_input("", placeholder="Ex: Tom Hanks, Leonardo DiCaprio", key="actor_search")

        if search_term:
            # Filtrer les acteurs
            matched_actors = [a for a in all_actors if search_term.lower() in a.lower()]
            if matched_actors:
                selected_actor = st.selectbox("Sélecteur :", matched_actors, key="actor_suggestions", label_visibility="collapsed")

                # Trouver tous les films/séries où cet acteur joue
                actor_mask = df['cast'].dropna().apply(lambda x: selected_actor in [a.strip() for a in x.split(",")])
                results = df[df['cast'].notna() & actor_mask]

                st.markdown(f"### 🎭 Films/séries avec **{selected_actor}**")
                for _, row in results.iterrows():
                    st.markdown(f"**{row['title']}** ({row['release_year']}) — *{row['listed_in']}*")
                    st.write(f"*{row['description']}*")
                    st.markdown("---")
            else:
                st.markdown("<p style='text-align: center; color: red;'>❌ Aucun acteur trouvé.</p>", unsafe_allow_html=True)


elif page == "📊 Dashboard Analysis":

    st.sidebar.markdown("### 🎯 Filtres du dashboard")

# Filtre par type
    selected_type = st.sidebar.multiselect(
        "Type de contenu",
        options=df['type'].dropna().unique(),
        default=df['type'].dropna().unique()
    )

    # Filtre par pays (Top 15 + autres)
    top_countries = df['country'].value_counts().head(15).index
    selected_country = st.sidebar.multiselect(
        "Pays",
        options=top_countries,
        default=[]
    )

    # Appliquer les filtres
    df_filtered = df.copy()

    if selected_type:
        df_filtered = df_filtered[df_filtered['type'].isin(selected_type)]

    if selected_country:
        df_filtered = df_filtered[df_filtered['country'].isin(selected_country)]

    # Si aucun filtre → message
    if len(df_filtered) == 0:
        st.warning("❌ Aucun résultat avec ces filtres.")
        st.stop()

        # Calculer les KPIs sur les données filtrées
    total = len(df_filtered)
    movies = len(df_filtered[df_filtered['type'] == 'Movie'])
    shows = len(df_filtered[df_filtered['type'] == 'TV Show'])
    countries = df_filtered['country'].nunique()
    top_country = df_filtered['country'].value_counts().index[0] if len(df_filtered) > 0 else "N/A"

    total = len(df_filtered)
    movies = len(df_filtered[df['type'] == 'Movie'])
    shows = len(df_filtered[df['type'] == 'TV Show'])
    countries = df_filtered['country'].nunique()
    top_country = df_filtered['country'].value_counts().index[0]
    if top_country == 'United States':
        top_country ='USA'
    avg_year = int(df['release_year'].mean())

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        styled_metric("Total Contenus", total, icon="🎬", color="#FF4B4B")
    with col2:
        styled_metric("Films", movies, icon="🎥", color="#4B8BBE")
    with col3:
        styled_metric("Séries", shows, icon="📺", color="#306998")
    with col4:
        styled_metric("Pays", countries, icon="🌍", color="#FFD43B")
    with col5:
        styled_metric("pays n°1", top_country)
    

    st.markdown("#### 🔼 Ajouts par année")
    yearly = df_filtered['year_added'].dropna().value_counts().sort_index()
    st.bar_chart(yearly)

    st.markdown("#### 🌍 Top 10 des pays")
    top10_countries = df_filtered['country'].value_counts().head(10)
    st.bar_chart(top10_countries)

    from collections import Counter

    st.markdown("#### 🎬 Top 10 des genres")
    all_genres = []
    for genre_list in df_filtered['listed_in'].dropna():
        genres = [g.strip() for g in genre_list.split(',')]
        all_genres.extend(genres)

    genre_counts = Counter(all_genres).most_common(10)
    genre_df = pd.DataFrame(genre_counts, columns=['Genre', 'Count'])
    st.bar_chart(genre_df.set_index('Genre')) 

    st.markdown("#### ⏱️ Durée des films (en minutes)")
    movie_durations = df_filtered[
        (df_filtered['type'] == 'Movie') & 
        (df_filtered['duration_num'].notna())
    ]['duration_num']

    if len(movie_durations) > 0:
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.hist(movie_durations, bins=20, color='teal', alpha=0.7, edgecolor='black')
        ax.set_title("Distribution de la durée des films")
        ax.set_xlabel("Durée (minutes)")
        ax.set_ylabel("Fréquence")
        st.pyplot(fig)
    else:
        st.write("Aucun film trouvé avec ces filtres.")




