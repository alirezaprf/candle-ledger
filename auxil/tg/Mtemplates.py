from .tg import TFmt


class tmplates:
    @staticmethod
    def bot_start(signal_allowed: bool, positions_count: int, total_money: float):
        signal_allowed_ico = '😍' if signal_allowed else '😰'
        return "BOT START 🎉🎈"+'\n' \
            + f'Signal : {TFmt.bold(signal_allowed)} {signal_allowed_ico}' \
            + "\n" + f"Positions : {positions_count}" \
            + "\n" + f"💰: {total_money:.3f}"
