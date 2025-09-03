# Moves matching Gmail messages to Trash. Start with DRY_RUN = True to preview

from __future__ import annotations
import os
from typing import List, Optional               #Type hints for clarity

# Google auth/client librabries to talk to Gmail
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.auth.transport.requests import Request #Needed to refresh expired tokens

# Scope defines what your app can do. "gmail.modify" lets you read and change message state (apply labels, trash, etc.)
SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]

# --------- EDIT THESE TWO CONSTANTS FOR YOUR USE CASE ---------

# Gmail search query. Start conservative. Examples:
#   'subject:("promo" OR "newsletter") older_than:30d -is:starred -label:important'
#   '"win a prize" OR "extended warranty"'
# QUERY = 'subject:("promo" OR "delivery") older_than:30d'

QUERY = 'from:("LinkedIn" OR "Vessel") older_than:30d'

DRY_RUN = False        # True = only count/print matches. False = actually move matched messages to Trash.
MAX_PER_PAGE = 500    # Gmail list API page size (max 500). We’ll loop pages to get everything.

def get_service():
    """
    Auth flow:
        - If token.json exists and is valid: reuse it
        - If token expired and refresh token exists: refresh it
        - Else: run local browser OAuth, then save token.json
    Returns an authenticated Gmail API service client
    """

    creds = None

    #Check if credentials exists, are valid, if not it regenerates it
    if os.path.exists("token.json"):            # Reuse previous credentials if present
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    
    if not creds or not creds.valid:            # If no creds or they're invalid
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else: 
            # First-time run: Open a browser to let you log in and grant scopes
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)       # Spins up a local server for 0Auth callback

        # Persist credentials so you don't need to log in next time
        with open("token.json", "w") as token:
            token.write(creds.to_json())
        
    # Build the Gmail API cleint using the authenticated creds
    return build("gmail", "v1", credentials=creds)

        
def search_messages(service, query: str) -> List[str]:
    """
    Fetch all message IDs that match the Gmail search query.
    Paginates until there are no more results.
    """
    user_id = "me" # this is the authenticated user
    msg_ids: List[str] = []
    page_token: Optional[str] = None

    while True:
        # Call Gmail API: users.messages().list to find message IDs by query
        resp = service.users().messages().list(userId = user_id, q = query, maxResults = MAX_PER_PAGE, pageToken = page_token).execute()
        
        # Extract message IDs from this page (if any)
        ids = [m["id"] for m in resp.get("messages", [])]
        msg_ids.extend(ids)

        # If there's a next page, loop again; otherwise break
        page_token = resp.get("nextPageToken")
        if not page_token:
            break

    return msg_ids

def get_message_metadata(service, msg_id: str):
    """
    Fetch subject and from fields for a given message ID
    """
    message = service.users().messages().get(userId="me", id=msg_id, format="metadata", metadataHeaders=["Subject", "From", "To", "Date"]).execute()
    headers = message["payload"]["headers"]

    # print("Headers: ", headers[:10])
    subject = next((h["value"] for h in headers if h["name"] == "Subject"), "(no subject)")
    sender = next((h["value"] for h in headers if h["name"] == "From"), "(no sender)")
    recipient = next((h["value"] for h in headers if h["name"] == "To"), "(no recipient)")
    date = next((h["value"] for h in headers if h["name"] == "Date"), "(no date)")

    return subject, sender, recipient, date


def trash_messages(service, ids: List[str]):
    """
    Move each message to Trash. (Gmail auto-deletes Trash after 30 days)
    NOTE: This is not permanent delete, it is reversible until auto-delete
    """
    user_id = "me"
    
    for i, mid in enumerate(ids, 1):
        service.users().messages().trash(userId=user_id, id=mid).execute()
        if i % 100 == 0: # Progress log every 100 messages
            print(f"Trashed {i}/{len(ids)} messages...")


def main():
    try:
        # Authenticate and build Gmail client
        service = get_service()

        # Find matching message IDs
        ids = search_messages(service, QUERY)

        # Log the query used
        print(f"Query: {QUERY}")

        #Log match count
        print(f"Matched messages: {len(ids)}")

        for mid in ids[:10]: # limit to first 10 for testing
            subject, sender, recipient, date = get_message_metadata(service, mid)
            print(f"ID: {mid}\n From: {sender}\n To: {recipient}\n Date: {date}\n Subject: {subject}\n")

        if DRY_RUN:
            # Safety first-just report. Edit QUERY until this count looks right
            print("DRY_RUN = True -> No changes made. Review the query first")

        else:
            # If there are matches, move them to trash
            if ids:
                trash_messages(service, ids)
                print("Done. Messages moved to Trash")
            else:
                print("No messages to trash")

    except HttpError as e:
        # Handle API errors
        print(f"Gmail API error: {e}")

if __name__ == "__main__":
    main() # Entrypoint: run the workflow