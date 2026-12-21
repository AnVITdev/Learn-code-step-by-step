"""Sign fixture identities for legacy exercises, including CSV edge cases."""
from app.access import COOKIE, signer

TEACHER = ("teacher", "fixture-only-classroom-password")


def as_student(client, code):
    client.cookies.set(COOKIE, signer().dumps(code))
