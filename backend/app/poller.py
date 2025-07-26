from fastapi import FastAPI, HTTPException
from app.modal_functions import app, train_model
from supabase import create_client
import json, boto3, uuid, os
from dotenv import load_dotenv
import time

load_dotenv()


sqs = boto3.client("sqs", region_name="us-east-2")
QUEUE_URL = "https://sqs.us-east-2.amazonaws.com/515517371404/training-job-queue"
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
MAX_CONCURRENCY = 2

assert SUPABASE_URL, "SUPABASE_URL is not set in env"
assert SUPABASE_KEY, "SUPABASE_KEY is not set in env"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
running_jobs = set()

def poll_queue():
    print("Polling SQS queue...")
    global running_jobs

    if len(running_jobs) >= MAX_CONCURRENCY:
        return

    messages = sqs.receive_message(QueueUrl=QUEUE_URL, MaxNumberOfMessages=1)

    for msg in messages.get("Messages", []):
        print(msg)
        job_id = json.loads(msg["Body"])["id"]

        res = supabase.table("job_status").select("*").eq("id", job_id).single().execute()
        if not res.data:
            sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=msg["ReceiptHandle"])
            continue

        running_jobs.add(job_id)
        run_job(job_id)
        sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=msg["ReceiptHandle"])

def run_job(job_id: str):
    job_data = supabase.table("job_status").select("*").eq("id", job_id).single().execute().data
    with app.run():
        train_model.remote(job_data)

def start_polling():
    while True:
        poll_queue()
        time.sleep(5)