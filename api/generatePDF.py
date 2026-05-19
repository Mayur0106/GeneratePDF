from http.server import BaseHTTPRequestHandler
from weasyprint import HTML
from pypdf import PdfReader
from io import BytesIO
from datetime import datetime
import json

class handler(BaseHTTPRequestHandler):

    def do_POST(self):
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)

            body = json.loads(post_data)
            html_content = body.get("html", "")

            if not html_content:
                raise Exception("HTML content is required")

            # Generate PDF in memory
            pdf_bytes = HTML(
                string=html_content
            ).write_pdf()

            # Read PDF metadata
            pdf_stream = BytesIO(pdf_bytes)
            reader = PdfReader(pdf_stream)

            metadata = reader.metadata

            response = {
                "success": True,
                "pageCount": len(reader.pages),
                "title": metadata.title if metadata and metadata.title else "",
                "author": metadata.author if metadata and metadata.author else "",
                "subject": metadata.subject if metadata and metadata.subject else "",
                "creator": metadata.creator if metadata and metadata.creator else "",
                "producer": metadata.producer if metadata and metadata.producer else "",
                "pdfSizeKB": round(len(pdf_bytes) / 1024,2),
                "generatedAt": datetime.now().isoformat()
            }

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()

            self.wfile.write(
                json.dumps(response).encode()
            )

        except Exception as e:

            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()

            self.wfile.write(
                json.dumps({
                    "success": False,
                    "error": str(e)
                }).encode()
            )