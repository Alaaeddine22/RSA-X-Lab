FROM python:3.12.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /lab
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt \
    && useradd --uid 10001 --create-home sandbox \
    && install -d -o sandbox -g sandbox -m 0700 /lab/runtime
ENV RSA_X_LAB_STORAGE_DIR=/lab/runtime \
    XDG_CACHE_HOME=/tmp/rsa-x-lab-cache \
    MPLCONFIGDIR=/tmp/rsa-x-lab-mpl
COPY src/ src/
COPY app/ app/
COPY streamlit_app.py .
COPY .streamlit/ .streamlit/
COPY data/results/ data/results/
COPY data/test_vectors/rsa.json data/test_vectors/rsa.json
USER 10001
EXPOSE 8501
HEALTHCHECK --interval=10s --timeout=3s --start-period=30s --retries=6 \
    CMD python -c "from urllib.request import urlopen; urlopen('http://127.0.0.1:8501/_stcore/health', timeout=2).close()"
CMD ["python", "-m", "streamlit", "run", "streamlit_app.py", "--server.address=0.0.0.0"]
