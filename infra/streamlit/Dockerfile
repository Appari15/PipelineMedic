FROM python:3.11-slim

WORKDIR /app

COPY requirements-ui.txt .
RUN pip install --no-cache-dir -r requirements-ui.txt

COPY apps/ui ./apps/ui

CMD ["streamlit", "run", "apps/ui/Home.py", \
     "--server.port=8501", "--server.address=0.0.0.0", \
     "--server.headless=true"]
