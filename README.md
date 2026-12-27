# Hob Programs

A Home Assistant custom integration that sends cooking programs to a Bosch induction hob with the right zone, pan temperature and timer.

It works on top of [Home Connect Local](https://github.com/chris-mc1/homeconnect_local_hass) (`homeconnect_ws`) and uses the connection that integration already has. It is unofficial and not affiliated with BSH, Bosch or Home Connect.

## Why

The program selector in Home Connect Local (seen with 1.0.8) sends the pan temperature the hob used last, not the one that belongs to the dish. Melting chocolate can go out at the temperature of the last steak. This integration always sends the zone, the dish's own temperature and the timer together.

## Safety

- It never starts heating. It *selects* a program, and the hob waits until someone taps the blinking play button (▶) on the glass. This is a safety feature of the hob, and this integration does not try to get around it.
- It cannot switch the hob off. The hob wants a tap on the glass for that too, so there is no stop action.
- Use it at your own risk and stay with the hob while you cook.

## Tested with

One Bosch hob with four zones, where the two left ones can be joined, and Home Assistant 2026.12.3. The zone numbers, the zones with a frying sensor and the dish temperatures in `const.py` come from that hob. Other models may need changes there.

## Installation

1. Install and set up [Home Connect Local](https://github.com/chris-mc1/homeconnect_local_hass) with your hob.
2. Copy `custom_components/hob_programs` into the `custom_components` folder of your Home Assistant configuration, or add this repository as a custom repository of type integration.
3. Restart Home Assistant.
4. Go to **Settings > Devices & services > Add integration** and choose **Hob Programs**.

## Action: `hob_programs.send_program`

| Field | Required | Meaning |
|---|---|---|
| `program` | yes | A dish key from `const.py` such as `pancakes`, or `power`, `sensor` or `keep` |
| `zone` | yes | `100` front left, `120` both left zones joined, `200` rear left, `300` rear right, `400` front right |
| `minutes` | no | Switch-off timer, 0 to 240. `0` means no timer |
| `level` | for `power` and `sensor` | `power`: `keepwarm`, `10` to `90` in steps of 5 (shown as 1 to 9 on the hob), `boost1`, `boost2`. `sensor`: 70 to 220 °C |

```yaml
action: hob_programs.send_program
data:
  program: pancakes
  zone: 100
  minutes: 10
```

`keep` takes the program that is running on the left side and moves it to another zone: `zone: 120` joins the two left zones, `zone: 100` or `200` splits them again. After a split, both halves keep running.

If the hob is off, the program waits for up to two minutes and is sent as soon as someone turns the hob on.

## Sensor: `sensor.hob_programs`

The state is `off`, `ready`, `turn_on` (a program waits for the hob to be turned on), `waiting` (tap ▶ on the hob) or `cooking`. The attributes hold the state, power level, temperature, program and remaining minutes of each zone, the pending program and the last error.

## What the hob does

Found by testing on the real hob:

- For a few seconds after a touch on the glass, it refuses remote requests. The integration waits for that.
- A request that nobody confirms expires after a minute.
- Dishes need the frying sensor, which only the left zones have.
- Joined zones that are not cooking cannot be split remotely.

## Language

Dish names and error messages are in Serbian. The dish names are in `const.py`, the messages in `hob.py`.

## Thanks

To the authors of [homeconnect_local_hass](https://github.com/chris-mc1/homeconnect_local_hass) and [homeconnect-websocket](https://github.com/chris-mc1/homeconnect_websocket). [Pull request 558](https://github.com/chris-mc1/homeconnect_local_hass/pull/558) showed which options have to be sent together.
