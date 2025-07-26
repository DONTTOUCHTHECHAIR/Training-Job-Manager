from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.poller import start_polling
from supabase import create_client
import json, boto3, uuid, os
from dotenv import load_dotenv
import threading

load_dotenv()

app = FastAPI(title="Robot Training Job Manager API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3006"],  # your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sqs = boto3.client("sqs", region_name="us-east-2")
QUEUE_URL = "https://sqs.us-east-2.amazonaws.com/515517371404/training-job-queue"
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
MAX_CONCURRENCY = 2

assert SUPABASE_URL, "SUPABASE_URL is not set in env"
assert SUPABASE_KEY, "SUPABASE_KEY is not set in env"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
running_jobs = set()

@app.post("/submit-job")
def submit_job(payload: dict):
    name = payload.get("name")
    if not name or not isinstance(name, str):
        raise HTTPException(400, "Missing or invalid 'name' field")

    job_id = str(uuid.uuid4())

    try:
        sqs.send_message(QueueUrl=QUEUE_URL, MessageBody=json.dumps({"id": job_id}))
    except Exception as e:
        raise HTTPException(500, f"SQS error: {str(e)}")

    try:
        supabase.table("job_status").insert({
            "id": job_id,
            "status": "Queued",
            "name": name
        }).execute()
    except Exception as e:
        raise HTTPException(500, f"Supabase error: {str(e)}")

    return {"message": "Job Queued", "job_id": job_id}

@app.get("/job-status/{job_id}")
def get_job_status(job_id: str):
    try:
        res = supabase.table("job_status").select("*").eq("id", job_id).single().execute()
        return res.data
    except Exception as e:
        raise HTTPException(500, f"Supabase error: {str(e)}")

threading.Thread(target=start_polling, daemon=True).start()