# Image de l'application Streamlit, séparée de celle d'Airflow
FROM python:3.12-slim

WORKDIR /app

# Les dépendances d'abord : cette couche reste en cache quand seul le code change
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY *.py ./

# L'application ne tourne pas en root
RUN useradd --create-home appuser
USER appuser

EXPOSE 8501

CMD ["streamlit", "run", "streamlit_app.py", \
     "--server.address=0.0.0.0", "--server.port=8501", \
     "--server.headless=true", "--browser.gatherUsageStats=false"]
