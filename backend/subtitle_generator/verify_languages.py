#!/usr/bin/env python
"""
Language Infrastructure Verification Script
Checks if Malay, Thai, Vietnamese languages are properly seeded
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'subtitle_generator.settings')
django.setup()

from video_processor.models import SupportedLanguage, UserSubscription, UsageLog
from django.contrib.auth import get_user_model

User = get_user_model()

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def check_languages():
    print_section("1. LANGUAGE SEEDING")
    
    target_languages = {'ms': 'Malay', 'th': 'Thai', 'vi': 'Vietnamese'}
    all_languages = SupportedLanguage.objects.all().order_by('sort_order')
    
    print(f"Total languages in database: {all_languages.count()}")
    print("\nAll Languages:")
    print("-" * 60)
    
    for lang in all_languages:
        status = "✓ ACTIVE" if lang.is_active else "✗ INACTIVE"
        print(f"  {lang.code.upper():2s} | {lang.name:15s} | {status}")
    
    print("\nTarget Languages Check:")
    print("-" * 60)
    all_found = True
    for code, name in target_languages.items():
        try:
            lang = SupportedLanguage.objects.get(code=code)
            if lang.is_active:
                print(f"  ✓ {name:12s} ({code}) - FOUND and ACTIVE")
            else:
                print(f"  ✗ {name:12s} ({code}) - FOUND but INACTIVE")
                all_found = False
        except SupportedLanguage.DoesNotExist:
            print(f"  ✗ {name:12s} ({code}) - NOT FOUND")
            all_found = False
    
    return all_found

def check_subscriptions():
    print_section("2. USER SUBSCRIPTIONS")
    
    users_with_sub = User.objects.filter(subscription__isnull=False).count()
    users_total = User.objects.count()
    
    print(f"Total users: {users_total}")
    print(f"Users with subscription: {users_with_sub}")
    
    if users_total > 0:
        print("\nSample Subscriptions:")
        print("-" * 60)
        subs = UserSubscription.objects.select_related('user').all()[:5]
        for sub in subs:
            print(f"  User: {sub.user.username:15s} | Plan: {sub.plan:10s} | Status: {sub.status}")
            print(f"    Max video: {sub.max_video_duration_seconds}s | Monthly: {sub.monthly_processing_seconds}s")
    
    return users_with_sub == users_total

def check_usage_logs():
    print_section("3. USAGE LOGS")
    
    total_logs = UsageLog.objects.count()
    print(f"Total usage logs: {total_logs}")
    
    if total_logs > 0:
        print("\nUsage Summary:")
        print("-" * 60)
        logs_by_action = UsageLog.objects.values('action').distinct()
        for entry in logs_by_action:
            action = entry['action']
            count = UsageLog.objects.filter(action=action).count()
            print(f"  {action:25s}: {count:4d} logs")
        
        print("\nUsage by Language:")
        print("-" * 60)
        logs_by_lang = UsageLog.objects.values('language_code').distinct()
        for entry in logs_by_lang:
            lang_code = entry['language_code'] or '(empty)'
            count = UsageLog.objects.filter(language_code=lang_code).count()
            print(f"  {lang_code:10s}: {count:4d} logs")

def check_api_endpoint():
    print_section("4. API ENDPOINT READINESS")
    
    print("Endpoint: GET /api/v1/languages/")
    print("Status: ✓ Ready to test")
    print("\nTo test in browser or curl:")
    print("  curl http://localhost:8002/api/v1/languages/")
    print("\nOr via Python:")
    from api.v1.serializers import SupportedLanguageSerializer
    languages = SupportedLanguage.objects.filter(is_active=True)
    serializer = SupportedLanguageSerializer(languages, many=True)
    print(f"  Sample response ({len(serializer.data)} languages):")
    for lang in serializer.data[:3]:
        print(f"    {lang}")

def main():
    print("\n" + "="*60)
    print("  WhisperAsia.io - Language Infrastructure Verification")
    print("="*60)
    
    try:
        results = {
            'languages': check_languages(),
            'subscriptions': check_subscriptions(),
        }
        
        check_usage_logs()
        check_api_endpoint()
        
        print_section("VERIFICATION SUMMARY")
        
        all_good = all(results.values())
        
        if all_good:
            print("✓ ALL CHECKS PASSED!")
            print("\nNext steps:")
            print("  1. Start Django server: python manage.py runserver")
            print("  2. Start frontend: npm run dev")
            print("  3. Test upload at: http://localhost:3000/upload")
            return 0
        else:
            print("✗ SOME CHECKS FAILED")
            for check, passed in results.items():
                status = "✓" if passed else "✗"
                print(f"  {status} {check}")
            return 1
    
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())
