FROM python:3.10-slim
WORKDIR /app
COPY index.py .
RUN pip install boto3
CMD ["python", "index.py"]
