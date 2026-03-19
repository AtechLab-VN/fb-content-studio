from google import genai
import os

client = genai.Client(api_key="AIzaSyA8XDb54lyYYqSVB44_Hl1PbVD5ychw1lo")

for m in client.models.list():
    print(m.name)