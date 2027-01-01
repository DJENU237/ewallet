# E-Wallet Multi-Devises (ICT201)

Prototype pédagogique de portefeuille numérique multi-devises (**XAF, USD, EUR**) développé avec **Python / Django / SQLite** dans le cadre du TP **ICT201 — Introduction au Génie Logiciel** (Université de Yaoundé I, Pr. Kimbi Xaveria).

> Ce projet est un **prototype strictement pédagogique** : aucune vraie banque, carte bancaire, Mobile Money ou transaction réelle n'est connectée.

## 1. Instructions d'installation et de lancement

```bash
git clone https://github.com/DJENU237/ewallet.git
cd ewallet
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

- Application web : `http://127.0.0.1:8000/`
- Back-office Django Admin : `http://127.0.0.1:8000/admin/`
- Espace Admin métier : `http://127.0.0.1:8000/users/admin-space/`

## 2. Hypothèses retenues

- **Cadre simulé** : tous les soldes, dépôts, conversions et paiements sont simulés dans SQLite.
- **Authentification** : utilisation du modèle `User` intégré de Django associé à `UserProfile` (`full_name`, `role` : `CUSTOMER` / `MERCHANT` / `ADMIN`, `status` : `ACTIVE` / `SUSPENDED`), mots de passe hachés (PBKDF2) et protection CSRF.
- **Devises et précision** : `XAF` (0 décimale), `USD` (2 décimales), `EUR` (2 décimales). Tous les calculs financiers utilisent **`decimal.Decimal`** (aucun `float`) avec arrondi **`ROUND_HALF_UP`**.
- **Taux de change initiaux** (`python manage.py seed_demo`) :
  - `1 USD = 600 XAF`
  - `1 EUR = 655 XAF`
  - Résolution du taux actif le plus récent (`effective_at <= now`) en paire directe (multiplication) ou inverse (division exacte). L'historique est conservé.
- **Règles financières configurables (`FinancialConfig`)** :
  - Frais proportionnels : **2,50 %** du montant envoyé
  - Frais fixes : **100 XAF** (convertis dans la devise source si différente de `XAF`)
  - Taxe pédagogique : **19,25 %** du total des frais (hypothèse académique configurable)
  - Commission commerçant : **1,00 %** du montant converti (calculée séparément et **déduite du crédit net du commerçant**, uniquement pour les paiements commerçants)
- **Intégrité financière** :
  - Unicité `(user, currency)` par portefeuille (`UniqueConstraint`).
  - Solde négatif interdit en base (`CheckConstraint(balance >= 0)`).
  - Transferts et paiements exécutés dans `transaction.atomic()` avec verrouillage `select_for_update()`.

## 3. Utilisateurs exemples (comptes de test)

La commande `seed_demo` initialise les devises, les taux et `FinancialConfig`. Pour tester facilement l'application, vous pouvez créer ces **4 comptes exemples** (via `/users/register/` ou dans le shell Django ci-dessous — mots de passe purement pédagogiques) :

| Username | Rôle | Statut | Solde initial conseillé | Usage |
|---|---|---|---|---|
| `admin` | `ADMIN` (superuser) | `ACTIVE` | — | Gérer taux, `FinancialConfig`, crédits et suspensions |
| `alice` | `CUSTOMER` | `ACTIVE` | `20 000 XAF` | Client qui effectue transferts P2P et paiements |
| `bob` | `CUSTOMER` | `ACTIVE` | `0 XAF` | Destinataire P2P (doit être refusé en paiement commerçant) |
| `boutique` | `MERCHANT` | `ACTIVE` | `0 USD` | Commerçant recevant un paiement avec commission 1 % |

Commande rapide pour créer `alice`, `bob` et `boutique` et créditer `alice` :

```bash
python manage.py shell -c "
from decimal import Decimal
from exchange.models import Currency
from users.models import UserProfile
from users.services import create_user_with_profile
from wallets.models import Wallet
from wallets.services import credit

xaf = Currency.objects.get(code='XAF')
for uname, email, name, role in [
    ('alice', 'alice@test.cm', 'Alice Client', UserProfile.Role.CUSTOMER),
    ('bob', 'bob@test.cm', 'Bob Client', UserProfile.Role.CUSTOMER),
    ('boutique', 'boutique@test.cm', 'Boutique Demo', UserProfile.Role.MERCHANT),
]:
    if not UserProfile.objects.filter(user__username=uname).exists():
        user, _ = create_user_with_profile(
            username=uname, email=email, password='Password123!', full_name=name, role=role
        )
        if uname == 'alice':
            credit(Wallet.objects.get(user=user, currency=xaf), Decimal('20000'))
print('Utilisateurs exemples prets !')
"
```

## 4. Scénarios de test

### Tests automatisés (33 tests)

```bash
python manage.py check
python manage.py test
```

Couvre : `users` (inscription, blocage compte suspendu, permissions admin), `exchange` (devises actives, taux direct/inverse, rejet `float`, `ROUND_HALF_UP`), `wallets` (création auto de 3 portefeuilles, unicité, solde non négatif), `transfers` (exemple officiel TP, atomicité, rollback), `payments` (commission 1 %, rejet non-commerçant) et `reports` (filtres et totaux).

### Scénarios manuels 

1. **Inscription et création auto des portefeuilles (`PB-02`, `PB-06`)**  
   Inscrire un utilisateur sur `/users/register/`, puis ouvrir `/wallets/` → 3 portefeuilles (`XAF`, `USD`, `EUR`) apparaissent à `0`.
2. **Exemple officiel TP — Transfert P2P (`PB-10`, `PB-12`, `PB-13`)**  
   Se connecter avec `alice` (`20 000 XAF`), aller sur `/transfers/`, saisir `bob`, `10000`, `XAF → USD` :
   - Prévisualiser le devis : **16,67 USD** convertis, frais **250 + 100 = 350 XAF**, taxe **67 XAF**, débit total **10 417 XAF**.
   - Confirmer → `alice` passe à **`9 583 XAF`**, `bob` reçoit **`16,67 USD`**.
3. **Paiement commerçant avec commission 1 % (`PB-15`, `PB-16`)**  
   Recréditer `alice` à `20 000 XAF` dans `/admin/`, aller sur `/payments/`, choisir `boutique`, `10000`, `XAF → USD` :
   - Débit client : **10 417 XAF**
   - Commission commerçant (1 %) : **0,17 USD**
   - Net crédité à `boutique` : **16,50 USD**
4. **Validations et rejets (`PB-04`, `PB-14`)**  
   - Tenter un auto-transfert (`alice → alice`), un montant `<= 0` ou supérieur au solde → refus avec message clair en français et aucun débit.
   - Avec `alice`, tenter d'ouvrir `/users/admin-space/` → accès refusé et redirection.
   - Depuis `/users/admin-space/` en `admin`, cliquer sur **Suspendre** pour `bob`, puis tenter de se reconnecter avec `bob` → connexion bloquée.
5. **Historique et rapports (`PB-17`, `PB-18`)**  
   Ouvrir `/reports/` → filtrer par *Transferts P2P* vs *Paiements commerçant* et vérifier les totaux de frais, taxes et commissions.

## 5. Organisation du dépôt

- `users/` : profils, authentification, permissions par rôle et espace admin.
- `exchange/` : devises (`XAF`, `USD`, `EUR`), taux historisés, moteur de conversion `Decimal` et commande `seed_demo`.
- `wallets/` : portefeuilles multi-devises, contraintes d'intégrité, signaux et consultation.
- `transfers/` : `FinancialConfig`, devis `TransferQuote` et transferts P2P atomiques.
- `payments/` : paiements commerçants et calcul séparé de la commission 1 %.
- `reports/` : historique filtrable et agrégations frais/taxes/commissions.
