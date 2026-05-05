from datasette import hookimpl
from functools import wraps


DEFAULT_POLICY = "strict-origin-when-cross-origin"
PLUGIN_NAME = "datasette-referrer-policy"


@hookimpl
def asgi_wrapper(datasette):
    config = datasette.plugin_config(PLUGIN_NAME) or {}
    policy = config.get("policy") or DEFAULT_POLICY
    policy_bytes = policy.encode("utf-8")

    def wrap_with_referrer_policy_header(app):
        @wraps(app)
        async def add_referrer_policy_header(scope, receive, send):
            if scope["type"] != "http":
                await app(scope, receive, send)
                return

            async def wrapped_send(event):
                if event["type"] == "http.response.start":
                    event = dict(event)
                    headers = [
                        header
                        for header in event.get("headers") or []
                        if header[0].lower() != b"referrer-policy"
                    ]
                    headers.append([b"referrer-policy", policy_bytes])
                    event["headers"] = headers
                await send(event)

            await app(scope, receive, wrapped_send)

        return add_referrer_policy_header

    return wrap_with_referrer_policy_header
