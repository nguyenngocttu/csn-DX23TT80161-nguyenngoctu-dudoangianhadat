FROM python:3.12-slim

WORKDIR /app

# Cài gcc để biên dịch lõi thuật toán C (libgd_core.so) trong container Linux
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev \
    && rm -rf /var/lib/apt/lists/*

COPY setup/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY scr/ /app/scr/

# Biên dịch lõi C cho Linux và đảm bảo có dữ liệu nhà đất Trà Vinh
RUN python /app/scr/src/c_core/build_c.py
RUN python /app/scr/data/generate_dataset.py

EXPOSE 8501

CMD ["streamlit", "run", "/app/scr/app.py", "--server.address=0.0.0.0", "--server.port=8501"]
