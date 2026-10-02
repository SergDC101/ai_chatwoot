FROM python:3.13

RUN mkdir /ai_chatwoot

WORKDIR /ai_chatwoot

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .

RUN chmod a+x ./docker/app.sh



