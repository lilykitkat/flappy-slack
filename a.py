import json
import logging
import os
import hashlib
import dotenv
dotenv.load_dotenv()
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

logging.basicConfig(level=logging.INFO)
if hashlib.sha256(os.environ["SLACK_BOT_TOKEN"].encode("utf-8")).hexdigest()!=os.environ.get("SLACK_BOT_TOKEN_HASH"):
    raise Exception("Bot token hash does not match.")
app = App(token=os.environ["SLACK_BOT_TOKEN"])



@app.error
def on_error(error, logger):
    logger.error("Unhandled error", exc_info=error)


if __name__ == "__main__":
    SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"]).start()
