Historique Complet de la Conversation (Projet Outlook/OAuth)

Ce document retrace les étapes, les questions, et les résolutions clés qui ont mené à la création de l'application Flask d'authentification Microsoft Outlook/Azure AD.
1. Phase Initiale : Définition du Concept et Théorie

Cette phase a établi la distinction fondamentale entre l'autorisation et l'authentification, essentielle pour le projet.

Acteur
	

Action

Utilisateur
	

Question théorique sur l'utilisation d'OAuth pour l'authentification.

Réponse
	

Clarification de la différence entre OAuth (Autorisation) et OpenID Connect (Authentification), avec analogie.
1.1. Prompts & Actions

Prompt Utilisateur

    Peut-on s'authentifier en oAuth avec oAuth?

Réponse/Action

    Réponse théorique expliquant que OAuth est pour l'autorisation (accès aux ressources) et OIDC est pour l'authentification (identité), qui est une couche au-dessus d'OAuth.

Prompt Utilisateur

    Donne moi toutes les étapes pour créer un projet python simple... qui utilisera oAuth via idéalement plusieurs méthodes comme Google, Facebook, Github, etc. Il me faut aussi une URL sécurisée... pour récupérer mes mails étudiants Outlook.

Réponse/Action

    Fourniture du premier fichier app.py basé sur Flask et Flask-Dance (avec Google/GitHub), des instructions d'installation, et des étapes de configuration.

Prompt Utilisateur

    Je veux le code que pour google. Je mets quoi dans Origines JavaScript autorisées et URI de redirection autorisés

Réponse/Action

    Simplification de app.py pour n'inclure que le blueprint Google. Fourniture des URLs exactes pour la console Google.

2. Phase de Configuration et de Débogage Local

Cette phase a traité des erreurs de transport, de l'installation des dépendances, et de la transition complète vers le fournisseur Microsoft.
2.1. Gestion des Secrets et des Dépendances

Problème
	

Résolution

Où mettre les secrets ?
	

Explication de l'utilisation des variables d'environnement PowerShell ($env:) et de la méthode propre avec .env et python-dotenv.

Erreur de connexion (Navigateur)
	

Ajout de from dotenv import load_dotenv; load_dotenv() en haut de app.py pour charger les variables.

Erreur : InsecureTransportError
	

Correction de l'erreur de sécurité en développement local : Ajout de la configuration globale os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1" dans app.py.

Transition Microsoft
	

Suppression du code Google et introduction de flask_dance.contrib.azure avec une vérification des dépendances via pip install "Flask-Dance[azure]".
2.2. Problèmes d'Importation et de Clés

Prompt Utilisateur

    Erreur persistante : ModuleNotFoundError: No module named 'flask_dance.contrib.microsoft'

Réponse/Action

    Correction du nom du module vers flask_dance.contrib.azure. Instruction de relancer l'installation avec pip install "Flask-Dance[azure]" dans le (venv).

Prompt Utilisateur

    Erreur : AADSTS700016: Application with identifier 'None' was not found...

Réponse/Action

    Diagnostic : L'ID Client est lu comme None (os.environ.get(...) ne fonctionne pas). Ajout d'une vérification critique (raise EnvironmentError) pour confirmer que le .env n'est pas lu, forçant l'utilisateur à définir les clés manuellement via $env: dans PowerShell.

3. Phase de Configuration Azure AD (Locataire)

Cette phase a permis de corriger les problèmes spécifiques à l'utilisation d'un compte étudiant/professionnel (mono-locataire).

Prompt Utilisateur

    Erreur : AADSTS50194: Application... is not configured as a multi-tenant application... Use a tenant-specific endpoint.

Réponse/Action

    Diagnostic : L'application, configurée comme mono-locataire, utilise l'endpoint générique /common.

    Correction : Ajout du paramètre tenant=os.environ.get("MICROSOFT_TENANT_ID") au make_azure_blueprint pour forcer l'utilisation de l'endpoint spécifique à l'organisation ("CCI EURE ET LOIR"). Instructions fournies pour trouver et définir l'ID de Locataire (Tenant ID) dans le Portail Azure.

4. Documentation

Prompt Utilisateur

    Quel format pour afficher mes prompts utilisés pour ce projet

Réponse/Action

    Fourniture de trois formats de documentation des prompts en Markdown : Journal simple, Tableau Q&A structuré, et Bloc de code détaillé.