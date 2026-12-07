FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir fastapi uvicorn
COPY app.py /app/app.py
ENV DB_SERVICE_URL=http://taskpulse-db:5103
EXPOSE 5102
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "5102"]
