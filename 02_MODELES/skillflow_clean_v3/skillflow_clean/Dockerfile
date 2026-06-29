FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip3 install --no-cache-dir -r requirements.txt

# Copier tout le code applicatif
COPY app.py ./
COPY core/ ./core/
COPY data/ ./data/
COPY .streamlit/ ./.streamlit/

# Créer les dossiers nécessaires
RUN mkdir -p models/checkpoint-5 data/formations_json data/uploads_to_sharepoint

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

ENTRYPOINT ["streamlit", "run", "app.py", \
    "--server.port=8501", \
    "--server.address=0.0.0.0", \
    "--server.headless=true", \
    "--server.enableCORS=false", \
    "--server.enableXsrfProtection=false"]
