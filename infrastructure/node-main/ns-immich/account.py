"""Ensure an Immich storage label before first upload via a local port-forward."""

import getpass
import http.client
import json
import re
import sys
import uuid
import warnings


def ensure(request, email, label, create, prompt):
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,39}", label) or not re.fullmatch(r"[^@\s]+@[^@\s]+", email):
        raise ValueError("Check email and label format.")

    def lookup():
        users = request("GET", "/admin/users?withDeleted=true")
        matches = [u for u in users if u["email"].casefold() == email.casefold()]
        if len(matches) > 1:
            raise ValueError("Ambiguous account.")
        user = matches[0] if matches else None
        if any(u is not user and (u["storageLabel"] or "").casefold() == label for u in users):
            raise ValueError("Label already assigned.")
        if user and (user["deletedAt"] or user["status"] != "active" or user["isAdmin"] != (not create)):
            raise ValueError("Unexpected account status or role.")
        return user

    user = lookup()
    if user and user["storageLabel"] == label:
        return "Already configured."
    if user:
        if prompt("Confirm this library has no uploads by typing EMPTY: ") != "EMPTY":
            raise ValueError("No change requested.")
        request("PATCH", "/admin/users/" + str(uuid.UUID(user["id"])), {"storageLabel": label})
    elif create:
        name = prompt("Display name: ").strip()
        password = prompt("Temporary password: ")
        if not name or not password or password != prompt("Repeat temporary password: "):
            raise ValueError("Missing or mismatched inputs.")
        request("POST", "/admin/users", dict(email=email, name=name, password=password,
                isAdmin=False, notify=False, shouldChangePassword=True, storageLabel=label))
    else:
        raise ValueError("Claim the administrator account first.")
    result = lookup()
    if not result or result["storageLabel"] != label or (user and result["id"] != user["id"]):
        raise ValueError("Verification failed. Inspect the account before retrying.")
    return "Label and role verified."


def main():
    if not sys.stdin.isatty() or sys.argv[1:] not in (["owner"], ["member"]):
        sys.exit("Run interactively with owner or member.")
    warnings.simplefilter("error", getpass.GetPassWarning)
    prompt = getpass.getpass
    key = prompt("Temporary admin API key: ")

    def request(method, path, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", 12283, timeout=15)
        try:
            conn.request(method, "/api" + path, json.dumps(body) if body else None,
                         {"x-api-key": key, "Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status // 100 != 2:
                raise ValueError(f"Immich returned HTTP {response.status}. Check state before retrying.")
            if method == "GET":
                return json.load(response)
        finally:
            conn.close()

    print(ensure(request, prompt("Account email: ").strip(), prompt("Storage label: ").strip(),
                 sys.argv[1] == "member", prompt))


if __name__ == "__main__":
    try:
        main()
    except (OSError, EOFError, http.client.HTTPException, json.JSONDecodeError,
            KeyError, TypeError, getpass.GetPassWarning):
        sys.exit("Private input or API failure. Check connection and account state before retrying.")
    except ValueError as error:
        sys.exit(str(error))
