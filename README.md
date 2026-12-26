# E-Wallet Multi-Devises (ICT201)

Prototype pédagogique de portefeuille numérique multi-devises (XAF, USD, EUR) développé avec **Python / Django / SQLite**.

## État du projet — Sprint 1 (Socle & Authentification)

- [x] **PB-01** : Initialisation du projet Django, SQLite, `requirements.txt`, 6 applications et dépôt Git/GitHub.
- [x] **PB-02** : Modèle `UserProfile` relié au `User` Django (`full_name`, `role`, `status`).
- [x] **PB-03** : Inscription, connexion et déconnexion sécurisées (hachage PBKDF2 + protection CSRF).
- [x] **PB-04** : Contrôle d'accès par rôle et blocage des comptes `SUSPENDED`.

## Installation et lancement

```bash
git clone [https://github.com/DJENU237/ewallet.git](https://github.com/DJENU237/ewallet.git)
cd ewallet
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
