# E-Wallet Multi-Devises (ICT201)

Prototype pédagogique de portefeuille numérique multi-devises (**XAF, USD, EUR**) développé avec **Python / Django / SQLite** dans le cadre du TP ICT201 (Université de Yaoundé I).

> Prototype exclusivement pédagogique : aucune vraie banque, carte bancaire ou Mobile Money.

## Fonctionnalités livrées (3 Sprints)

### Sprint 1 — Socle & Authentification
- [x] **PB-01** : Projet Django, SQLite, `requirements.txt`, 6 applications (`users`, `wallets`, `exchange`, `transfers`, `payments`, `reports`) et Git/GitHub.
- [x] **PB-02** : Modèle `UserProfile` relié au `User` Django (`full_name`, `role`, `status`).
- [x] **PB-03** : Inscription, connexion et déconnexion sécurisées (hachage PBKDF2 + CSRF).
- [x] **PB-04** : Contrôle d'accès par rôle, blocage et suspension/réactivation des comptes `SUSPENDED`.

### Sprint 2 — Devises, Portefeuilles & Transferts P2P
- [x] **PB-05 / PB-09** : Devises actives (`XAF` 0 déc., `USD` 2 déc., `EUR` 2 déc.) et taux historisés `ExchangeRate` (`rate > 0`).
- [x] **PB-10** : Moteur de conversion en `decimal.Decimal` (taux direct/inverse, `ROUND_HALF_UP`).
- [x] **PB-06 / PB-07 / PB-08** : `Wallet` avec `UniqueConstraint(user, currency)`, `CheckConstraint(balance >= 0)`, création auto des 3 portefeuilles à 0 et consultation (`/wallets/`).
- [x] **PB-11 à PB-14** : `FinancialConfig` (2,50 %, 100 XAF fixes, 19,25 % taxe, 1 % commission), devis `TransferQuote`, transfert P2P atomique (`transaction.atomic()`) et validations complètes (`/transfers/`).

### Sprint 3 — Paiements commerçants, Rapports & Finitions
- [x] **PB-15 / PB-16** : Paiement commerçant (`role == MERCHANT` et `ACTIVE`) avec commission commerçant de **1 %** déduite du net reçu (`/payments/`).
- [x] **PB-17 / PB-18** : Historique filtrable (envoyées, reçues, P2P, paiements commerçant) et totaux frais/taxes/commissions (`/reports/`).
- [x] **PB-19 / PB-20** : Tableau de bord par rôle, messages d'erreurs formulaires en français, commande `seed_demo` et tests automatisés.

## Installation et lancement

```bash
git clone [https://github.com/DJENU237/ewallet.git](https://github.com/DJENU237/ewallet.git)
cd ewallet
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
