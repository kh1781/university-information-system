
import os
from flask import Flask, render_template, abort
import psycopg2
import psycopg2.extras
from admin_api import admin



app = Flask(
    __name__,
    template_folder="../frontend",
    static_folder="../frontend",
    static_url_path="/static"
)


DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": 5432,
    "dbname": "university_umbb",
    "user": "postgres",
    "password": "5432"
}


app.register_blueprint(admin)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-development-key-change-me"
)

def get_connection():
    database_url = os.environ.get("DATABASE_URL")

    if database_url:
        return psycopg2.connect(database_url)

    return psycopg2.connect(**DB_CONFIG)


def fetch_all(query, params=None):
    """
    Exécute une requête SELECT (paramétrée) et retourne
    toutes les lignes sous forme de liste de dictionnaires.
    Exemple d'accès dans le HTML : annonce.title
    """
    connection = get_connection()
    try:
        cursor = connection.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute(query, params)
        rows = cursor.fetchall()
        cursor.close()
        return rows
    finally:
        connection.close()


@app.route("/")
def index():
    """Page d'accueil : les 3 dernières annonces publiées."""
    latest_news = fetch_all(
        """
        SELECT a.id, a.title, a.summary, a.published_at,
               d.name AS department_name
        FROM announcements a
        JOIN departments d ON d.id = a.department_id
        WHERE a.status = 'published'
        ORDER BY a.published_at DESC
        LIMIT 6
        """
    )
    return render_template("univ_face/index.html", latest_news=latest_news)


@app.route("/departments")
def departments():
    """Page des départements : tous les départements enregistrés."""
    departments_list = fetch_all(
        "SELECT id, name, description FROM departments ORDER BY name"
    )
    return render_template("univ_face/departement.html",
                           departments=departments_list)


@app.route("/departments/<int:department_id>")
def department_detail(department_id):
    """
    Page de détail d'un département : description détaillée,
    localisation, téléphone et annonces publiées de ce département.
    """
    # 1. On cherche le département demandé
    found = fetch_all(
        """
        SELECT id, name, description, long_description, location, phone
        FROM departments
        WHERE id = %s
        """,
        (department_id,)
    )

    # Si l'identifiant n'existe pas : erreur 404 (page introuvable)
    if not found:
        abort(404)

    # 2. On cherche les annonces publiées de ce département (jamais les brouillons)
    department_news = fetch_all(
        """
        SELECT id, title, summary, content, published_at
        FROM announcements
        WHERE department_id = %s AND status = 'published'
        ORDER BY published_at DESC
        """,
        (department_id,)
    )

   
    return render_template("univ_face/departement.html",
                           department=found[0],
                           department_news=department_news)


@app.route("/news")
def news():
    """Page des actualités : toutes les annonces publiées (jamais les brouillons)."""
    news_list = fetch_all(
        """
        SELECT a.id, a.title, a.summary, a.content, a.published_at,
               d.name AS department_name
        FROM announcements a
        JOIN departments d ON d.id = a.department_id
        WHERE a.status = 'published'
        ORDER BY a.published_at DESC
        """
    )
    return render_template("univ_face/news.html", news_list=news_list)

 
# ------------------------------------------------------------
# 4. Lancement du serveur
# ------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=False)
