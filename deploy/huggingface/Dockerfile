FROM python:3.12-slim

RUN useradd -m -u 1000 user
WORKDIR /home/user/app

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY --chown=user:user . .
USER user
ENV HOME=/home/user \
    PYTHONUNBUFFERED=1

EXPOSE 7860
CMD ["streamlit", "run", "Dashboard_2_0.py", "--server.address=0.0.0.0", "--server.port=7860", "--server.headless=true"]
