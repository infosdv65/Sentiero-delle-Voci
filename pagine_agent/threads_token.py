"""Rinnovo del token Threads (dura 60 giorni) e aggiornamento del secret GitHub.

Uso (workflow threads-token, una volta a settimana):
  THREADS_TOKEN=... GH_SECRETS_TOKEN=... GITHUB_REPOSITORY=utente/repo \
  python -m pagine_agent.threads_token --secret THREADS_TOKEN_SDV

GH_SECRETS_TOKEN: token GitHub fine-grained del proprietario del repo con il
permesso «Secrets: read and write» su questo repo.
"""
import argparse
import base64
import json
import os
import sys
import urllib.parse
import urllib.request

REFRESH_URL = "https://graph.threads.net/refresh_access_token"


def refresh(token, opener=urllib.request.urlopen):
    query = urllib.parse.urlencode({"grant_type": "th_refresh_token", "access_token": token})
    with opener(f"{REFRESH_URL}?{query}", timeout=60) as response:
        data = json.loads(response.read().decode("utf-8"))
    if not data.get("access_token"):
        raise RuntimeError(f"Rinnovo Threads senza token: {data}")
    return data["access_token"], int(data.get("expires_in", 0))


def _github(method, url, token, body=None):
    request = urllib.request.Request(
        url, method=method, data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(request, timeout=60) as response:
        text = response.read().decode("utf-8")
        return json.loads(text) if text else {}


def store_secret(repo, name, value, gh_token):
    from nacl import encoding, public

    key = _github("GET", f"https://api.github.com/repos/{repo}/actions/secrets/public-key", gh_token)
    sealed = public.SealedBox(public.PublicKey(key["key"].encode(), encoding.Base64Encoder()))
    encrypted = base64.b64encode(sealed.encrypt(value.encode())).decode()
    _github("PUT", f"https://api.github.com/repos/{repo}/actions/secrets/{name}", gh_token,
            {"encrypted_value": encrypted, "key_id": key["key_id"]})


def main(argv=None):
    parser = argparse.ArgumentParser(prog="pagine_agent.threads_token")
    parser.add_argument("--secret", required=True, help="nome del secret, es. THREADS_TOKEN_SDV")
    args = parser.parse_args(argv)
    token = os.environ.get("THREADS_TOKEN", "")
    if not token:
        print("Nessun token Threads configurato: niente da rinnovare")
        return 0
    new_token, expires = refresh(token)
    store_secret(os.environ["GITHUB_REPOSITORY"], args.secret, new_token, os.environ["GH_SECRETS_TOKEN"])
    print(f"Token Threads rinnovato: scade tra {expires // 86400} giorni")
    return 0


if __name__ == "__main__":
    sys.exit(main())
