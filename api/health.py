from service import Handler


class handler(Handler):
    def do_GET(self) -> None:
        self.send_health()
