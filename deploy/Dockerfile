FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HOME=/home/vitaliza
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && useradd --create-home vitaliza
WORKDIR /srv
COPY requirements-app.txt .
RUN pip install --no-cache-dir -r requirements-app.txt
COPY app/ app/
COPY dados/processados/ouro/app/ dados/processados/ouro/app/
USER vitaliza
CMD ["sh","-c","case \"$VITALIZA_SERVICE\" in web) exec python -m streamlit run app/app.py --server.headless true --server.address 0.0.0.0 --server.port \"$PORT\" --browser.gatherUsageStats false ;; api) exec python -m uvicorn app.api:api --host 0.0.0.0 --port \"$PORT\" --no-access-log ;; *) exit 1 ;; esac"]
