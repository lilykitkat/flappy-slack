import json
import sys
import logging
import os
import hashlib
import dotenv
dotenv.load_dotenv()
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
channel=os.environ["CHANNEL_ID"]
logging.basicConfig(level=logging.INFO)
if hashlib.sha256(os.environ["SLACK_BOT_TOKEN"].encode("utf-8")).hexdigest()!=os.environ.get("SLACK_BOT_TOKEN_HASH"):
    raise Exception("Bot token hash does not match.")
app = App(token=os.environ["SLACK_BOT_TOKEN"])

if next(iter(sys.argv[1:]), None)=="send_msg":
    app.client.chat_postMessage(channel=channel,text="Press the button to play flappy bird! But your slack client has no block kit support",blocks=json.loads("""[
		{
			"type": "section",
			"text": {
				"type": "plain_text",
				"text": "Click the button to play Flappy Bird in Slack!",
				"emoji": true
			}
		},
		{
			"type": "section",
			"text": {
				"type": "mrkdwn",
				"text": "(this will open a Block Kit modal)"
			},
			"accessory": {
				"type": "button",
				"text": {
					"type": "plain_text",
					"text": "Open",
					"emoji": true
				},
				"value": "click_me_123",
				"style": "primary",
				"action_id": "button-action"
			}
		}
	]""".strip()))

    print("Sent msg")
    exit()
delete_msgs=False
if next(iter(sys.argv[1:]), None)=="del_msg":
    delete_msgs=True
    print("=========== CLICK THE BUTTON IN A MESSAGE TO DELETE IT ========")
@app.action("button-action")
def on_click(ack, body, client):
    ack()
    if delete_msgs:
        client.chat_delete(
            channel=body["channel"]["id"],
            ts=body["message"]["ts"],
        )
        print("Deleted message")
@app.error
def on_error(error, logger):
    logger.error("Unhandled error", exc_info=error)


if __name__ == "__main__":
    SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"]).start()
