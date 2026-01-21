# Test Docker MySQL

Projet de test pour MySQL avec Docker et pytest.

## Lancement rapide

```bash
docker-compose up --build tests
```

## Configuration

- Port: 3308
- Database: artichaut
- User: artichaut_user / artichaut_password

## Commandes utiles

```bash
# Arrêter
docker-compose down -v

# Logs
docker-compose logs -f mysql

# Rebuild après modif
docker-compose build tests
```
