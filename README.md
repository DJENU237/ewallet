# E-Wallet Multi-Devises (ICT201)

Prototype pédagogique de portefeuille numérique multi-devises (XAF, USD, EUR) développé avec **Python / Django / SQLite**.

## État du projet

### Sprint 1 — Socle & Authentification
- [x] **PB-01** : Initialisation du projet Django, SQLite, `requirements.txt`, 6 applications et dépôt Git/GitHub.
- [x] **PB-02** : Modèle `UserProfile` relié au `User` Django (`full_name`, `role`, `status`).
- [x] **PB-03** : Inscription, connexion et déconnexion sécurisées (hachage PBKDF2 + CSRF).
- [x] **PB-04** : Contrôle d'accès par rôle et blocage/suspension des comptes `SUSPENDED`.

### Sprint 2 — Devises, Portefeuilles & Transferts P2P
- [x] **PB-05 / PB-09** : Modèles `Currency` (`XAF`, `USD`, `EUR`) et `ExchangeRate` avec historique et contrainte `rate > 0`.
- [x] **PB-10** : Moteur de conversion `exchange/services.py` en `decimal.Decimal` (taux direct/inverse, `ROUND_HALF_UP`).
- [x] **PB-06 / PB-07 / PB-08** : Modèle `Wallet` (`UniqueConstraint`, `CheckConstraint(balance >= 0)`), création auto des 3 portefeuilles à 0 et consultation des soldes arrondis (`/wallets/`).
- [x] **PB-11 à PB-14** : `FinancialConfig` (2,50 %, 100 XAF fixes, 19,25 % taxe, 1 % commission), devis `TransferQuote`, transfert P2P atomique (`transaction.atomic()`) et validations complètes (`/transfers/`).

## Installation et lancement

```bash
git clone [https://github.com/DJENU237/ewallet.git](https://github.com/DJENU237/ewallet.git)
cd ewallet
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
