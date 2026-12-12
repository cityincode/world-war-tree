# World War Tree

A game you play with a real plant. A soil moisture sensor feeds the game over WiFi, so a watered plant makes your hero stronger.

A parent and son project, made together by Bruce Thierry Cheung and Luc.

| Soil moisture | Sword damage |
| --- | --- |
| 70% and up | 2x, and the sword glows blue |
| 40 to 69% | 1.5x |
| 20 to 39% | 1x |
| Under 20% | 0.5x |

A wetter plant also recharges your shield faster. Without a sensor the game runs at normal strength.

## Run it

```
pip install -r requirements.txt
python game.py
```

Controls: arrow keys to move, space to swing, X to hold the shield, Escape to quit. A game controller works too.

## The sensor

`moisture_reader.py` reads JSON such as `{"moisture": 55}` from an ESP8266 at `http://192.168.4.1/moisture` every three seconds. The sensor's own firmware is not in this repository.

`worldwartree.service` starts the game at boot on a Linux machine. Change the user and folder in it to match yours.
