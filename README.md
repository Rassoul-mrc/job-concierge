# Job Concierge v1.0

**Automatisez votre recherche d'emploi avec l'IA**

## Installation rapide

```bash
cd "C:\Users\mohar\Desktop\JOB CONCIERGE"
pip install -r requirements.txt
```

## Configuration des variables d'environnement

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="sk-votre-clé-ici"
$env:EMAIL_PASSWORD="xxxx xxxx xxxx xxxx"
```

**Ou créez un fichier `.env`** (et chargez-le manuellement).

## Utilisation

### Mode interactif (recommandé pour commencer)
```bash
python job_concierge.py
```

### Mode automatique (pour automatisation)
```bash
python job_concierge.py --auto
```

### Applications web
```bash
# Admin Dashboard (port 5000)
python admin/admin_app.py

# Chatbot Ramses (port 5001)
python app/chatbot.py

# Site Marketing (port 5002)
python app/website_app.py
```

## Structure des plans

| Plan | Prix | Dossiers/jour | Features |
|------|------|---------------|----------|
| Trial | Gratuit 7j | 3 | CV + Lettre |
| Basic | $149/mois | 5 | CV + Lettre |
| Pro | $249/mois | 10 | + LinkedIn + Résumé hebdo |
| Elite | $399/mois | 15 | + Entrevue + Remerciement |
| VIP | $599/mois | 20 | + Support même jour |

## Flux de travail

1. Inscrivez-vous via le chatbot: `http://localhost:5001`
2. Configurez le transfert d'emails vers `mielconsulting55@gmail.com`
3. Transférez les offres intéressantes
4. Recevez vos dossiers à 19h chaque jour!

## Obtenir un Gmail App Password

1. Activez la validation en 2 étapes sur votre compte Google
2. Allez sur: Account → Security → App Passwords
3. Générez un mot de passe pour "Mail" + "Windows Computer"
4. Utilisez ce mot de passe comme `EMAIL_PASSWORD`
