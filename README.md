# Test Docker MySQL

Projet de test pour MySQL avec Docker et pytest.

## Lancement rapide

```bash
# Premier lancement (build + seeding des donnees)
docker-compose up --build

# Lancer les tests
docker-compose run --rm tests
```

## Architecture

Les donnees sont generees automatiquement au demarrage de MySQL via `sql/seed_runner.py`.
Cela permet de relancer les tests plusieurs fois sans re-seeder la base.

## Configuration

- Port: 3308
- Database: artichaut
- User: artichaut_user / artichaut_password

## Commandes utiles

```bash
# Relancer uniquement les tests (sans re-seeding)
docker-compose run --rm tests

# Re-seeder les donnees (rebuild complet)
docker-compose down && docker-compose up --build

# Arreter tous les conteneurs
docker-compose down

# Logs MySQL
docker-compose logs -f mysql

# Rebuild image tests apres modif
docker-compose build tests
```
