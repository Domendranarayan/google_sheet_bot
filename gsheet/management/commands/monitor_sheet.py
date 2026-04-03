import time
import logging
from django.core.management.base import BaseCommand
from django.conf import settings

from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent.parent

from twilio.rest import Client
from gsheet.models import ProcessedRow

logging.basicConfig(level=logging.INFO)

class Command(BaseCommand):
    help = "Monitors Google Sheet and sends WhatsApp messages."

    def handle(self, *args, **kwargs):
        SHEET_ID = settings.SHEET_ID
        RANGE = 'Sheet1!A2:B'

        creds = Credentials.from_service_account_file(
            BASE_DIR/'sheet-bot-491801-2761341cfce0.json',
            scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"]
        )

        service = build('sheets', 'v4', credentials=creds)
        sheet = service.spreadsheets()

        twilio_client = Client(
            settings.TWILIO_SID,
            settings.TWILIO_AUTH
        )

        self.stdout.write(self.style.SUCCESS("Started monitoring Google Sheet..."))

        while True:
            try:
                result = sheet.values().get(
                    spreadsheetId=SHEET_ID,
                    range=RANGE
                ).execute()

                rows = result.get('values', [])

                for i, row in enumerate(rows, start=2):  # row 2 onwards
                    name = row[0].strip() if len(row) > 0 else ""
                    mobile = row[1].strip() if len(row) > 1 else ""

                    if not name or not mobile:
                        continue

                    # Skip if already processed
                    if ProcessedRow.objects.filter(row_number=i).exists():
                        continue

                    # Send WhatsApp message
                    message = f"Hello {name}, our sales team will contact you shortly."

                    twilio_client.messages.create(
                        from_=settings.TWILIO_WHATSAPP,
                        body=message,
                        to=f"whatsapp:{mobile}"
                    )

                    # Mark row as processed
                    ProcessedRow.objects.create(
                        row_number=i,
                        name=name,
                        mobile=mobile
                    )

                    logging.info(f"Processed row {i} - Sent to {mobile}")

            except Exception as e:
                logging.error(f"Error: {e}")

            time.sleep(10)  # Poll every 10 seconds