FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY odoo-api-server.py .

# Expose port
EXPOSE 5000

# Run the application
CMD ["python", "odoo-api-server.py"]
