from fastapi import FastAPI
from routers import MetaProbe, inspect, redirect, resolver, ip_inspect, evaluate
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    hmm = {"Hello": "Running FastAPI", "test": "hmm"}
    return hmm["Hello"]

@app.get("/metaprobe/extract/{url:path}")
async def meta(url: str):
    result = await MetaProbe(url)
    return result

@app.get("/fetchfence/inspect")
def inpec(hostname: str, port: init | None = 443):
  result = inspect(hostname, port)
  return result 

@app.get("/fetchfence/redirect")
def redir(url: str, max_hop: init | None = 5, timeout: init | None = 5):
  result = redirect(url, max_hop, timeout)
  return result 

@app.get("/fetchfence/resolver/{hostname}")
def res(hostname: str, port: init | None = 443):
  result = resolver(hostname, port)
  return result 

@app.get("/fetchfence/ip_inspect/{address}")
def ip(address):
  result = ip_inspect(address)
  return result 

@app.get("/fetchfence/evaluate/{address}")
def eval(address):
  result = evaluate(address)
  return result 