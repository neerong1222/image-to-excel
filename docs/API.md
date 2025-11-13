# API Documentation

Complete REST API reference for Image to Excel/Word Converter.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, no authentication required (local development). Production deployment should add JWT or OAuth2.

## Endpoints

### 1. Health Check

**GET** `/`

Check if API is running.

**Response:**
```json
{
  "status": "ok",
  "message": "Image to Excel/Word Converter API",
  "version": "1.0.0"
}
```

**Status**: 200 OK

---

### 2. Upload and Process Image

**POST** `/api/upload`

Upload an image and extract text/tables.

**Request:**
- Content-Type: `multipart/form-data`
- Parameter: `file` (File)

**Response:**
```json
{
  "file_id": "550e8400-e29b-41d4-a716-446655440000",
  "text": "Extracted text from image...",
  "tables": [
    {
      "x": 50,
      "y": 100,
      "width": 300,
      "height": 200
    }
  ],
  "image_dimensions": {
    "width": 800,
    "height": 600
  },
  "processing_time": 2.35,
  "confidence": 0.85
}
```

**Status**: 200 OK

**Errors**:
- 400: Invalid file type
- 413: File too large (>50MB)
- 429: Rate limit exceeded

**Example (curl):**
```bash
curl -X POST \
  -F "file=@photo.jpg" \
  http://localhost:8000/api/upload
```

**Example (JavaScript):**
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const response = await fetch('/api/upload', {
  method: 'POST',
  body: formData
});
const result = await response.json();
```

---

### 3. Extract Table Data

**POST** `/api/extract-table`

Extract specific table from image.

**Request Body:**
```json
{
  "file_id": "550e8400-e29b-41d4-a716-446655440000",
  "table_index": 0
}
```

**Response:**
```json
{
  "table_data": [
    ["Name", "Age", "City"],
    ["John", "30", "New York"],
    ["Jane", "28", "Boston"]
  ],
  "rows": 3,
  "columns": 3
}
```

**Status**: 200 OK

**Errors**:
- 404: File not found
- 400: Invalid table index

---

### 4. Export to Excel/Word

**POST** `/api/export`

Export extracted data to Excel or Word format.

**Request Body:**
```json
{
  "format": "excel",
  "data": {
    "text": "Extracted text content...",
    "tables": [
      [
        ["Header 1", "Header 2"],
        ["Value 1", "Value 2"]
      ]
    ]
  },
  "filename": "my_document"
}
```

**Parameters:**
- `format` (string): `"excel"` or `"word"`
- `data` (object):
  - `text` (string): Text content to export
  - `tables` (array): Array of table data (each row is an array of cells)
- `filename` (string): Output filename (without extension)

**Response:**
- File download (binary)
- Content-Type: `application/octet-stream`
- Filename: `{filename}.xlsx` or `{filename}.docx`

**Status**: 200 OK

**Errors**:
- 400: Invalid format
- 500: Export processing error

**Example (JavaScript):**
```javascript
const response = await fetch('/api/export', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    format: 'excel',
    data: {
      text: extractedText,
      tables: tableData
    },
    filename: 'output'
  })
});

const blob = await response.blob();
const url = window.URL.createObjectURL(blob);
const link = document.createElement('a');
link.href = url;
link.download = 'output.xlsx';
link.click();
```

---

## Request/Response Format

### Headers

**Request:**
```
Content-Type: application/json
```

**Response:**
```
Content-Type: application/json
```

### Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad request (validation error) |
| 404 | Resource not found |
| 413 | Payload too large |
| 429 | Too many requests (rate limited) |
| 500 | Server error |

### Error Response Format

```json
{
  "error": "Human-readable error message"
}
```

---

## Rate Limiting

- **Limit**: 100 requests per hour per IP
- **Header**: Check `X-RateLimit-*` headers (future)
- **Exceeded**: Returns 429 status

---

## File Size Limits

- **Per file**: 50MB maximum
- **Supported formats**: JPG, PNG, GIF, BMP, PDF

---

## Processing Specifications

### OCR Processing
- **Language**: English (configurable)
- **Accuracy**: ~85% on clear images
- **Speed**: 1-3 seconds typical

### Table Detection
- **Accuracy**: ~90% on structured tables
- **Minimum size**: 50×50 pixels
- **Types**: Grid tables, bordered tables

### Export Options

**Excel (.xlsx)**
- Headers formatted with blue background
- Auto-adjusted column widths
- Cell borders applied
- Compatible with Excel 2007+

**Word (.docx)**
- Headings formatted
- Tables with default styling
- Paragraph spacing
- Compatible with Word 2007+

---

## Webhooks (Future)

Future versions may support webhooks for async processing:
- `processing.started`
- `processing.completed`
- `processing.failed`

---

## Rate Limiting Recommendations

For production, consider:
- Redis-based rate limiting for distributed systems
- API key authentication
- Tier-based rate limits (free/pro/enterprise)
- Per-user quotas

---

## CORS Configuration

Currently configured for localhost development:
```
Allowed Origins:
- http://localhost:3000
- http://localhost:5173
- http://localhost:8000
```

Change in `backend/main.py` for production.

---

## Versioning

API version: `1.0.0`

Future versions may introduce:
- `/v2/api/` endpoints
- Breaking changes will increment major version
- Deprecation notices provided 6 months in advance

---

## SDKs & Clients

### Python Client (future)
```python
from image_to_excel import Client
client = Client(base_url='http://localhost:8000')
result = client.upload_image('photo.jpg')
```

### JavaScript/TypeScript (future)
```javascript
import { ImageToExcel } from 'image-to-excel-js';
const client = new ImageToExcel({ baseUrl: 'http://localhost:8000' });
const result = await client.uploadImage(file);
```

---

## Support

For API questions or issues:
- Check this documentation
- Review [README.md](../README.md)
- Open an issue on GitHub
- Check [QUICKSTART.md](QUICKSTART.md)

---

**Last Updated**: November 2025  
**API Version**: 1.0.0
