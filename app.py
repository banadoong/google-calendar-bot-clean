from flask import Flask, request, jsonify
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import os

app = Flask(__name__)
SCOPES = ['https://www.googleapis.com/auth/calendar']

def get_service():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('calendar', 'v3', credentials=creds)

@app.route('/add_event', methods=['POST'])
def add_event():
    data = request.get_json()

    summary = data.get('summary')
    start = data.get('start')
    end = data.get('end')
    location = data.get('location', '')
    description = data.get('description', '')

    service = get_service()
    event = {
        'summary': summary,
        'location': location,
        'description': description,
        'start': {'dateTime': start, 'timeZone': 'Asia/Seoul'},
        'end': {'dateTime': end, 'timeZone': 'Asia/Seoul'}
    }

    created = service.events().insert(calendarId='primary', body=event).execute()

    return jsonify({
        "message": f"✅ '{summary}' 일정이 등록되었습니다.",
        "link": created.get('htmlLink')
    })

@app.route('/')
def index():
    return "🚀 Google Calendar Webhook is running."

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
