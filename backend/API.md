# API Documentation

## Base URL
```
http://localhost:8000
```

## Endpoints

### 1. Health Check

**GET** `/health`

Check if the API is running and the AI pipeline is initialized.

**Response:**
```json
{
  "status": "healthy",
  "pipeline_initialized": true
}
```

---

### 2. Root Info

**GET** `/`

Get API information and available endpoints.

**Response:**
```json
{
  "message": "Photo Personalizer API",
  "status": "running",
  "endpoints": {
    "personalize": "/api/personalize",
    "health": "/health"
  }
}
```

---

### 3. Personalize Image

**POST** `/api/personalize`

Personalize an illustration with a child's photo.

**Request:**

Content-Type: `multipart/form-data`

**Form Fields:**
- `child_photo` (file, required): Image file containing child's face
  - Formats: JPG, JPEG, PNG, WEBP
  - Max size: 10MB
  - Must contain visible face

- `illustration` (file, required): Illustration to personalize
  - Formats: JPG, JPEG, PNG, WEBP
  - Max size: 10MB

**Success Response:**

Status Code: `200 OK`

Content-Type: `image/png`

Returns the personalized image as a binary file.

**Error Responses:**

- `400 Bad Request`: Invalid file format or missing files
```json
{
  "detail": "Invalid child photo format. Allowed: ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']"
}
```

- `500 Internal Server Error`: Processing failed
```json
{
  "detail": "No face detected in the child photo"
}
```

---

## Example Usage

### cURL

```bash
curl -X POST http://localhost:8000/api/personalize \
  -F "child_photo=@/path/to/child_photo.jpg" \
  -F "illustration=@/path/to/illustration.png" \
  --output personalized_result.png
```

### Python

```python
import requests

url = "http://localhost:8000/api/personalize"

files = {
    'child_photo': open('child_photo.jpg', 'rb'),
    'illustration': open('illustration.png', 'rb')
}

response = requests.post(url, files=files)

if response.status_code == 200:
    with open('result.png', 'wb') as f:
        f.write(response.content)
    print("Success! Saved to result.png")
else:
    print(f"Error: {response.json()}")
```

### JavaScript/Fetch

```javascript
const formData = new FormData();
formData.append('child_photo', childPhotoFile);
formData.append('illustration', illustrationFile);

const response = await fetch('http://localhost:8000/api/personalize', {
  method: 'POST',
  body: formData
});

if (response.ok) {
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  // Use the URL to display or download the image
} else {
  const error = await response.json();
  console.error('Error:', error.detail);
}
```

---

## Processing Pipeline

1. **Upload Validation**: Files are validated for format and size
2. **Face Detection**: MediaPipe detects face in child photo
3. **Face Extraction**: Face is cropped with padding
4. **AI Processing**: 
   - Advanced: SDXL + ControlNet (if GPU available)
   - Fallback: Basic cartoon blend (CPU)
5. **Output Generation**: Result saved and returned

---

## Rate Limits

Currently no rate limits in development mode. For production:
- Recommended: 10 requests per minute per IP
- Maximum file size: 10MB per file
- Maximum concurrent requests: 5

---

## Error Codes

| Code | Meaning | Common Causes |
|------|---------|---------------|
| 400 | Bad Request | Invalid file format, missing files |
| 422 | Unprocessable Entity | Malformed request |
| 500 | Internal Server Error | Face not detected, processing failure |
| 503 | Service Unavailable | Model loading failure |

---

## Performance Tips

1. **Optimize Images**: Resize to 512-1024px before upload
2. **Use GPU**: Set `DEVICE=cuda` for faster processing
3. **Clear Photos**: Use well-lit, front-facing photos
4. **Simple Illustrations**: Better results with clear subjects

---

## WebSocket Support (Future)

Coming soon: Real-time progress updates via WebSocket

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/personalize');
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Progress:', data.progress);
};
```
