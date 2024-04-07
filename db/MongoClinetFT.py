from pymongo import MongoClient
from pymongo.operations import DeleteMany , DeleteOne , InsertOne , ReplaceOne , UpdateMany , UpdateOne ,_UpdateOp
# from icecream import ic

write_operations = (DeleteMany, DeleteOne, InsertOne, ReplaceOne, UpdateMany, UpdateOne, _UpdateOp)


class MongoClientFT(MongoClient):
    """
    Custom MongoDB client that executes write queries and saves the last failed write query to a file on failure.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.failed_query_file = "failed_write_query.txt"

    def _send_message_with_response(self, operation, operation_id, request_id, msg, max_doc_size, with_last_error, address=None):
        """
        Intercept MongoDB queries before execution to print write queries and handle failure by saving the last failed write query to a file.

        Args:
            operation: The MongoDB operation to be executed.
            operation_id: Operation ID.
            request_id: Request ID.
            msg: MongoDB query message.
            max_doc_size: Maximum document size.
            with_last_error: Indicate whether the last error should be included.
            address: Address to send the message.

        Returns:
            Response from the MongoDB server.
        """
        # ic("Message :" , msg)
        # ic("Type : " , type(operation))
        if isinstance(operation, write_operations):
            print(f"Write Query: {msg}")
            try:
                response = super()._send_message_with_response(operation, operation_id, request_id, msg, max_doc_size, with_last_error, address)
            except Exception as e:
                # Save the last failed write query to a file
                with open(self.failed_query_file, "w") as file:
                    file.write(f"Last Failed Write Query:\n{msg}\n")
                raise e
            return response
        else:
            return super()._send_message_with_response(operation, operation_id, request_id, msg, max_doc_size, with_last_error, address)

