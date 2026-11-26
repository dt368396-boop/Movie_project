import pickle
import pandas as pd
import requests
import streamlit as st
from database import create_table, add_user, login_user

create_table()
# LOGIN AND SIGN UP PAGE
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if not st.session_state.logged_in:
    st.title("🎬 Movie Recommender System")
    option = st.selectbox("Choose an option",["Login", "Sign Up"])
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if option == "Sign Up":
        if st.button("Create Account"):
            if add_user(username, password):
                st.success("Account created successfully! Now login.")
            else:
                st.error("Username already exists!")
    else:
        if st.button("Login"):
            user = login_user(username, password)
            if user:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Incorrect username or password.")

# Fetch Movie Poster
def fetch_poster(movie_id):
    # Paste your TMDB API key here
    api_key = "73f3a5d0d9690726c45b3f0a0c2c8e04"

    # TMDB API URL
    movie_id = int(movie_id)
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}&language=en-US"
    # print(url)
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        # Convert response to Python dictionary
        data = response.json()
        # First create poster_path
        poster_path = data.get("poster_path")
        # Then print poster_path
        print("Movie ID:", movie_id, "Poster path:", poster_path)

        # Check if the poster exists
        if poster_path:
            return "https://image.tmdb.org/t/p/w500/" + poster_path

        # If there is no poster
        return "https://via.placeholder.com/500x750.png?text=No+Poster"

    except requests.exceptions.RequestException as error:
        # Print the error in the terminal
        print("Poster error:", error)

        # Show a placeholder image
        return "https://via.placeholder.com/500x750.png?text=No+Poster"

# RECOMMEND MOVIES

def recommend(movie_name):
    # Find the index of the selected movie
    movie_index = movies[movies["title"] == movie_name].index[0]
    # Get similarity scores
    distances = similarity[movie_index]
    # Get the 5 most similar movies
    movies_list = sorted(list(enumerate(distances)),reverse=True,key=lambda x: x[1])[1:6]
    recommended_movies = []
    recommended_movies_posters = []
    for i in movies_list:
        # Get the movie ID
        movie_id = movies.iloc[i[0]]["movie_id"]
        movie_title = movies.iloc[i[0]]["title"]

        # print("Fetching movie:", movie_title, "| ID:", movie_id)
        # Add the movie name
        recommended_movies.append(movie_title)
        # Fetch the poster URL
        poster_url = fetch_poster(movie_id)
        # Add the poster URL
        recommended_movies_posters.append(poster_url)
    return recommended_movies, recommended_movies_posters

# LOAD MOVIE DATA AND ML MODEL
movie_dict = pickle.load(open("movie_dict.pkl", "rb"))
movies = pd.DataFrame(movie_dict)
similarity = pickle.load(open("similarity.pkl", "rb"))
# STREAMLIT DASHBOARD
st.set_page_config(page_title="Movie Recommender System", layout="wide")
if st.session_state.logged_in:
    st.title("🎬 Movie Recommendation App")
    st.write("Select a movie and get 5 similar movie recommendations.")
    selected_movie = st.selectbox("Select a Movie", movies["title"].values)
    if st.button("Recommend"):
        names, posters = recommend(selected_movie)
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.write(names[0])
            st.image(posters[0], use_container_width=True)

        with col2:
            st.write(names[1])
            st.image(posters[1], use_container_width=True)

        with col3:
            st.write(names[2])
            st.image(posters[2], use_container_width=True)

        with col4:
            st.write(names[3])
            st.image(posters[3], use_container_width=True)

        with col5:
            st.write(names[4])
            st.image(posters[4], use_container_width=True)