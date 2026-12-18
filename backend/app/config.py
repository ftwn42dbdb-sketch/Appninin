"""Réglages de l'appli, lus dans les variables d'environnement."""
import os
from pathlib import Path

# Dossier où sont rangées la base et les images (un volume Docker plus tard)
DATA_DIR = Path(os.getenv("DATA_DIR", "/data"))

# Fichier de la base SQLite
DB_PATH = DATA_DIR / "videotheque.db"
