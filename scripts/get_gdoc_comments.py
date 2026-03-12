#!/usr/bin/env python3

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request


API_URL = "https://www.googleapis.com/drive/v3/files/{file_id}/comments"
FIELDS = (
    "nextPageToken,"
    "comments(id,createdTime,modifiedTime,resolved,quotedFileContent/value,"
    "author(displayName,emailAddress),content,"
    "replies(id,createdTime,modifiedTime,author(displayName,emailAddress),content))"
)


def build_request(file_id, access_token, page_token=None):
    query = {"fields": FIELDS, "pageSize": "100"}
    if page_token:
        query["pageToken"] = page_token
    encoded_query = urllib.parse.urlencode(query)
    url = f"{API_URL.format(file_id=file_id)}?{encoded_query}"

    request = urllib.request.Request(url)
    request.add_header("Authorization", f"Bearer {access_token}")
    return request


def fetch_comments(file_id, access_token):
    comments = []
    page_token = None

    while True:
        request = build_request(file_id, access_token, page_token)
        with urllib.request.urlopen(request) as response:
            payload = json.loads(response.read().decode("utf-8"))

        comments.extend(payload.get("comments", []))
        page_token = payload.get("nextPageToken")
        if not page_token:
            return comments


def render_text(comments):
    if not comments:
        print("No comments found.")
        return

    for comment in comments:
        author = comment.get("author", {}).get("displayName", "Unknown")
        created = comment.get("createdTime", "")
        resolved = comment.get("resolved", False)
        content = comment.get("content", "")
        quoted = comment.get("quotedFileContent", {}).get("value", "")
        print(f"[{author}] created={created} resolved={resolved}")
        if quoted:
            print(f"quoted: {quoted}")
        print(content)

        for reply in comment.get("replies", []):
            reply_author = reply.get("author", {}).get("displayName", "Unknown")
            reply_created = reply.get("createdTime", "")
            reply_content = reply.get("content", "")
            print(f"  -> [{reply_author}] created={reply_created}")
            print(f"     {reply_content}")

        print("-" * 40)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Fetch Google Docs comments through the Drive API."
    )
    parser.add_argument("file_id", help="Google Docs file ID")
    parser.add_argument(
        "--access-token",
        default=os.environ.get("GDRIVE_ACCESS_TOKEN"),
        help="OAuth access token. Defaults to GDRIVE_ACCESS_TOKEN.",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    if not args.access_token:
        print(
            "Access token is required. Set GDRIVE_ACCESS_TOKEN or pass --access-token.",
            file=sys.stderr,
        )
        return 1

    try:
        comments = fetch_comments(args.file_id, args.access_token)
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        print(f"HTTP Error: {error.code} - {body}", file=sys.stderr)
        return 1
    except urllib.error.URLError as error:
        print(f"Network Error: {error.reason}", file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps({"comments": comments}, ensure_ascii=False, indent=2))
    else:
        render_text(comments)

    return 0


if __name__ == "__main__":
    sys.exit(main())
