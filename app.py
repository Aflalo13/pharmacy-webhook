from flask import Flask, request, jsonify
from google.oauth2 import service_account
from google.auth.transport.requests import Request
import requests
import json
import os

app = Flask(__name__)

# Service Account JSON – נשמר ב-Environment Variable ב-Render
SERVICE_ACCOUNT_JSON = os.environ.get("SERVICE_ACCOUNT_JSON")
credentials = service_account.Credentials.from_service_account_info(
    json.loads(SERVICE_ACCOUNT_JSON),
    scopes=["https://www.googleapis.com/auth/datastore"]
)

def get_access_token():
    request_obj = Request()
    credentials.refresh(request_obj)
    return credentials.token

@app.route('/addPreparation', methods=['POST'])
def add_preparation():
    try:
        data = request.get_json()
        batch_number = data['batch_number']
        prep_name = data['prep_name']
        prep_code = data['prep_code']
        pharmacist_name = data['pharmacist_name']
        created_at = data.get('created_at')

        access_token = get_access_token()

        url = f"https://firestore.googleapis.com/v1/projects/pharmacy-preparation/databases/(default)/documents/preparations?documentId={batch_number}"

        payload = {
            "fields": {
                "prep_name": {"stringValue": prep_name},
                "prep_code": {"stringValue": prep_code},
                "pharmacist_name": {"stringValue": pharmacist_name},
                "created_at": {"timestampValue": created_at}
            }
        }

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        response = requests.post(url, headers=headers, json=payload)
        return (response.text, response.status_code)

    except Exception as e:
        return jsonify({"error": str(e)}), 400
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))  # Render נותן PORT
    app.run(host='0.0.0.0', port=port)
