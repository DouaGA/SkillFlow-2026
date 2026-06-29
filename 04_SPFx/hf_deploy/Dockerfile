FROM python:3.9
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH
WORKDIR $HOME/app
COPY --chown=user . .
RUN pip install --no-cache-dir fastapi uvicorn chromadb sentence-transformers
EXPOSE 7860
CMD ["python", "app.py"]
