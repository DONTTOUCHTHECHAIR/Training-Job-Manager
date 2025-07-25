from fastapi import FastAPI

app = FastAPI(title="Robot Training Job Manager API", version="1.0.0")

@app.get("{/}")
async def root():
    return {"message": "Welcome to the Robot Training Job Manager API!"}