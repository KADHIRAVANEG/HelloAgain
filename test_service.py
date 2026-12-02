import json
import unittest
from http.client import HTTPResponse
from io import BytesIO
from unittest.mock import Mock, patch

from service import Handler


def request(path: str) -> HTTPResponse:
    # Feed a raw request through the handler and parse its HTTP response.
    connection = Mock()
    connection.makefile.return_value = BytesIO(
        f"GET {path} HTTP/1.0\r\n\r\n".encode("ascii")
    )
    with patch.object(Handler, "log_message"):
        Handler(connection, ("127.0.0.1", 0), Mock())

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


if __name__ == "__main__":
    unittest.main()
