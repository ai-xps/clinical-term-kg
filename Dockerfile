FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY ontology ./ontology
COPY data ./data
COPY schemas ./schemas

RUN pip install --no-cache-dir -e .

EXPOSE 8000
CMD ["uvicorn", "ctkg.api:app", "--host", "0.0.0.0", "--port", "8000"]
