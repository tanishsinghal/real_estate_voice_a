from google import genai

client = genai.Client(api_key="AIzaSyC3r2Fn0n4tJg_rmBHOge9Gl2LvHMPaVoA")

models = client.models.list()

for m in models:
    print(m.name)