FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py model.py analysis.py results.py model.json example.csv ./
COPY data/demo.csv.gz data/comparison.csv.gz data/
COPY Эксперимент/periods.csv Эксперимент/
COPY .streamlit/config.toml .streamlit/
USER 10001
ENV HOME=/tmp
EXPOSE 8501
HEALTHCHECK --interval=15s --timeout=5s --start-period=20s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3)"
CMD ["python", "-m", "streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
