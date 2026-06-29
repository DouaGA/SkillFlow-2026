FROM python:3.9

# Créer un utilisateur non-root pour la sécurité HF
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH

WORKDIR $HOME/app

# Copier les fichiers
COPY --chown=user . .

# Installer les dépendances
RUN pip install --no-cache-dir fastapi uvicorn chromadb sentence-transformers

# Exposer le port par défaut de HF Spaces
EXPOSE 7860

# Lancer l'application
CMD ["python", "app.py"]
