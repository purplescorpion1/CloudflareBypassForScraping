import base64
import re
import requests
import html
import binascii
import json
from urllib.parse import urlsplit, urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Cloudflare Bypasser Integration ---
BYPASSER_BASE_URL = "http://localhost:8000"

local = threading.local()

def get_bypasser_session():
    if not hasattr(local, "bypasser_session"):
        local.bypasser_session = requests.Session()
    return local.bypasser_session

class CloudflareBypasserSession:
    """A stateful wrapper class to route requests through the Cloudflare bypasser server."""
    def get(self, url, headers=None, timeout=30, verify=False, allow_redirects=True, **kwargs):
        if headers is None:
            headers = {}

        parsed_url = urlparse(url)
        hostname = parsed_url.netloc

        bypasser_url = urljoin(BYPASSER_BASE_URL, parsed_url.path)
        if parsed_url.query:
            bypasser_url += "?" + parsed_url.query

        bypasser_headers = headers.copy()
        bypasser_headers['x-hostname'] = hostname
        bypasser_headers.pop('Host', None)

        print(f"Bypassing request for: {url}")

        try:
            session = get_bypasser_session()
            response = session.get(
                bypasser_url,
                headers=bypasser_headers,
                timeout=timeout,
                verify=verify,
                allow_redirects=allow_redirects,
                **kwargs
            )
            response.url = url
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            print(f"Bypasser request failed for {url}: {e}")
            raise

# Global instance of our stateful bypasser
bypasser = CloudflareBypasserSession()
# --- End of Integration ---


PLUGIN_DATA = "Wawc9dxf2ivj5lmunpq4hrbsktgyXz01e3Y6o7Z8+/AOEPFQGLIKMCNRJSBTHUDV"

def uncompress(data):
    def_trans = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

    if len(PLUGIN_DATA) != len(def_trans):
        print("Error: PLUGIN_DATA and def_trans must have the same length.")
        return None

    if isinstance(data, str):
        data = data.translate(str.maketrans(PLUGIN_DATA, def_trans))
        data = data.encode()

    try:
        return base64.b64decode(data).decode()
    except (binascii.Error, UnicodeDecodeError):
        print(f"Uncompression Error: Invalid string {data}")
        return None

try:
    daddylive_base = "https://dlhd.dad/"
    daddylive_channels = uncompress("56nPlIC6gxdFyZrEXISGgfW=")

    print(f"Base URL: {daddylive_base}")
    print(f"Channel URL: {daddylive_channels}")
except ValueError as e:
    print(f"Decoding error: {e}")
    raise SystemExit

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/126.0.0.0 Safari/537.36"
)

def get_uri_data(url, timeout=30, headers=None):
    try:
        response = bypasser.get(url, headers=headers, timeout=timeout, allow_redirects=True, verify=False)
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching URL {url}: {e}")
        return None

def get_daddylive_referrer():
    start_url = "https://daddylivestream.com/embed/stream-374.php"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36",
        "Referer": "https://daddylivestream.com/24-7-channels.php"
    }

    try:
        response = bypasser.get(start_url, headers=headers, timeout=120, verify=False)
        page_content = response.text

        iframe_match = re.search(r'<iframe[^>]+src=["\'](.*?)["\']', page_content, re.IGNORECASE)
        if iframe_match:
            iframe_url = iframe_match.group(1)
            if not iframe_url.startswith("http"):
                iframe_url = urljoin(start_url, iframe_url)

            headers["Referer"] = start_url
            iframe_response = bypasser.get(iframe_url, headers=headers, timeout=120, verify=False)
            iframe_content = iframe_response.text

            if "m3u8" in iframe_response.url or "m3u8" in iframe_content.lower():
                return urlsplit(iframe_url).scheme + "://" + urlsplit(iframe_url).netloc + "/"

            m3u8_pattern = re.compile(r'["\'](https?://[^"\']*\.m3u8[^"\']*)["\']')
            m3u8_match = m3u8_pattern.search(iframe_content)
            if m3u8_match:
                m3u8_url = m3u8_match.group(1)
                headers["Referer"] = iframe_url
                m3u8_response = bypasser.get(m3u8_url, headers=headers, timeout=120, verify=False)
                if m3u8_response.status_code == 200:
                    return urlsplit(iframe_url).scheme + "://" + urlsplit(iframe_url).netloc + "/"

            script_matches = re.findall(r'<script[^>]+src=["\'](.*?)["\']', iframe_content, re.IGNORECASE)
            script_matches = [script_url for script_url in script_matches if "jquery" not in script_url.lower()]
            for script_url in script_matches:
                if not script_url.startswith("http"):
                    script_url = urljoin(iframe_url, script_url)
                headers["Referer"] = iframe_url
                script_response = bypasser.get(script_url, headers=headers, timeout=120, verify=False)
                if script_response.status_code == 200 and "m3u8" in script_response.text.lower():
                    m3u8_match = m3u8_pattern.search(script_response.text)
                    if m3u8_match:
                        m3u8_url = m3u8_match.group(1)
                        headers["Referer"] = script_url
                        m3u8_response = bypasser.get(m3u8_url, headers=headers, timeout=120, verify=False)
                        if m3u8_response.status_code == 200:
                            return urlsplit(script_url).scheme + "://" + urlsplit(script_url).netloc + "/"

        script_matches = re.findall(r'<script[^>]+src=["\'](.*?)["\']', page_content, re.IGNORECASE)
        script_matches = [script_url for script_url in script_matches if "jquery" not in script_url.lower()]
        for script_url in script_matches:
            if not script_url.startswith("http"):
                script_url = urljoin(start_url, script_url)
            headers["Referer"] = start_url
            script_response = bypasser.get(script_url, headers=headers, timeout=120, verify=False)
            if script_response.status_code == 200:
                m3u8_match = m3u8_pattern.search(script_response.text)
                if m3u8_match:
                    m3u8_url = m3u8_match.group(1)
                    headers["Referer"] = script_url
                    m3u8_response = bypasser.get(m3u8_url, headers=headers, timeout=120, verify=False)
                    if m3u8_response.status_code == 200:
                        return urlsplit(script_url).scheme + "://" + urlsplit(script_url).netloc + "/"

        print("Could not find m3u8-related referer.")
        return None
    except requests.RequestException as e:
        print(f"Error fetching referer from {start_url}: {e}")
        return None

def fetch_channel_list():
    uri = f"{daddylive_base}{daddylive_channels}"
    print(f"Fetching channel list from: {uri}")
    text = get_uri_data(uri, headers={"User-Agent": DEFAULT_USER_AGENT})
    if not text:
        print("Failed to fetch channel list.")
        return []

    text = text.replace('\n', ' ')
    search_ch = re.compile(
        r'<a class="card"\s+href="([^"]+)"\s+data-title="([^"]+)"[^>]*>.*?<div class="card__title">([^<]+)</div>\s*<div[^>]*>ID:\s*(\d+)</div>'
    )
    match_list = re.findall(search_ch, text)
    channels = []

    for match in match_list:
        url, data_title, name, channel_id = match
        name = html.unescape(name.strip())
        if name.lower().startswith("the "):
            name = name[4:]

        channels.append({
            "id": channel_id,
            "name": name,
            "url": url
        })

    return channels

def fetch_server_key(channel_id):
    lookup_url = f"{daddyliveoriginreferrer}/server_lookup.php?channel_id=premium{channel_id}"
    headers = {"User-Agent": DEFAULT_USER_AGENT}
    try:
        response = bypasser.get(lookup_url, headers=headers, timeout=10, verify=False)
        data = response.json()
        return data.get("server_key")
    except requests.exceptions.ConnectionError as e:
        print(f"Skipping unresolved host or connection error for channel {channel_id}: {e}")
        return None
    except requests.RequestException as e:
        print(f"Skipping channel {channel_id} due to lookup error: {e}")
        return None

def get_stream_extension(page_content):
    if '.m3u8' in page_content:
        return '.m3u8'
    elif '.css' in page_content:
        return '.css'
    return '.m3u8'

def get_server_domain(page_content):
    js_pattern = re.search(r'https?://[^/]*?new\.([^/\'"]+\.[^/\'"]+)', page_content)
    if js_pattern:
        base_domain = js_pattern.group(1)
        print(f"Extracted domain from JS template: {base_domain}")
        return base_domain

    template_pattern = re.search(r'https?://(?:\$\{sk\}new\.|top1\.)([^/\'"]+\.[^/\'"]+)', page_content)
    if template_pattern:
        base_domain = template_pattern.group(1)
        print(f"Extracted domain from stream template: {base_domain}")
        return base_domain

    fallback_pattern = re.search(r'new\.([a-zA-Z0-9-]+\.[a-zA-Z]{2,})', page_content)
    if fallback_pattern:
        base_domain = fallback_pattern.group(1)
        print(f"Fallback extracted domain: {base_domain}")
        return base_domain

    print("Could not extract server domain from JS. Using default.")
    return "newkso.ru"

daddyliveoriginreferrer = get_daddylive_referrer()
if not daddyliveoriginreferrer:
    print("Failed to obtain daddyliveoriginreferrer. Exiting.")
    raise SystemExit

with open("dlreferer.txt", "w", encoding="utf-8") as referer_file:
    referer_file.write(daddyliveoriginreferrer)
print(f"Daddylive Origin/Referrer: {daddyliveoriginreferrer}")

try:
    url = f"{daddyliveoriginreferrer}/premiumtv/daddylivehd.php?id=374"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36",
        "Referer": daddyliveoriginreferrer
    }
    page = bypasser.get(url, headers=headers, timeout=120, verify=False).text
    daddyliveserverlink = get_server_domain(page)
    stream_extension = get_stream_extension(page)
except Exception as e:
    print(f"Error fetching page or extracting server link/extension: {e}")
    daddyliveserverlink = "newkso.ru"
    stream_extension = ".m3u8"

print(f"Daddylive Server: {daddyliveserverlink}")
print(f"Stream Extension: {stream_extension}")

def generate_stream_url(channel_id):
    server_key = fetch_server_key(channel_id)
    if server_key:
        if server_key == 'top1/cdn':
            return f"https://top1.{daddyliveserverlink}/top1/cdn/premium{channel_id}/mono{stream_extension}"
        return f"https://{server_key}new.{daddyliveserverlink}/{server_key}/premium{channel_id}/mono{stream_extension}"
    return None

def generate_m3u(channels):
    m3u = "#EXTM3U\n"
    with ThreadPoolExecutor(max_workers=15) as executor:
        futures = [executor.submit(fetch_channel_stream, channel) for channel in channels]
        for future in as_completed(futures):
            result = future.result()
            if result:
                m3u += result
    return m3u

def fetch_channel_stream(channel):
    channel_id = channel["id"]
    stream_url = generate_stream_url(channel_id)
    if not stream_url:
        return ""

    return (
        f"#EXTINF:-1,{channel['name']}\n"
        f"#EXTVLCOPT:http-referrer={daddyliveoriginreferrer}\n"
        f"#EXTVLCOPT:http-origin={daddyliveoriginreferrer}\n"
        f"#EXTVLCOPT:http-user-agent=Mozilla/5.0 (iPhone; CPU iPhone OS 17_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1\n"
        f"{stream_url}\n"
    )

if __name__ == "__main__":
    print("Fetching channels...")
    channels = fetch_channel_list()

    if not channels:
        print("No channels found.")
    else:
        print(f"Found {len(channels)} channels. Generating M3U...")
        m3u_content = generate_m3u(channels)
        with open("dlproxy.m3u", "w", encoding="utf-8") as m3u_file:
            m3u_file.write(m3u_content)
        print("M3U file generated: dlproxy.m3u")
