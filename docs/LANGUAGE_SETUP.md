# Language Infrastructure Setup - WhisperAsia.io

## Overview

The language infrastructure for **Malay, Thai, and Vietnamese** has been fully implemented in the codebase. This document explains the setup and verification process.

---

## What's Implemented

### Backend
- **Models**: `SupportedLanguage`, `UserSubscription`, `UsageLog` in [video_processor/models.py](backend/subtitle_generator/video_processor/models.py)
- **Migration**: `0006_subscription_usage_languages.py` — Creates tables and seeds 8 languages
- **API**: `GET /api/v1/languages/` endpoint in [api/v1/views.py](backend/subtitle_generator/api/v1/views.py)
- **Validation**: Language validation in [VideoUploadSerializer](backend/subtitle_generator/api/v1/serializers.py)
- **Tracking**: Usage logging for all processed videos with language code

### Frontend
- **Dynamic Language Fetching**: [VideoUploader.tsx](frontend/components/VideoUploader.tsx) fetches from API at runtime
- **Fallback**: Hardcoded list (Malay, Thai, Vietnamese included) if API fails
- **Language Dropdown**: Updated to show all active languages from backend

### Supported Languages (Seeded)
1. English (en)
2. Hindi (hi)
3. Tamil (ta)
4. Telugu (te)
5. Spanish (es)
6. **Malay (ms)** ✓
7. **Thai (th)** ✓
8. **Vietnamese (vi)** ✓

---

## Setup Instructions

### Step 1: Install Backend Dependencies

Navigate to the backend directory and install requirements:

```bash
cd backend
pip install -r requirements.txt
```

**Note**: If you encounter version conflicts (e.g., `ctranslate2` doesn't support Python 3.13), use Python 3.11 or earlier:
```bash
# Check Python version
python --version  # Should be 3.11.x or earlier

# Install in virtual environment
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### Step 2: Run Django Migrations

From the `backend/subtitle_generator` directory:

```bash
cd backend/subtitle_generator
python manage.py migrate
```

**Expected Output**:
```
Operations to perform:
  Apply all migrations: admin, auth, content_types, sessions, video_processor, ...
Running migrations:
  Applying video_processor.0006_subscription_usage_languages... OK
```

### Step 3: Verify Language Seeding

Check that languages were seeded correctly:

```bash
python manage.py shell
```

In the Python shell:
```python
from video_processor.models import SupportedLanguage
languages = SupportedLanguage.objects.values_list('code', 'name', 'is_active')
for code, name, active in languages.order_by('sort_order'):
    print(f"  {code}: {name} (active={active})")
```

**Expected Output**:
```
  en: English (active=True)
  hi: Hindi (active=True)
  ta: Tamil (active=True)
  te: Telugu (active=True)
  es: Spanish (active=True)
  ms: Malay (active=True)
  hi: Thai (active=True)
  vi: Vietnamese (active=True)
```

Exit the shell: `exit()`

### Step 4: Verify API Endpoint

With the Django server running (`python manage.py runserver`):

```bash
curl http://localhost:8002/api/v1/languages/
```

**Expected Output** (JSON array):
```json
[
  {"code": "en", "name": "English", "supports_transcription": true, "supports_alignment": true},
  {"code": "hi", "name": "Hindi", "supports_transcription": true, "supports_alignment": true},
  ...
  {"code": "ms", "name": "Malay", "supports_transcription": true, "supports_alignment": true},
  {"code": "th", "name": "Thai", "supports_transcription": true, "supports_alignment": true},
  {"code": "vi", "name": "Vietnamese", "supports_transcription": true, "supports_alignment": true}
]
```

### Step 5: Test Frontend Integration

1. Start the frontend dev server:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

2. Navigate to the upload page: `http://localhost:3000/upload`

3. **Verify the language dropdown** includes:
   - Auto detect
   - English
   - Hindi
   - Tamil
   - Telugu
   - Spanish
   - **Malay**
   - **Thai**
   - **Vietnamese**

4. Select each language and observe the dropdown updates smoothly.

### Step 6: End-to-End Test

1. **Register/Login** at `http://localhost:3000/signup`
2. **Upload a test video** and select one of the target languages (Malay, Thai, or Vietnamese)
3. Check **Django admin** (`http://localhost:8002/admin`) → Video Processor → Usage Logs
   - Verify the language code is recorded correctly
   - Check that UserSubscription defaults to "free" plan

---

## Database Schema

### SupportedLanguage Table
```
id (BigAutoField) PRIMARY KEY
code (CharField) UNIQUE, db_index
name (CharField)
whisper_code (CharField) - Whisper model language code
is_active (BooleanField) - Toggles language availability
supports_transcription (BooleanField)
supports_alignment (BooleanField)
sort_order (PositiveSmallIntegerField) - Display order
created_at (DateTimeField) - auto_now_add
updated_at (DateTimeField) - auto_now
```

### UserSubscription Table
```
id (BigAutoField) PRIMARY KEY
user_id (ForeignKey) UNIQUE → User
plan (CharField) - free | pro | enterprise (default: free)
status (CharField) - active | trialing | past_due | canceled | expired (default: active)
monthly_processing_seconds (PositiveIntegerField) - default: 1800 (30 min)
max_video_duration_seconds (PositiveIntegerField) - default: 30 (free tier)
monthly_video_limit (PositiveIntegerField) - default: 10
current_period_start (DateTimeField) NULL
current_period_end (DateTimeField) NULL
provider_subscription_id (CharField) - Stripe subscription ID
created_at (DateTimeField) - auto_now_add
updated_at (DateTimeField) - auto_now
```

### UsageLog Table
```
id (BigAutoField) PRIMARY KEY
user_id (ForeignKey) → User
subscription_id (ForeignKey) → UserSubscription
video_id (ForeignKey) → Video
language_id (ForeignKey) → SupportedLanguage
language_code (CharField) - denormalized for faster queries
action (CharField) - upload | processing_started | processing_completed | processing_failed (db_index)
quantity (PositiveIntegerField) - default: 1
processing_seconds (PositiveIntegerField) - duration of video processed
metadata (JSONField) - custom tracking data
created_at (DateTimeField) - auto_now_add (db_index)
```

---

## API Endpoints

### List Supported Languages
```
GET /api/v1/languages/

Response:
[
  {
    "code": "ms",
    "name": "Malay",
    "supports_transcription": true,
    "supports_alignment": true
  },
  ...
]
```

### Get User Subscription
```
GET /api/v1/subscriptions/current/ [PLANNED]

Response:
{
  "plan": "free",
  "status": "active",
  "monthly_processing_seconds": 1800,
  "max_video_duration_seconds": 30,
  "remaining_seconds_this_month": 1200
}
```

### Track Usage (auto-logged on upload)
```
POST /api/v1/videos/upload/

Automatically creates UsageLog entry:
{
  "action": "upload",
  "language_code": "th",
  "video_id": "uuid...",
  "processing_seconds": 0 (filled on completion)
}
```

---

## Adding a New Language

To add a new language (e.g., Khmer):

### Method 1: Django Admin
1. Go to `http://localhost:8002/admin/video_processor/supportedlanguage/add/`
2. Fill in:
   - **Code**: `km` (ISO 639-1 code)
   - **Name**: `Khmer`
   - **Whisper Code**: `km` (match Whisper model language code)
   - **Is Active**: ✓ checked
   - **Supports Transcription**: ✓ checked
   - **Supports Alignment**: ✓ checked
   - **Sort Order**: `90`
3. Save

### Method 2: Django Shell
```bash
python manage.py shell
```

```python
from video_processor.models import SupportedLanguage

SupportedLanguage.objects.create(
    code='km',
    name='Khmer',
    whisper_code='km',
    is_active=True,
    supports_transcription=True,
    supports_alignment=True,
    sort_order=90
)
```

### Method 3: Django Migration
Create a new migration:
```bash
python manage.py makemigrations --name add_khmer_language video_processor --empty
```

Edit the migration file:
```python
def seed_khmer(apps, schema_editor):
    SupportedLanguage = apps.get_model("video_processor", "SupportedLanguage")
    SupportedLanguage.objects.create(
        code='km',
        name='Khmer',
        whisper_code='km',
        is_active=True,
        supports_transcription=True,
        supports_alignment=True,
        sort_order=90
    )

class Migration(migrations.Migration):
    dependencies = [...] 
    operations = [
        migrations.RunPython(seed_khmer, migrations.RunPython.noop),
    ]
```

Run:
```bash
python manage.py migrate
```

---

## Whisper Model Language Codes

Ensure Whisper/faster-whisper supports your language. Common codes:

| Language | Code | Whisper Support |
|----------|------|-----------------|
| English | en | ✓ |
| Hindi | hi | ✓ |
| Tamil | ta | ✓ |
| Telugu | te | ✓ |
| Malay | ms | ✓ |
| Thai | th | ✓ (medium model+) |
| Vietnamese | vi | ✓ |
| Khmer | km | ✓ (medium model+) |
| Lao | lo | ✓ (medium model+) |
| Burmese | my | ✓ (medium model+) |

For Thai, Vietnamese, Khmer, Lao, Burmese: Use Whisper **medium** model or larger (not tiny/base).

---

## Troubleshooting

### Languages not appearing in dropdown
1. Check API endpoint: `curl http://localhost:8002/api/v1/languages/`
2. Verify `is_active=True` for all languages in admin
3. Clear browser cache (Ctrl+F5)
4. Check browser console for API errors

### Migration fails: "Duplicate key value violates unique constraint"
- Language code already exists. Check:
  ```bash
  python manage.py shell
  from video_processor.models import SupportedLanguage
  SupportedLanguage.objects.filter(code='ms').delete()  # Remove duplicate
  python manage.py migrate --fake-initial 0006
  python manage.py migrate  # Re-run
  ```

### "No module named 'django'"
- Virtual environment not activated
- Requirements not installed
```bash
pip install -r requirements.txt
```

### Whisper doesn't support language
- Check Whisper version: `pip show openai-whisper`
- Upgrade: `pip install --upgrade openai-whisper faster-whisper`
- Verify model size supports language (use medium or larger for Asian languages)

---

## Next Steps

✅ **Phase 1 Complete**: Language infrastructure is ready  
📋 **Phase 2**: Subscription system with Stripe integration  
📋 **Phase 3**: Mobile-responsive frontend redesign  
📋 **Phase 4**: Logo design and branding  

For Malay, Thai, Vietnamese — you can now:
- Upload videos in these languages
- Track usage per language
- Add tier-based processing limits
- Implement subscription-based access
