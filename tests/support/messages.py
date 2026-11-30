"""Error bodies the server sends, for tests to compare with."""

SIGN_IN_REQUIRED = {"error": "Sign in required."}
INVALID_RESET_LINK = {"error": "This reset link is invalid or has expired. Request a new one."}
BAD_CREDENTIALS = {"error": "Username or password is incorrect."}
