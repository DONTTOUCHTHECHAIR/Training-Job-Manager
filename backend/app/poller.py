from supabase import create_client
import json, boto3, uuid, os
from dotenv import load_dotenv
import time
from pathlib import Path
from app.policy_network import train_model, app
import modal
import time

load_dotenv()

sqs = boto3.client("sqs", region_name="us-east-2")
QUEUE_URL = "https://sqs.us-east-2.amazonaws.com/515517371404/training-job-queue"
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
MAX_CONCURRENCY = 2

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
running_jobs = set()

# Dispatch map from function name to actual Modal function
DISPATCH = {
    "train_model": train_model
}

def load_job_from_json(job_function: str):
    with open("jobs.json") as f:
        jobs = json.load(f)
    for job in jobs:
        if job["function"] == job_function:
            return job
    return None

def poll_queue():
    print("Polling queue")
    global running_jobs

    if len(running_jobs) >= MAX_CONCURRENCY:
        return

    messages = sqs.receive_message(QueueUrl=QUEUE_URL, MaxNumberOfMessages=1)

    for msg in messages.get("Messages", []):
        job_id = json.loads(msg["Body"])["id"]
        #get job function from supabase function
        res = supabase.table("job_status").select("function").eq("id", job_id).execute()
        if not res.data:
            print(f"No job found in Supabase for ID {job_id}")
            sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=msg["ReceiptHandle"])
            return

        job_function = res.data[0]["function"]

        job_data = load_job_from_json(job_function)
        if not job_data:
            print(f"Job {job_id} not found in jobs.json")
            sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=msg["ReceiptHandle"])
            return

        running_jobs.add(job_id)
        run_job(job_id, job_data)
        sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=msg["ReceiptHandle"])

def run_job(job_id, job_data: dict):
    print("Running job")
    fn_name = job_data["function"]
    fn = DISPATCH.get(fn_name)
    if fn:
        with app.run():
            fn.remote(job_id)
        print(f"Finished job {job_id}")
    else:
        print(f"Unknown function: {fn_name}")

    running_jobs.discard(job_id)


def start_polling():
    time.sleep(10)
    while True:
        poll_queue()
        time.sleep(120)