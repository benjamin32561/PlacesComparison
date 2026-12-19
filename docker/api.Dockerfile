# The Places read API. It reads data/ and the docs under /project (the repo root inside the image).
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir fastapi "uvicorn[standard]"

WORKDIR /project/api
COPY api/places_api /project/api/places_api
COPY data /project/data
COPY docs /project/docs
COPY README.md PRODUCT.md DESIGN.md /project/

EXPOSE 8710

CMD ["python", "-m", "uvicorn", "places_api.main:app", "--host", "0.0.0.0", "--port", "8710"]
