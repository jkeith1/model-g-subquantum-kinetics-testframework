FROM python:3.11-slim

WORKDIR /app

# Install dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy simulation code
COPY model_g_sim.py .
COPY requirements.txt .

# Install Python packages
RUN pip install --no-cache-dir -r requirements.txt

# Create results directory
RUN mkdir -p /app/results

# Default command
ENTRYPOINT ["python", "model_g_sim.py"]
CMD ["--steps", "20000", "--output", "/app/results"]
