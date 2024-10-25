FROM python:3.9-slim-buster

EXPOSE 8000

WORKDIR /python-docker

COPY requirements.txt requirements.txt

RUN pip3 install -r requirements.txt

COPY . .

CMD ["waitress-serve", "--host", "0.0.0.0", "--port", "8000", "app:app"]

