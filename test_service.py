import json
import unittest
from http.client import HTTPResponse
from io import BytesIO
from unittest.mock import Mock, patch

from api.health import handler as HealthFunction
from api.hello import handler as HelloFunction
from service import Handler


def request(path: str, handler: type[Handler] = Handler) -> HTTPResponse:
    # Feed a raw request through the handler and parse its HTTP response.
    connection = Mock()
    connection.makefile.return_value = BytesIO(
        f"GET {path} HTTP/1.0\r\n\r\n".encode("ascii")
    )
    with patch.object(Handler, "log_message"):
        handler(connection, ("127.0.0.1", 0), Mock())

    response_bytes = b"".join(
        call.args[0] for call in connection.sendall.call_args_list
    )
    reader = Mock()
    reader.makefile.return_value = BytesIO(response_bytes)
    response = HTTPResponse(reader)
    response.begin()
    return response


class HttpTests(unittest.TestCase):
    def test_health(self) -> None:
        with request("/health") as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.getheader("Content-Type"), "application/json")
            self.assertEqual(json.load(response), {"status": "ok"})

    def test_hello_and_unknown_path(self) -> None:
        with request("/hello") as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(json.load(response), {"message": "Hello, world!"})

        with request("/missing") as response:
            self.assertEqual(response.status, 404)
            self.assertEqual(json.load(response), {"error": "not found"})


    def test_vercel_endpoints_match_local_responses(self) -> None:
        routes = (
            ("/health", "/api/health", HealthFunction),
            ("/hello", "/api/hello", HelloFunction),
        )
        for local_path, hosted_path, hosted_handler in routes:
            with self.subTest(path=hosted_path):
                with (
                    request(local_path) as local,
                    request(hosted_path, hosted_handler) as hosted,
                ):
                    self.assertEqual(hosted.status, local.status)
                    self.assertEqual(
                        hosted.getheader("Content-Type"),
                        local.getheader("Content-Type"),
                    )
                    self.assertEqual(hosted.read(), local.read())


if __name__ == "__main__":
    unittest.main()
