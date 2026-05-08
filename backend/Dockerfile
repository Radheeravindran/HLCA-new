# Use Python 3.10 slim image
FROM python:3.10-slim

# Install system dependencies for OCR and NLTK
RUN apt-get update && apt-get install -y \
    build-essential \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all files
COPY . .

# Expose port (HF Spaces uses 7860 by default)
EXPOSE 7860

# Run the app
# Use 0.0.0.0 to listen on all interfaces
CMD ["gunicorn", "--bind", "0.0.0.0:7860", "app:app"]
