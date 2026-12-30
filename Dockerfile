FROM python:3.12-slim
WORKDIR /srv/markmigo
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home portal
COPY app/ app/
COPY data/ data/
COPY migrations/ migrations/
RUN mkdir -p /srv/markmigo/student-data && chown -R portal:portal /srv/markmigo/student-data
USER portal
ENV PYTHONDONTWRITEBYTECODE=1
EXPOSE 8090
CMD ["uvicorn","asgi:create_app","--factory","--app-dir","app","--host","0.0.0.0","--port","8090","--no-proxy-headers"]
