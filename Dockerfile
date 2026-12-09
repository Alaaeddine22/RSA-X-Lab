FROM python:3.12.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /lab
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt \
    && useradd --uid 10001 --create-home sandbox
COPY src/ src/
COPY app/ app/
COPY .streamlit/ .streamlit/
COPY data/results/ data/results/
COPY data/test_vectors/rsa.json data/test_vectors/rsa.json
USER 10001
EXPOSE 8501
HEALTHCHECK --interval=10s --timeout=3s --start-period=15s \
    CMD python -c "from urllib.request import urlopen; urlopen('http://127.0.0.1:8501/_stcore/health', timeout=2).close()"
CMD ["python", "-m", "streamlit", "run", "app/Home.py", "--server.address=0.0.0.0"]
