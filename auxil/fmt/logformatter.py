from pythonjsonlogger.jsonlogger import JsonFormatter



class MillisecondJsonFormatter(JsonFormatter):
    def add_fields(self, log_record, record, message_dict):
        super(MillisecondJsonFormatter, self).add_fields(log_record, record, message_dict)
        log_record['timestamp'] = int(record.created * 1000)  # Add timestamp in milliseconds as an integer
        
        