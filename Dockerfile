FROM python:3.12-alpine
LABEL org.opencontainers.image.source=https://github.com/gautamimestri2001-netizen/ai-chatbot-gitops
WORKDIR /app
COPY app.py .
USER 1000
EXPOSE 8000
CMD ["python", "app.py"]
