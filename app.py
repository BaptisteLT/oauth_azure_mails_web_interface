import os # <-- IMPORTÉ EN PREMIER SELON LA CONVENTION PYTHON

from dotenv import load_dotenv
load_dotenv()

from flask import Flask, redirect, url_for, render_template_string, session, request
from flask_dance.contrib.azure import make_azure_blueprint, azure
from oauthlib.oauth2 import WebApplicationClient
import requests

# --- Initialisation de l'Application Flask ---
app = Flask(__name__)

# La SECRET_KEY est obligatoire pour gérer les sessions
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "fallback_secret_key_a_changer")

# --- CORRECTION DE L'ERREUR INSECURE_TRANSPORT (Développement local) ---
# Ceci configure la librairie OAuth pour autoriser les connexions HTTP (http://127.0.0.1:5000)
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"
# --- FIN CORRECTION ---


# --- Blueprint Microsoft/Azure (Accès aux mails Outlook) ---
azure_bp = make_azure_blueprint(
    client_id=os.environ.get("MICROSOFT_OAUTH_CLIENT_ID"),
    client_secret=os.environ.get("MICROSOFT_OAUTH_CLIENT_SECRET"),
    # AJOUTÉ : Définit le locataire spécifique pour contourner l'erreur AADSTS50194
    # Vous devez définir la variable MICROSOFT_TENANT_ID dans votre .env (voir instructions ci-dessous)
    tenant=os.environ.get("MICROSOFT_TENANT_ID"),
    # Scopes nécessaires pour lire l'identité et les e-mails
    scope=["User.Read", "Mail.Read"],
    redirect_to="bienvenue" # Nom de la fonction de redirection après succès
)
app.register_blueprint(azure_bp, url_prefix="/login")


# --- Route d'Accueil (Index) ---
@app.route("/")
def index():
    is_logged = azure.authorized
    username = "Invité"
    
    if is_logged:
        # Tente de récupérer le nom d'affichage de l'utilisateur Microsoft
        try:
            # L'API reste la même car Microsoft Graph est le point d'accès
            resp = azure.get("https://graph.microsoft.com/v1.0/me") 
            if resp.ok:
                username = resp.json().get("displayName", "Utilisateur Microsoft")
            else:
                # Échec de la requête (token invalide/expiré)
                username = "Erreur de récupération d'infos"
                is_logged = False
        except Exception:
             # Si le token est invalide ou expiré, déconnecter l'utilisateur
             is_logged = False
             if 'azure_oauth_token' in session: del session['azure_oauth_token'] 

    html_content = f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <title>Outlook Mail App</title>
        <style>
            body {{ font-family: sans-serif; margin: 0; padding: 0; background-color: #f4f4f9; }}
            .header {{ background-color: #0078D4; color: white; padding: 15px 20px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            .header a {{ color: white; text-decoration: none; padding: 8px 15px; border-radius: 4px; border: 1px solid white; margin-left: 10px; transition: background-color 0.3s; }}
            .header a:hover {{ background-color: #005A9E; }}
            .content {{ padding: 40px 20px; text-align: center; }}
            .logged-in-msg {{ background-color: #D4EBF1; color: #005A9E; border: 1px solid #0078D4; padding: 15px; border-radius: 8px; margin-top: 20px; display: inline-block; }}
            .login-btn {{ background-color: #0078D4; color: white; padding: 12px 25px; border-radius: 6px; text-decoration: none; font-weight: bold; margin-top: 20px; display: inline-block; }}
            .login-btn:hover {{ background-color: #005A9E; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Outlook Mail Viewer 📧</h1>
            <div>
                {"<a href='/logout'>Déconnexion</a>" if is_logged else ''}
            </div>
        </div>

        <div class="content">
            <h2>Bienvenue, {username}</h2>

            {'<p class="logged-in-msg">✅ Connexion Microsoft/Outlook réussie.</p>' if is_logged else '''
                <p>⚠️ Veuillez vous connecter pour accéder à vos e-mails étudiants.</p>
                <a href="/login/azure" class="login-btn">Se connecter avec Microsoft</a>
            '''}

            {'<p style="margin-top: 30px;"><a href="/secure-mail-access">➡️ Voir mes derniers e-mails Outlook</a></p>' if is_logged else ''}

        </div>
    </body>
    </html>
    """
    return render_template_string(html_content)


# --- Route Sécurisée (Accès Mails Outlook) ---
@app.route("/secure-mail-access")
def secure_mail_access():
    if not azure.authorized:
        # Si non connecté, redirige vers la connexion Microsoft
        return redirect(url_for("azure.login"))

    mail_content = ""
    try:
        # Appel à Microsoft Graph pour les 5 derniers messages
        resp = azure.get(
            "https://graph.microsoft.com/v1.0/me/mailfolders/inbox/messages?$top=5&$select=subject,sender,receivedDateTime"
        )

        if resp.ok:
            messages = resp.json().get("value", [])
            mail_list = "<ul style='list-style-type: none; padding: 0; max-width: 600px; margin: 20px auto; text-align: left;'>"
            for msg in messages:
                sender = msg['sender']['emailAddress']['name']
                subject = msg['subject']
                received = msg['receivedDateTime'][:10] 
                mail_list += f"<li style='border: 1px solid #ddd; margin-bottom: 10px; padding: 10px; border-radius: 5px;'><strong>De:</strong> {sender}<br><strong>Objet:</strong> {subject}<br><small>Reçu: {received}</small></li>"
            mail_list += "</ul>"
            mail_content = f"<h2 style='color: #0078D4;'>Vos 5 Derniers Mails Outlook :</h2>{mail_list}"
        else:
            mail_content = f"<h2>Erreur d'accès aux mails</h2><p>L'API Microsoft Graph a retourné une erreur: {resp.status_code}. Vérifiez les scopes ('Mail.Read') et le consentement administrateur.</p>"

    except Exception as e:
        mail_content = f"<h2>Erreur inattendue</h2><p>Une erreur s'est produite lors de la connexion à l'API: {e}</p>"
        
    
    content = f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <title>Accès Mails Sécurisé</title>
        <style>
            body {{ font-family: sans-serif; margin: 0; padding: 0; background-color: #f4f4f9; text-align: center; }}
            .container {{ padding: 20px; }}
            h1 {{ color: #0078D4; margin-top: 0; }}
            a {{ color: #0078D4; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔒 Accès Sécurisé - Mails</h1>
            <p>Le token d'accès Microsoft est utilisé pour interroger Microsoft Graph.</p>
            {mail_content}
            <p style="margin-top: 30px;"><a href="/">⬅️ Retour à l'accueil</a></p>
        </div>
    </body>
    </html>
    """
    return render_template_string(content)


# --- Route de Redirection (après Login Microsoft) ---
@app.route("/bienvenue")
def bienvenue():
    # Redirige simplement l'utilisateur vers la page d'accueil
    return redirect(url_for("index"))

# --- Route de Déconnexion ---
@app.route("/logout")
def logout():
    # Supprime le token de Microsoft de la session Flask
    if 'azure_oauth_token' in session:
        del session['azure_oauth_token']
        
    return redirect(url_for("index"))

# --- Lancement de l'Application ---
if __name__ == "__main__":
    app.run(debug=True)
