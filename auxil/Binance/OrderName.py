from dataclasses import dataclass

@dataclass
class OrderName:
    name: str
    status: str
    seperator: str = "___"

    def encode(self) -> str:
        return str(self.name) + self.seperator + self.status

    @staticmethod
    def decode(value: str):
        args = value.split(OrderName.seperator)
        return OrderName(*args)
