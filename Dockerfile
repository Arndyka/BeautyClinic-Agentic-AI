FROM python:3.12-slim
WORKDIR /app
RUN useradd --create-home --uid 10001 clinic && mkdir -p /app/data && chown clinic:clinic /app/data
COPY --chown=clinic:clinic server.py uipath_adapter.py /app/
COPY --chown=clinic:clinic static/ /app/static/
USER clinic
EXPOSE 8765
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 APP_HOST=0.0.0.0
HEALTHCHECK --interval=20s --timeout=5s --start-period=10s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/health',timeout=3)"
CMD ["python","server.py","--host","0.0.0.0","--port","8765"]
