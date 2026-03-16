class Greeter:
    def greet(self) -> str:
        return "hello"


def build_service() -> Greeter:
    return Greeter()


def run() -> str:
    service = build_service()
    return service.greet()
