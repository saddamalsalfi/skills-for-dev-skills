FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY server.py LICENSE ./
COPY skills/skills-for-dev-skills/ ./skills/skills-for-dev-skills/
USER 10001:10001
ENTRYPOINT ["python", "/app/server.py"]
CMD ["--transport", "stdio"]
