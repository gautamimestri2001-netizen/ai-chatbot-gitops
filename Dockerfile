FROM python:3.12-alpine
WORKDIR /app
COPY app.py .
USER 1000
EXPOSE 8000
CMD ["python", "app.py"]
