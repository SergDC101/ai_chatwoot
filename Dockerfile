FROM python:3.13

RUN mkdir /var/log/gunicorn/
RUN touch /var/log/gunicorn/access.log
RUN touch /var/log/gunicorn/error.log

RUN mkdir /ai_agent_call_center

WORKDIR /ai_chatwoot

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY src src

ENTRYPOINT ["gunicorn", "src.main:app", "--workers", "1", "--worker-class", "uvicorn.workers.UvicornWorker",  "--bind", "0.0.0.0:3002"]


