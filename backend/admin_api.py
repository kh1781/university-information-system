import os
import psycopg2
import secrets
import hmac

from psycopg2.extras import RealDictCursor
from flask import Blueprint, request, render_template, redirect, url_for, session
from werkzeug.security import check_password_hash


admin = Blueprint("admin", __name__)


# ==========================================
# CONNEXION À LA BASE DE DONNÉES
# ==========================================

def connect_db():
    database_url = os.environ.get("DATABASE_URL")

    if database_url:
        return psycopg2.connect(database_url)

    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        database="university_umbb",
        user="postgres",
        password="5432",
        port=5432
    )


# ==========================================
# PROTECTION CSRF
# ==========================================

def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    return session["csrf_token"]


def check_csrf():
    token = request.form.get("csrf_token", "")

    return (
        "csrf_token" in session
        and hmac.compare_digest(session["csrf_token"], token)
    )


# ==========================================
# VÉRIFICATION ADMINISTRATEUR
# ==========================================

def is_admin():
    return "admin_id" in session


# ==========================================
# CONNEXION ADMINISTRATEUR
# ==========================================
@admin.route("/admin/login", methods=["GET", "POST"])
def login():

    error = None

    if request.method == "POST":

        if not check_csrf():
            error = "Erreur de sécurité. Veuillez réessayer."

        else:
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")

            conn = connect_db()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute(
                "SELECT * FROM admins WHERE username = %s",
                (username,)
            )

            admin_user = cur.fetchone()

            cur.close()
            conn.close()

            if admin_user and check_password_hash(
                admin_user["password"], password
            ):
                session.clear()
                session["admin_id"] = admin_user["id"]
                csrf_token()

                return redirect(url_for("admin.dashboard"))

            else:
                session.clear()
                error = "Nom d'utilisateur ou mot de passe incorrect."

    return render_template(
        "admin_face/admin_log.html",
        error=error,
        csrf_token=csrf_token()
    )

# ==========================================
# DÉCONNEXION
# ==========================================

@admin.route("/admin/logout", methods=["POST"])
def logout():

    if not is_admin():
        return redirect(url_for("admin.login"))

    if not check_csrf():
        return "Formulaire invalide.", 400

    session.clear()

    return redirect(url_for("admin.login"))


# ==========================================
# TABLEAU DE BORD
# ==========================================

@admin.route("/admin/dashboard")
def dashboard():

    if not is_admin():
        return redirect(url_for("admin.login"))

    conn = None

    try:
        conn = connect_db()

        with conn.cursor(cursor_factory=RealDictCursor) as cur:

            # Récupération des actualités
            cur.execute("""
                SELECT announcements.*,
                       departments.name AS department_name
                FROM announcements
                JOIN departments
                ON announcements.department_id = departments.id
                ORDER BY published_at DESC
            """)

            announcements = cur.fetchall()

            # Récupération des départements
            cur.execute("""
                SELECT * FROM departments
                ORDER BY name
            """)

            departments = cur.fetchall()

            # Récupération d'une actualité à modifier
            edit_item = None
            edit_id = request.args.get("edit", type=int)

            if edit_id:
                cur.execute(
                    "SELECT * FROM announcements WHERE id = %s",
                    (edit_id,)
                )

                edit_item = cur.fetchone()

        return render_template(
            "admin_face/admin_dashboard.html",
            announcements=announcements,
            departments=departments,
            edit_item=edit_item,
            csrf_token=csrf_token()
        )

    except (psycopg2.Error, UnicodeDecodeError) as e:

        print("Erreur du tableau de bord :", repr(e))

        return "Impossible de charger le tableau de bord.", 500

    finally:
        if conn:
            conn.close()


# ==========================================
# AJOUTER OU MODIFIER UNE ACTUALITÉ
# ==========================================

@admin.route("/admin/announcements/save", methods=["POST"])
def save():

    if not is_admin():
        return redirect(url_for("admin.login"))

    if not check_csrf():
        return "Formulaire invalide.", 400

    title = request.form.get("title", "").strip()
    summary = request.form.get("summary", "").strip()
    content = request.form.get("content", "").strip()
    department_id = request.form.get("department_id", "")
    status = request.form.get("status", "")
    announcement_id = request.form.get("announcement_id", "").strip()

    # Vérification des champs
    if not title or not content or not department_id:
        return "Veuillez remplir les champs obligatoires.", 400

    if len(title) > 200 or len(summary) > 300:
        return "Le titre ou le résumé est trop long.", 400

    if status not in ["draft", "published"]:
        return "Statut invalide.", 400

    try:
        department_id = int(department_id)

        if announcement_id:
            announcement_id = int(announcement_id)

    except ValueError:
        return "Identifiant invalide.", 400

    conn = None

    try:
        conn = connect_db()

        with conn.cursor() as cur:

            # Vérifier le département
            cur.execute(
                "SELECT id FROM departments WHERE id = %s",
                (department_id,)
            )

            if not cur.fetchone():
                return "Département introuvable.", 404

            if announcement_id:

                # Modifier une actualité
                cur.execute("""
                    UPDATE announcements
                    SET title = %s,
                        summary = %s,
                        content = %s,
                        department_id = %s,
                        status = %s
                    WHERE id = %s
                """, (
                    title,
                    summary,
                    content,
                    department_id,
                    status,
                    announcement_id
                ))

                if cur.rowcount == 0:
                    return "Actualité introuvable.", 404

            else:

                # Ajouter une actualité
                cur.execute("""
                    INSERT INTO announcements
                    (title, summary, content, department_id, status)
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    title,
                    summary,
                    content,
                    department_id,
                    status
                ))

        conn.commit()

        return redirect(url_for("admin.dashboard"))

    except (psycopg2.Error, UnicodeDecodeError) as e:

        if conn:
            conn.rollback()

        print("Erreur d'enregistrement :", repr(e))

        return "Erreur lors de l'enregistrement de l'actualité.", 500

    finally:
        if conn:
            conn.close()


# ==========================================
# SUPPRIMER UNE ACTUALITÉ
# ==========================================

@admin.route("/admin/announcements/delete", methods=["POST"])
def delete():

    if not is_admin():
        return redirect(url_for("admin.login"))

    if not check_csrf():
        return "Formulaire invalide.", 400

    try:
        announcement_id = int(
            request.form.get("announcement_id", "")
        )

    except ValueError:
        return "Identifiant invalide.", 400

    conn = None

    try:
        conn = connect_db()

        with conn.cursor() as cur:

            cur.execute(
                "DELETE FROM announcements WHERE id = %s",
                (announcement_id,)
            )

            if cur.rowcount == 0:
                return "Actualité introuvable.", 404

        conn.commit()

        return redirect(url_for("admin.dashboard"))

    except (psycopg2.Error, UnicodeDecodeError) as e:

        if conn:
            conn.rollback()

        print("Erreur de suppression :", repr(e))

        return "Erreur lors de la suppression.", 500

    finally:
        if conn:
            conn.close()
