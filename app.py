import streamlit as st
import pandas as pd

# Set page config
st.set_page_config(page_title="Couch Recommendation", page_icon="🍿", layout="centered")

# --- CUSTOM CSS ---
style_code = """
    <style>
    .stApp { background-color: #141414; color: white; }
    .stTextInput>div>div>input {
        background-color: #333 !important; color: white !important;
        border-radius: 10px !important; border: 1px solid #e50914 !important;
    }
    .movie-card {
        background-color: #222; padding: 20px; border-radius: 15px;
        border-left: 5px solid #e50914; margin-bottom: 20px;
    }
    .direct-match {
        border-left: 5px solid #00FF00 !important; /* Green border for direct hits */
        background-color: #1a2e1a;
    }
    h1, h2, h3, h4 { color: #e50914 !important; }
    </style>
    """
st.markdown(style_code, unsafe_allow_html=True)

@st.cache_data
def load_data():
    df = pd.read_csv('movies.csv')
    # If you have a bollywood.csv, uncomment these lines:
    # df_bolly = pd.read_csv('bollywood.csv')
    # df = pd.concat([df, df_bolly], ignore_index=True)
    
    df['title'] = df['title'].fillna('Unknown')
    df['overview'] = df['overview'].fillna('')
    df['release_date'] = df['release_date'].astype(str)
    return df

df = load_data()

if 'history' not in st.session_state:
    st.session_state['history'] = []

st.markdown("<h1 style='text-align: center; color: #e50914;'>🎬 COUCH RECOMMENDATION</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>Exact titles or general vibes—we find both.</p>", unsafe_allow_html=True)
st.divider()

user_input = st.text_input("", placeholder="Type a movie name or a vibe (e.g. 'Sholay' or 'space adventure')")

if user_input:
    search_term = user_input.strip().lower()
    
    # --- STEP 1: DIRECT MATCH LOGIC ---
    # We check if the input matches any title exactly (case-insensitive)
    direct_match = df[df['title'].str.lower() == search_term]
    
    if not direct_match.empty:
        st.write("### 🎯 Exact Match Found!")
        for _, movie in direct_match.iterrows():
            st.markdown(f"""
                <div class="movie-card direct-match">
                    <h2 style='color: white; margin-top: 0;'>{movie['title']}</h2>
                    <p style='color: #00FF00; font-weight: bold;'>⭐ {movie['vote_average']} | DIRECT HIT</p>
                    <p style='color: #ccc;'>{movie['overview']}</p>
                </div>
            """, unsafe_allow_html=True)
            if movie['title'] not in st.session_state['history']:
                st.session_state['history'].insert(0, movie['title'])
                
    # --- STEP 2: VIBE SEARCH (THE REGULAR SEARCH) ---
    else:
        stop_words = ["i", "want", "to", "watch", "something", "thats", "is", "a", "the", "and", "has"]
        keywords = [w for w in search_term.split() if w not in stop_words]
        pattern = '|'.join(keywords)
        
        matches = df[df['overview'].str.contains(pattern, case=False)]
        top_5 = matches.sort_values(by='popularity', ascending=False).head(5)

        if not top_5.empty:
            st.write(f"### 🍿 Recommended for your vibe...")
            for _, movie in top_5.iterrows():
                st.markdown(f"""
                    <div class="movie-card">
                        <h2 style='color: white; margin-top: 0;'>{movie['title']}</h2>
                        <p style='color: #e50914; font-weight: bold;'>⭐ {movie['vote_average']} | 📅 {movie['release_date'][:4]}</p>
                        <p style='color: #ccc; font-style: italic;'>{movie['overview']}</p>
                    </div>
                """, unsafe_allow_html=True)
                if movie['title'] not in st.session_state['history']:
                    st.session_state['history'].insert(0, movie['title'])
        else:
            st.error("No direct matches or vibes found. Try again!")

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("<h2 style='color: #e50914;'>📜 History</h2>", unsafe_allow_html=True)
    for item in st.session_state['history'][:10]:
        st.write(f"• {item}")
    if st.sidebar.button("Clear History"):
        st.session_state['history'] = []
        st.rerun()