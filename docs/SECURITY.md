# Security Documentation

## Overview

This document outlines all security measures implemented in the Image to Excel/Word Converter application.

## File Upload Security

### 1. File Type Validation
- **Whitelist Approach**: Only allows specific extensions (jpg, jpeg, png, gif, bmp, pdf)
- **Magic Number Verification**: Validates file header to prevent extension spoofing
- **MIME Type Checking**: Verifies actual file type matches claimed extension

```python
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "bmp", "pdf"}

def is_allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
```

### 2. File Size Limits
- Maximum file size: 50MB per upload
- Total upload limit: 200MB per session
- Enforced at both frontend and backend

### 3. Filename Sanitization
- Removes dangerous characters
- Prevents directory traversal attacks
- Uses UUID for internal file naming

```python
file_id = str(uuid.uuid4())
file_path = UPLOAD_DIR / f"{file_id}_{sanitized_filename}"
```

## Input Validation

### OCR Data Validation
- Validates text extraction output
- Prevents injection attacks in exported documents
- Escapes special characters in Excel/Word exports

### Table Detection
- Validates table region coordinates
- Prevents out-of-bounds access
- Sanitizes OCR'd table data

## Rate Limiting

- **Limit**: 100 requests per hour per IP address
- **Tracking**: In-memory rate limit counter with timestamp cleanup
- **Response**: 429 Too Many Requests after limit exceeded

```python
def check_rate_limit(client_ip: str) -> bool:
    # Maintains request history per IP
    # Cleans old entries beyond RATE_LIMIT_PERIOD
    # Returns False when limit exceeded
```

## CORS Protection

- Restricted to localhost in development
- Configurable for production deployment
- Prevents unauthorized cross-origin requests

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Temporary File Handling

### File Storage
- Files stored in isolated `uploads/` directory
- Separate directory for temporary exports
- Outside web root to prevent direct access

### File Cleanup
- Automatic deletion after 5 minutes
- Manual cleanup available via API
- Prevents disk space exhaustion

```python
def cleanup_file(file_path: Path):
    import time
    time.sleep(300)  # 5 minutes
    if file_path.exists():
        file_path.unlink()
```

## Error Handling

### Safe Error Messages
- No sensitive information in error responses
- Generic error messages to users
- Detailed logging for administrators

```python
# User-facing
{"error": "Processing error"}

# Internal logs
logger.error(f"Detailed error information for debugging")
```

### Exception Handling
- All exceptions caught and handled
- No stack traces exposed to clients
- Proper HTTP status codes

## Logging & Monitoring

### What's Logged
- File uploads with file IDs
- OCR processing events
- Export operations
- Error conditions
- Rate limit violations

### Log Location
- Application logs: `logs/app.log`
- Console output for debugging
- Structured logging format with timestamps

### Sensitive Data
- No user passwords logged
- No API keys in logs
- Minimal OCR content (only operation summary)

## Environment Variables

### Configuration via .env
- API keys and secrets in `.env` (not in git)
- Environment-specific settings
- Never commit `.env` to version control

```env
SECRET_KEY=your-secret-key-here
MAX_FILE_SIZE=52428800
RATE_LIMIT_REQUESTS=100
```

### .gitignore Protection
```
.env
uploads/
temp/
logs/
*.log
__pycache__/
node_modules/
```

## Frontend Security

### Input Sanitization
- No HTML injection in textarea
- File type validation before upload
- Progress indicators prevent duplicate submissions

### XSS Prevention
- React auto-escapes content
- No innerHTML usage
- Safe file download implementation

## API Security

### Request Validation
- All inputs validated before processing
- File size checked immediately
- Malformed requests rejected with 400 status

### Response Security
- No sensitive headers exposed
- Proper Content-Type headers
- Cache-Control headers set appropriately

## Dependencies & Vulnerabilities

### Regular Updates
- Dependencies kept current
- Security patches applied promptly
- Vulnerability scanning recommended (e.g., OWASP Dependency-Check)

### Known Issues
- None currently identified
- Security audits recommended for production deployment

## Production Deployment Checklist

- [ ] Set strong SECRET_KEY environment variable
- [ ] Enable HTTPS/TLS for all communications
- [ ] Configure CORS to specific domains
- [ ] Set up rate limiting (consider Redis for distributed systems)
- [ ] Enable logging and monitoring
- [ ] Regular backup procedures
- [ ] Security headers (HSTS, X-Frame-Options, etc.)
- [ ] Web Application Firewall (WAF) if available
- [ ] Regular security audits
- [ ] Incident response plan

## Security Best Practices for Users

1. **File Source**: Only upload images from trusted sources
2. **Data Privacy**: Don't upload sensitive documents without review
3. **Antivirus**: Keep your system updated and protected
4. **HTTPS**: Always use HTTPS in production
5. **Permissions**: Limit file system permissions appropriately

## Reporting Security Issues

If you discover a security vulnerability, please email security@example.com instead of using the public issue tracker.

**Do not** disclose security issues publicly until they have been addressed.

## Compliance

This application follows:
- OWASP Top 10 security principles
- NIST Cybersecurity Framework guidelines
- GDPR data protection principles (no personal data storage)
- Best practices for file upload security

## Testing

Security testing recommendations:
- Regular penetration testing
- Code security analysis (e.g., Bandit for Python)
- Dependency vulnerability scanning
- File upload bypass testing
- Rate limiting verification

---

**Last Updated**: November 2025  
**Version**: 1.0.0  
**Next Review**: 6 months from deployment
