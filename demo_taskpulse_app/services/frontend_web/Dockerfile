FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir fastapi uvicorn
COPY app.py /app/app.py
ENV BACKEND_API_URL=http://taskpulse-backend:5102
EXPOSE 5101
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "5101"]
