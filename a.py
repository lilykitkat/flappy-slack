import json
from slack_sdk.errors import SlackApiError
import sys
import time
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
bottom_pipe=":fpipe_knit_top:" #i named the emojis wrong thats why
middle_pipe=":fpipe_knit_middle:"
top_pipe=":fpipe_knit_bottom:"
bottom_middle_pipe=":fpipe_knit_middle_flipped:"
flappy=":flappy_knit:"
bush=":bush:"
bird_col=4
bush_chance=0.3
time_step=1
jump_str=3
width,height,icicle_space,icicle_gap,start_gap=20,12,5,6,10
def text_sections(text: str, size: int = 3000) -> list[dict]:
    blocks = []
    while text:
        if len(text) <= size:
            cut = len(text)
        else:
            cut = text.rfind("\n", 0, size) + 1 or size
        chunk, text = text[:cut], text[cut:]
        if chunk.strip():
            blocks.append(
                {"type": "section", "text": {"type": "mrkdwn", "text": chunk}}
            )
    return blocks
running_instances=dict()
def nth_icicle(n,state:dict|None=None,id:str|None=None):
    if id==None:
        if state==None:
            raise IndexError("Neither id or state passed")
        id=str(state["id"])
    rng = random.Random(id+str(n))
    y = rng.randint(0,height-icicle_space-2)
    x=n*icicle_gap+start_gap
    return x,y
def has_bush(world_x,id):
    return random.Random(f"{id}bush{world_x}").random()<bush_chance
def render(state,action:int|None=None):
    #space=empty,T=top,B=bottom,M=top middle,X=bottom middle,F=flappy,G=bush
    if state["ended"]:
        raise IndexError("Skipping to except block")
    state["x"]+=1
    state["y"]+=-(action-1 if action else (-1 if not state["jumping"] else jump_str))
    if state["y"]>=height or state["y"]<0:
        state["ended"]=True
        return "Ended!"
    state["jumping"]=False
    x,y=state["x"],state["y"]
    # indexed as out[row][column], row 0 is the top
    i_xs=set()
    out=[[" "]*width for _ in range(height)]
    for col in range(width):
        n,offset=divmod(x-bird_col+col-start_gap,icicle_gap)
        if n<0 or offset!=0:
            if has_bush(x-bird_col+col,state["id"]): out[height-1][col]="G"
            continue
        _,iy=nth_icicle(n,state)
        for row in range(height):
            if row<iy: out[row][col]="M"
            elif row==iy: out[row][col]="T"
            elif row<iy+icicle_space: out[row][col]=" "
            elif row==iy+icicle_space: out[row][col]="B"
            else: out[row][col]="X"
            if out[row][col] in "MTBX":
                i_xs.add(col)
    if out[y][bird_col] in "MTBX":
        state["ended"]=True
        return "Ended!"
    if bird_col in i_xs:
        state["score"]+=1
    out[y][bird_col]="F"
    ans="\n".join("".join(row) for row in out)
    ans=ans.replace(" ",invisible).replace("T",top_pipe).replace("B",bottom_pipe).replace("M",middle_pipe).replace("X",bottom_middle_pipe).replace("F",flappy).replace("G",bush)
    return ans
def new_instance():
    a=str(uuid.uuid4())
    running_instances.update({a:{"id":a,"x":0,"y":round(height/2),"jumping":False, "ended":False, "score":0}})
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
    print("button-action")
    if delete_msgs:
        client.chat_delete(
                channel=body["channel"]["id"],
                ts=body["message"]["ts"],
                )
        print("Deleted message")
        return
    id=new_instance()
    out=render(running_instances[id],1)
    resp=client.views_open(
            trigger_id=body["trigger_id"],
            view={
                "type": "modal",
                "callback_id": "my_form",
                "private_metadata": id,
                "title": {"type": "plain_text", "text": "Flappy Bird, Score: "+ str(running_instances[id]["score"])},
                "submit": {"type": "plain_text", "text": "Jump"},
                "blocks": text_sections(out)
                },
            )
    for _ in range(200):
        try:
            time.sleep(time_step)
            print("step")
            out=render(running_instances[id])
            client.views_update(
                    view_id=resp["view"]["id"],
                    view={
                        "type": "modal",
                        "callback_id": "my_form",
                        "private_metadata": id,
                        "title": {"type": "plain_text", "text": "Flappy Bird, Score: "+ str(running_instances[id]["score"])},
                        "submit": {"type": "plain_text", "text": "Jump"},
                        "blocks": text_sections(out)
                        })
        except SlackApiError:
            break
        except IndexError:
            break

@app.error
def on_error(error, logger):
    logger.error("Unhandled error", exc_info=error)
def same_view(view: dict) -> dict:
    keys = ("type", "callback_id", "title", "submit", "close", "blocks",
            "private_metadata", "clear_on_close", "notify_on_close", "external_id")
    return {k: view[k] for k in keys if view.get(k)}
@app.view("my_form")
def handle_view_submission_events(ack, body, view, client, logger):
    id=view["private_metadata"]
    running_instances[id]["jumping"]=True
    ack(response_action="update", view=same_view(view))
@app.event("member_joined_channel")
def on_join(event, client, context):
    if event["channel"] != channel:
        return
    if event["user"] == context.bot_user_id:
        return
    client.chat_postMessage(
        channel=channel,
        text=f"welcome <@{event['user']}>!"
    )

@app.event("member_left_channel")
def on_join(event, client, context):
    if event["channel"] != channel:
        return
    if event["user"] == context.bot_user_id:
        return
    client.chat_postMessage(
        channel=channel,
        text=f"bye <@{event['user']}>!"
    )

if __name__ == "__main__":
    SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"]).start()
