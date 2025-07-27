from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.poller import poll_queue, start_polling
from supabase import create_client
import json, boto3, uuid, os
from dotenv import load_dotenv
import threading
from pydantic import BaseModel

load_dotenv()

app = FastAPI(title="Robot Training Job Manager API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://training-job-manager.vercel.app/"],  # your frontend URL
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

class SubmitJobRequest(BaseModel):
    function: str
    params: dict

@app.post("/submit-job")
def submit_job(req: SubmitJobRequest):
    print("Got job")
    params = req.params
    name = params.get("name")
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
            "name": name,
            "details": json.dumps(params),
            "function": req.function
        }).execute()
    except Exception as e:
        raise HTTPException(500, f"Supabase error: {str(e)}")
    
    try:
        poll_queue()
    except Exception as e:
        print(f"Error starting poll queue: {str(e)}")

    return {"message": "Job Queued", "job_id": job_id}
    
@app.get("/jobs")
def get_jobs():
    try:
        res = supabase.table("job_status").select("*").execute()
        print(res.data)
        return res.data
    except Exception as e:
        raise HTTPException(500, f"Supabase error: {str(e)}")
    

@app.post("/delete-job")
def delete_job(payload: dict):
    job_id = payload.get("job_id")
    if not job_id or not isinstance(job_id, str):
        raise HTTPException(400, "Missing or invalid 'job_id' field")
    try:
        supabase.table("job_status").delete().eq("id", job_id).execute()
        return {"message": "Job deleted successfully"}
    except Exception as e:
        raise HTTPException(500, f"Supabase error: {str(e)}")
    
threading.Thread(target=poll_queue, daemon=True).start()
