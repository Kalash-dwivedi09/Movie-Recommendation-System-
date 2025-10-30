import pickle
import streamlit as st
import requests
import pandas as pd
import time

def fetch_poster(movie_id, max_retries=3):
    api_key = "178e64c35e1f55504dffa3c4347a65cf"  # Replace with a new key if needed
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}&language=en-US"
    for attempt in range(max_retries):
        try:
            response = requests.get(url, headers={"Accept": "application/json"}, timeout=10)
            response.raise_for_status()
            data = response.json()
            poster_path = data.get('poster_path')
            return f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else "https://via.placeholder.com/500x750?text=No+Image"  # Fallback image
        except requests.exceptions.RequestException as e:
            if attempt < max_retries - 1:
                time.sleep(2)  # Wait 2 seconds before retrying
                continue
            st.error(f"Error fetching poster for movie ID {movie_id}: {e}")
            return "https://via.placeholder.com/500x750?text=Error+Loading"  # Fallback for failed attempts

def recommend(movie):
    try:
        index = movies[movies['title'] == movie].index[0]
        distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
        recommended_movies_name = []
        recommended_movies_poster = []
        for i in distances[1:6]:
            movie_row = movies.iloc[i[0]]
            movie_id = movie_row['movie_id']
            recommended_movies_poster.append(fetch_poster(movie_id))
            recommended_movies_name.append(movie_row['title'])
        return recommended_movies_name, recommended_movies_poster
    except (IndexError, KeyError) as e:
        st.error(f"Error in recommendation: {e}")
        return [], []
    except Exception as e:
        st.error(f"Unexpected error in recommendation: {e}")
        return [], []

st.header("Movies Recommendation System Using Machine Learning")

try:
    with open('artifacts/movie_list.pkl', 'rb') as file:
        movies = pickle.load(file)
    with open('artifacts/similarity.pkl', 'rb') as file:
        similarity = pickle.load(file)
    if not isinstance(movies, pd.DataFrame) or 'title' not in movies.columns or 'movie_id' not in movies.columns:
        st.error("Error: Invalid data format in 'movie_list.pkl'. Ensure it contains 'title' and 'movie_id' columns.")
        st.stop()
except FileNotFoundError:
    st.error("Error: 'artifacts/movie_list.pkl' or 'artifacts/similarity.pkl' not found. Please generate these files first.")
    st.stop()
except Exception as e:
    st.error(f"Error loading pickle files: {e}")
    st.stop()

movies_list = movies['title'].values
selected_movie = st.selectbox(
    'Type or select a movie to get recommendation',
    movies_list
)

if st.button('Show recommendation'):
    recommended_movies_name, recommended_movies_poster = recommend(selected_movie)
    if recommended_movies_name and recommended_movies_poster:
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.text(recommended_movies_name[0] if recommended_movies_poster[0] else "N/A")
            if recommended_movies_poster[0]:
                st.image(recommended_movies_poster[0])
        with col2:
            st.text(recommended_movies_name[1] if recommended_movies_poster[1] else "N/A")
            if recommended_movies_poster[1]:
                st.image(recommended_movies_poster[1])
        with col3:
            st.text(recommended_movies_name[2] if recommended_movies_poster[2] else "N/A")
            if recommended_movies_poster[2]:
                st.image(recommended_movies_poster[2])
        with col4:
            st.text(recommended_movies_name[3] if recommended_movies_poster[3] else "N/A")
            if recommended_movies_poster[3]:
                st.image(recommended_movies_poster[3])
        with col5:
            st.text(recommended_movies_name[4] if recommended_movies_poster[4] else "N/A")
            if recommended_movies_poster[4]:
                st.image(recommended_movies_poster[4])
    else:
        st.write("No recommendations available due to an error.")