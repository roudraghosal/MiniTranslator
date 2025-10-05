# Use official Python image
FROM python:3.11-slim

WORKDIR /app

# Copy project files
COPY . /app

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 5000

CMD ["python", "translator_app.py", "--mode", "web", "--host", "0.0.0.0", "--port", "5000"]
