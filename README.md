
# 🎬 CINETOMY
### A Personalized Movie Recommendation System
## 🌐 Live Demo

🚀 **Try Cinetomy:** https://cinetomy-moives.streamlit.app/

Explore personalized movie recommendations, mood-based discovery, explainable AI recommendations, and more.
Cinetomy is a machine-learning-powered movie recommendation application designed to help users discover movies based on their mood, preferences, storytelling interests, and viewing choices.

Unlike conventional recommendation systems that primarily rely on genres or popularity, Cinetomy considers narrative characteristics, emotional preferences, pacing, endings, and other movie attributes to generate personalized recommendations.

---

## ✨ Key Features

### 1. Personalized Movie Recommendations
- Machine learning-based movie scoring and ranking.
- Recommendations based on user preferences.
- Adjustable number of movie recommendations.
- Genre-based filtering.

### 2. Mood-Based Discovery
Users can discover movies based on their current mood:
- Happy
- Sad
- Bittersweet
- Energized
- Neutral

### 3. Storytelling Preferences
Customize recommendations based on:
- Preferred ending styles.
- Plot twists and unpredictability.
- Strong pacing and tight story structure.
- Avoiding clichés, plot holes, and narrative inconsistencies.

### 4. Content Preferences
- Family-friendly movie filtering.
- Avoid movies containing animal harm.
- Avoid photosensitivity warnings.
- Include or exclude sequels and franchises.

### 5. Explainable AI
Cinetomy uses SHAP (SHapley Additive exPlanations) to explain individual movie predictions.

Users can understand which movie characteristics positively or negatively influence a predicted score.

### 6. Movie Details and Discovery
- Movie posters and backdrops.
- Movie descriptions and genres.
- Official YouTube trailers.
- Streaming availability in India and the United States.
- Similar movie recommendations using cosine similarity.

### 7. Movie Assistant – Alex
An integrated rule-based chatbot that helps users:
- Discover movies.
- Get movie recommendations.
- Search for specific movies.
- Explore the movie catalog.
- Discover cinema trivia.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend / UI | Streamlit |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Model Serialization | Joblib |
| Explainable AI | SHAP |
| Similarity Analysis | Cosine Similarity |
| Movie Metadata | TMDB API |
| Version Control | Git, GitHub, Git LFS |

---

## 📂 Project Structure

```text
CINETOMY/
│
├── app.py
├── tmdb_enrichment.py
├── requirements.txt
├── README.md
├── .gitignore
├── .gitattributes
│
├── assets/
│   └── welcome_background.png
│
├── components/
│   ├── cards.py
│   ├── chatbot.py
│   ├── detail.py
│   └── sidebar.py
│
├── data/
│   ├── cinetomy_final_model_ready_dataset.csv
│   └── cinetomy_movie_metadata.csv
│
├── model/
│   ├── cinetomy_final_model.pkl
│   └── cinetomy_feature_columns.pkl
│
├── styles/
│   └── theme.css
│
└── utils/
    ├── helpers.py
    ├── model.py
    ├── shap_utils.py
    └── tmdb.py
```

---

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.10 or later
- Git
- Git LFS

### Step 1: Clone the Repository

```bash
git clone https://github.com/tanushjindal1903/CINETOMY.git
```

Navigate to the project directory:

```bash
cd CINETOMY
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure TMDB API

Cinetomy uses The Movie Database (TMDB) API to retrieve movie trailers.

Create a file named:

`.streamlit/secrets.toml`

Add your TMDB API key:

```toml
TMDB_API_KEY = "YOUR_TMDB_API_KEY"
```

Get an API key from:

https://www.themoviedb.org/

Keep this file private. Never upload your API key to GitHub.

### Step 5: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

---

## 🧠 Machine Learning and Recommendation Approach

Cinetomy uses a trained machine learning model to predict movie preference scores based on engineered movie characteristics and user-selected preferences.

The application:
1. Loads the trained model and feature columns.
2. Filters movies according to user preferences.
3. Predicts scores for the filtered movies.
4. Ranks movies based on predicted scores.
5. Displays the highest-ranked recommendations.

SHAP is used to explain the contribution of individual features to a movie's predicted score.

Cosine similarity is used to identify movies with similar feature representations.

---

## 🔗 External Resources

- GitHub Repository: https://github.com/tanushjindal1903/CINETOMY
- TMDB API: https://developer.themoviedb.org/

Movie metadata and images are provided through TMDB.

---

## 👨‍💻 Author

**Tanush Jindal**

Computer Science and Engineering Student

Guru Nanak Dev Engineering College, Ludhiana

---

## ⭐ Acknowledgements

- The Movie Database (TMDB) for movie metadata and API services.
- Streamlit for the interactive application framework.
- The open-source Python machine learning ecosystem.
