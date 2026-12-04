FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY approval_agent ./approval_agent
ENV P2_STATE_DIR=/data
VOLUME ["/data"]
EXPOSE 8000
CMD ["uvicorn", "approval_agent.app:app", "--host", "0.0.0.0", "--port", "8000"]
