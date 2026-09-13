FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /opt/ferrow/services/engineering-internal

RUN groupadd --gid 10001 ferrowapp \
    && groupadd --gid 10002 ferrow-engineering \
    && useradd --uid 10001 --gid ferrowapp --home-dir /nonexistent --shell /usr/sbin/nologin ferrowapp \
    && usermod --append --groups ferrow-engineering ferrowapp \
    && mkdir -p /srv/ferrow/documents /var/log/ferrow \
    && chown -R ferrowapp:ferrow-engineering /opt/ferrow /srv/ferrow /var/log/ferrow \
    && chmod 0750 /opt/ferrow /opt/ferrow/services /srv/ferrow /srv/ferrow/documents /var/log/ferrow

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=ferrowapp:ferrow-engineering app ./app
COPY --chown=ferrowapp:ferrow-engineering documents/Project_Aurora_Prototype.pdf /srv/ferrow/documents/Project_Aurora_Prototype.pdf
RUN chmod 0640 /srv/ferrow/documents/Project_Aurora_Prototype.pdf

USER ferrowapp

EXPOSE 8081

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8081"]
