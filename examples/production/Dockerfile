FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir ultraf-api
EXPOSE 8000
CMD ["python", "main.py"]
