# flappy slack

a very scuffed implementation of flappy bird in slack

## how to play in hc slack

in hackclub slack go to [#flappy-bird](https://hackclub.enterprise.slack.com/archives/C0D036XNDQU) and click "open" to play. click jump to jump (OBVIOUSLY)

## how to deploy

- `cp .env.example .env`
- fill in the details in `.env`, to get your bot token and app token go to [https://api.slack.com/apps](https://api.slack.com/apps) and use the manifest at `manifest.json` then install the app. sha256sum it (do not include a newline) to get your hash.
- make a venv, activate, and install requirements: `python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt`
- to send the msg where the button is, type `python a.py send_msg`. if you accidentally send multiple then you can use `python a.py del_msg` then click the buttons on the messages you want to delete.
- run a.py while in the venv: `python a.py`, if you are not doing this in a venv then type python3 instead. the bot should run now.
