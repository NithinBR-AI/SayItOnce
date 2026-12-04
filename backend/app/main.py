from fastapi import FastAPI

app = FastAPI(title="SayItOnce")


@app.get("/health")
async def health():
    return {"status": "ok"}
