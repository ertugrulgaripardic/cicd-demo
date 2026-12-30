FROM python:3.12-slim

# The build passes the commit SHA, so /version shows exactly what is running.
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION \
    PYTHONUNBUFFERED=1 \
    PORT=8080

# Run as a normal user, not root
RUN useradd --create-home --uid 10001 appuser
WORKDIR /srv
COPY app ./app
USER appuser

EXPOSE 8080
CMD ["python", "-m", "app.app"]
