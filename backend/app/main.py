from fastapi import FastAPI
from app.modal_functions import start, stub

app = FastAPI(title="Robot Training Job Manager API", version="1.0.0")

@app.get("/")
async def root():
    with stub.run():
        result = start.remote()
    return {"message": result}


