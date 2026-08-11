FROM python:3.12-slim
WORKDIR /connector
RUN pip install --no-cache-dir httpx==0.28.1 sqlalchemy==2.0.41 psycopg[binary]==3.2.9 oracledb==2.5.1 pymssql==2.3.2
COPY connector.py ./connector.py
CMD ["python", "connector.py"]
