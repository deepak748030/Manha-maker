#!/usr/bin/env python3
"""Upload to YouTube using a locally supplied OAuth authorized-user JSON file.

Usage: python yt_oauth_upload.py VIDEO --title TITLE [--description TEXT]
       [--privacy private|unlisted|public] [--publish-at RFC3339_UTC]
Set YT_TOKEN_FILE to the path of a NEW, securely obtained credential JSON.
"""
import argparse
import os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

EXPECTED_CHANNEL = 'UCYDuHIc45N2r0MnYyvA8cTw'

def main():
    p = argparse.ArgumentParser()
    p.add_argument('video')
    p.add_argument('--title', required=True)
    p.add_argument('--description', default='')
    p.add_argument('--tags', default='')
    p.add_argument('--privacy', choices=['private', 'unlisted', 'public'], default='private')
    p.add_argument('--publish-at', help='Future UTC time, e.g. 2027-01-10T14:30:00Z; video will be private until then')
    p.add_argument('--category', default='24', help='YouTube category ID (default 24: Entertainment)')
    args = p.parse_args()
    token_file = os.environ.get('YT_TOKEN_FILE')
    if not token_file:
        p.error('Set YT_TOKEN_FILE to a securely stored, newly issued OAuth JSON file.')
    creds = Credentials.from_authorized_user_file(token_file)
    if not creds.valid:
        creds.refresh(Request())
    yt = build('youtube', 'v3', credentials=creds, cache_discovery=False)
    channels = yt.channels().list(part='id,snippet', mine=True).execute().get('items', [])
    if not any(c['id'] == EXPECTED_CHANNEL for c in channels):
        raise SystemExit('Authenticated channel does not match ClutchGali. Upload cancelled.')
    body = {'snippet': {'title': args.title, 'description': args.description,
                        'tags': [x.strip() for x in args.tags.split(',') if x.strip()],
                        'categoryId': args.category, 'defaultLanguage': 'hi',
                        'defaultAudioLanguage': 'hi'},
            'status': {'privacyStatus': 'private' if args.publish_at else args.privacy,
                       'selfDeclaredMadeForKids': False}}
    if args.publish_at:
        body['status']['publishAt'] = args.publish_at
    media = MediaFileUpload(args.video, chunksize=1024*1024, resumable=True, mimetype='video/mp4')
    request = yt.videos().insert(part='snippet,status', body=body, media_body=media)
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f'{int(status.progress() * 100)}%', flush=True)
    print('https://youtu.be/' + response['id'])

if __name__ == '__main__':
    main()
