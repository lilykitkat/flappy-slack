import json
import sys
import logging
import os
import hashlib
import dotenv
import random
dotenv.load_dotenv()
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
import uuid
invisible=":jamegoog-large-1-1-51dc:"
top_pipe=":fpipe_knit_top:"
middle_pipe=":fpipe_knit_middle:"
bottom_pipe=":fpipe_knit_bottom:"
bottom_middle_pipe=":fpipe_knit_middle_flipped:"
flappy=":flappy_knit:"
width,height,icicle_space,icicle_gap,start_gap=20,20,5,5,10
def text_sections(text: str, size: int = 3000) -> list[dict]:
    blocks = []
    while text:
        if len(text) <= size:
            cut = len(text)
        else:
            cut = text.rfind("\n", 0, size) + 1 or size  # prefer a line break
        chunk, text = text[:cut], text[cut:]
        if chunk.strip():  # Slack rejects empty text
            blocks.append(
                {"type": "section", "text": {"type": "mrkdwn", "text": chunk}}
            )
    return blocks
running_instances=dict()
def nth_icicle(n,state:dict|None=None,id:str|None=None):
    if id==None:
        if state==None:
            raise Exception("Neither id or state passed")
        id=str(state["id"])
    rng = random.Random(id+str(n))
    y = rng.randint(0,height-icicle_space*2)
    x=n*icicle_gap+start_gap
    return x,y
def render(state,action):
    #space=empty,T=top,B=bottom,M=top middle,X=bottom middle,F=flappy
    state["x"]+=1
    state["y"]+=action-1
    x,y=state["x"],state["y"]
    out=[[" "]*width]*height
    for i in range(state["x"],state["x"]+width):
        n= (i-start_gap)//icicle_gap
        if n!=round(n): continue
        ix,iy=nth_icicle(n,state)
        for i in range(0,height):
            if i<iy: out[ix-x][i]="M"
            elif i==iy: out[ix-x][i]="T"
            elif i>iy and i<iy+icicle_space: out[ix-x][i]=" "
            elif i==iy+icicle_space: out[ix-x][i]="B"
            else: out[ix-x][i]="X"
    out[state["x"]-x][state["y"]]="F"
    print(out)
    ans="\n".join("".join(row) for row in out)
    ans=ans.replace(" ",invisible).replace("T",top_pipe).replace("B",bottom_pipe).replace("M",middle_pipe).replace("X",bottom_middle_pipe).replace("F",flappy)
    return ans
def new_instance():
    a=str(uuid.uuid4())
    running_instances.update({a:{"id":a,"x":0,"y":round(height/2)}})
    return a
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
    id=new_instance()
    out=render(running_instances[id],1)
    print(out)
    client.views_open(
            trigger_id=body["trigger_id"],
            view={
                "type": "modal",
                "callback_id": "my_form",
                "private_metadata": id,
                "title": {"type": "plain_text", "text": "Flappy Bird"},
                "submit": {"type": "plain_text", "text": "Jump"},
                "blocks": text_sections(out)
                },
            )

@app.error
def on_error(error, logger):
    logger.error("Unhandled error", exc_info=error)


if __name__ == "__main__":
    SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"]).start()
