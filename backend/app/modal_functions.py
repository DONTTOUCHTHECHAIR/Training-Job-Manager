import boto3, modal, json, time, os
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

QUEUE_URL = "https://sqs.us-east-2.amazonaws.com/515517371404/training-job-queue"
SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_KEY"]

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

sqs = boto3.client("sqs", region_name="us-east-2")
app = modal.App("job-processor")

image = modal.Image.debian_slim().pip_install(
    "boto3",
    "supabase",
    "python-dotenv"
)

@app.function(
    image=image,
    secrets=[modal.Secret.from_name("s-m-secrets")]
)
def train_model(payload):
    job_id = payload["id"]
    supabase.table("job_status").update({
        "status": "Training",
        "progress": 1
    }).eq("id", job_id).execute()

    last_update = 0
    for i in range(1, 101):
        time.sleep(1) #temporary simulation of training
        
        # Limit update frequency to at most once every 5 seconds
        now = time.time()
        if now - last_update >= 5 or i == 100:
            supabase.table("job_status").update({
                "progress": i
            }).eq("id", job_id).execute()
            last_update = now

    supabase.table("job_status").update({
        "status": "Completed",
        "progress": 100
    }).eq("id", job_id).execute()

