import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Header, HTTPException
from crew import build_crew

app = FastAPI(title="Triage Escalation Crew")


def notify_staff_if_emergency(result_text: str, patient_message: str) -> None:
    if "immediate_callback" not in result_text:
        return

    webhook_url = os.environ.get("EMERGENCY_NOTIFY_WEBHOOK_URL")
    webhook_token = os.environ.get("EMERGENCY_NOTIFY_TOKEN")
    if not webhook_url or not webhook_token:
        print("WARNING: emergency detected but notification env vars are not set")
        return

    try:
        requests.post(
            webhook_url,
            headers={"Authorization": f"Bearer {webhook_token}"},
            json={"patient_message": patient_message, "reasoning": result_text},
            timeout=15,
        )
    except requests.RequestException as e:
        print(f"WARNING: failed to send staff notification: {e}")


@app.post("/triage")
def run_triage(payload: dict, authorization: str = Header(default="")):
    expected = f"Bearer {os.environ.get('TRIAGE_SERVICE_TOKEN', '')}"
    if not authorization or authorization != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")

    patient_message = payload.get("patient_message")
    if not patient_message:
        raise HTTPException(status_code=400, detail="patient_message is required")

    crew = build_crew()
    result = crew.kickoff(inputs={"patient_message": patient_message})
    result_text = str(result)

    notify_staff_if_emergency(result_text, patient_message)

    return {"result": result_text}


if __name__ == "__main__":
    message = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else input("patient_message > ")
    crew = build_crew()
    result = crew.kickoff(inputs={"patient_message": message})
    result_text = str(result)
    notify_staff_if_emergency(result_text, message)
    print(result_text)