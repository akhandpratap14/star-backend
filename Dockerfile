FROM python:3.12-slim

RUN apt-get update && apt-get -y upgrade
RUN apt-get install gcc -y

EXPOSE 8001

WORKDIR /src

COPY requirements.txt requirements.txt

RUN pip install -r requirements.txt

COPY . . 

# CMD uvicorn src.main:app --reload
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8001"]