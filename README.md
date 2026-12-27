<img src="custom_components/hob_programs/brand/icon.png" alt="" width="96">

# Hob Programs

A Home Assistant custom integration that sends cooking programs to a Bosch induction hob with the right zone, pan temperature and timer. Tested with the Bosch PIX645HC1E, see [supported hobs](#supported-hobs).

It works on top of [Home Connect Local](https://github.com/chris-mc1/homeconnect_local_hass) (`homeconnect_ws`) and uses the connection that integration already has. It is unofficial and not affiliated with BSH, Bosch or Home Connect.

![Pancakes on the front left zone with a timer, and power level 6.5 on the front right zone](docs/cooking.jpg)

| Waiting for a tap on the hob | Left zones joined | On a phone |
|---|---|---|
| ![A dish was sent and waits for the play button](docs/confirm.jpg) | ![One dish on both left zones](docs/joined.jpg) | ![The same dashboard on a phone](docs/phone.jpg) |

*The pictures show a simulated hob.*

## Why

The program selector in Home Connect Local (seen with 1.0.8) sends the pan temperature the hob used last, not the one that belongs to the dish. Melting chocolate can go out at the temperature of the last steak. This integration always sends the zone, the dish's own temperature and the timer together.

## Safety

- It never starts heating. It *selects* a program, and the hob waits until someone taps the blinking play button (▶) on the glass. This is a safety feature of the hob, and this integration does not try to get around it.
- It cannot switch the hob off. The hob wants a tap on the glass for that too, so there is no stop action.
- Use it at your own risk and stay with the hob while you cook.

## Supported hobs

| Model | Status |
|---|---|
| Bosch PIX645HC1E | Works. Tested on the real hob with Home Assistant 2026.12.3 |
| Other Bosch and Siemens hobs with Home Connect | Not tested. They may work if they match the list below |

The model number (E-Nr.) is on the hob's rating plate and in the Home Connect app.

Home Connect Local has to support the hob first. Then its profile (the ZIP file from step 2 of the setup) shows whether it fits. Look in the file ending in `_FeatureMapping.xml` for these names:

| Name in the profile | Needed for |
|---|---|
| `Cooking.Hob.Option.ZoneSelector` and `Cooking.Hob.Program.PowerLevelMode` | Everything. Without these the integration cannot be used |
| `Cooking.Hob.Status.Zone.100.State`, and the same with 200, 300 and 400 | The four zones: front left, rear left, rear right and front right |
| `Cooking.Hob.Status.Zone.120.State` and `Cooking.Hob.Option.JoinZone` | Joining the two left zones |
| `Cooking.Hob.Program.Dish.FryingSensor.…` and `Cooking.Hob.Program.FryingSensorMode` | Dishes and pan temperatures |

If your hob numbers its zones differently or has the frying sensor on other zones, `const.py` and the dashboard need changes. The dish temperatures there come from the PIX645HC1E too.

Does it work on another model, or almost? Please [open an issue](https://github.com/Th30wl/hob-programs/issues) with the model number, so it can be added here. Do not attach the profile ZIP, because it contains your hob's encryption key.

## Setup, from the beginning

Start at the step you have not done yet. You need Home Assistant 2026.12 or newer where you can edit files, and a computer (Windows, macOS or Linux) for step 2.

### 1. Connect the hob to Home Connect

1. Install the **Home Connect** app on your phone and create an account.
2. Add the hob in the app and let it connect to your Wi-Fi. It has to be a network that Home Assistant can reach.
3. If the app offers a remote start setting for the hob, allow it.
4. Recommended: give the hob a fixed IP address in your router.

### 2. Download the hob's profile

Home Assistant talks to the hob directly in your home network. For that it needs the hob's own key and description.

1. Download the [Home Connect Profile Downloader](https://github.com/bruestel/homeconnect-profile-downloader/releases) for your computer and start it. Its [README](https://github.com/bruestel/homeconnect-profile-downloader#run-it) explains the warnings Windows and macOS may show.
2. Choose your region and **openHAB** as the target, then sign in with your Home Connect account.
3. Save the ZIP file and leave it zipped.

The ZIP contains the encryption key of your hob. Do not share it or attach it to an issue.

### 3. Install Home Connect Local

1. Open the Marketplace in Home Assistant. It is what HACS became, and it is built in. Accept its warning about custom code and connect your GitHub account when it asks: adding a repository by link needs one.
2. Search for **Home Connect Local** and download it. If it is not listed, choose **Add from link** and enter `https://github.com/chris-mc1/homeconnect_local_hass`. Then restart Home Assistant.
3. Go to **Settings > Devices & services > Add integration** and choose **Home Connect Local**.
4. Upload the ZIP file and choose the hob. If the connection fails, enter the hob's IP address.

**Check:** the hob appears as a device, and its state changes in Home Assistant when you turn it on at the panel. Do not go on before this works.

### 4. Install Hob Programs

1. In the Marketplace, choose **Add from link** and add `https://github.com/Th30wl/hob-programs` as type **Integration**.
2. Download it and restart Home Assistant. New versions will show up there as updates.
3. Go to **Settings > Devices & services > Add integration**, choose **Hob Programs** and then the language.

**Check:** `sensor.hob_programs` exists and shows `off` or `ready`.

You can stop here if you only want the action for your own scripts and dashboards. The next steps add the dashboard from the pictures.

### 5. Install button-card

In the Marketplace, find **button-card** (by custom-cards), download it and reload the browser page.

### 6. Add the helpers and scripts

The dashboard needs three helpers and two scripts. They are all in one file.

1. Open `package.yaml` in your language from the [language list](#language), for example [`examples/en/package.yaml`](examples/en/package.yaml).
2. Save it in your Home Assistant configuration folder as `packages/hob_programs.yaml`. The File editor or Studio Code Server app can do that.
3. Make sure `configuration.yaml` loads packages. If you already have a `homeassistant:` section, add only the second line to it:

   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```

4. Check the configuration under **Developer tools > YAML**, then restart Home Assistant.

**Check:** these five exist: `input_select.hob_zone`, `input_select.hob_category`, `input_number.hob_timer`, `script.hob_start_program`, `script.hob_join_left`.

### 7. Add the dashboard

1. Go to **Settings > Dashboards > Add dashboard** and create an empty one, for example "Hob".
2. Open it, choose the pencil, then the menu > **Raw configuration editor**.
3. Replace everything there with the contents of `dashboard.yaml` in the same language, for example [`examples/en/dashboard.yaml`](examples/en/dashboard.yaml), and save.

Use the package and the dashboard in the same language, because the dashboard looks for zones and categories by name.

### 8. Try it

1. Turn the hob on at the panel and put a pan on the front left zone.
2. On the dashboard, tap the front left zone, a timer and a dish.
3. The dashboard shows **Confirm on the hob** and ▶ blinks on the panel. Tap it within a minute.
4. The zone turns orange and the timer counts down. Switch the zone off at the panel.

## If something does not work

| You see | Do this |
|---|---|
| **The hob is not connected** | Check the hob's power and Wi-Fi, then whether Home Connect Local still shows it. If its IP address changed, give it a fixed one. |
| Red cards instead of buttons | button-card is missing. Do step 5 and reload the page without cache (Ctrl+F5). |
| The zones do not react, or no dishes appear | A helper is missing, or the package and the dashboard are in different languages. |
| A script is unavailable | Look in **Settings > System > Logs** for the reason, and compare the file with the example. |
| Nothing blinks on the hob | Take your hands off the panel for a few seconds and send it again. |
| "Only the left zones have a frying sensor" | Dishes work only on the left zones. The right ones have power levels. |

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

The state is `off`, `ready`, `turn_on` (a program waits for the hob to be turned on), `waiting` (tap ▶ on the hob) or `cooking`. The attributes hold the state, power level, temperature, program, timer and remaining minutes of each zone, the pending program and the last error.

## What the hob does

Found by testing on the real hob:

- For a few seconds after a touch on the glass, it refuses remote requests. The integration waits for that.
- A request that nobody confirms expires after a minute.
- Dishes need the frying sensor, which only the left zones have.
- Joined zones that are not cooking cannot be split remotely.

## Language

| Language | Helpers and scripts | Dashboard |
|---|---|---|
| English | [package.yaml](examples/en/package.yaml) | [dashboard.yaml](examples/en/dashboard.yaml) |
| Srpski | [package.yaml](examples/sr/package.yaml) | [dashboard.yaml](examples/sr/dashboard.yaml) |
| Deutsch | [package.yaml](examples/de/package.yaml) | [dashboard.yaml](examples/de/dashboard.yaml) |
| Français | [package.yaml](examples/fr/package.yaml) | [dashboard.yaml](examples/fr/dashboard.yaml) |
| Italiano | [package.yaml](examples/it/package.yaml) | [dashboard.yaml](examples/it/dashboard.yaml) |
| Español | [package.yaml](examples/es/package.yaml) | [dashboard.yaml](examples/es/dashboard.yaml) |
| Polski | [package.yaml](examples/pl/package.yaml) | [dashboard.yaml](examples/pl/dashboard.yaml) |
| Українська | [package.yaml](examples/uk/package.yaml) | [dashboard.yaml](examples/uk/dashboard.yaml) |
| Română | [package.yaml](examples/ro/package.yaml) | [dashboard.yaml](examples/ro/dashboard.yaml) |
| Nederlands | [package.yaml](examples/nl/package.yaml) | [dashboard.yaml](examples/nl/dashboard.yaml) |
| Türkçe | [package.yaml](examples/tr/package.yaml) | [dashboard.yaml](examples/tr/dashboard.yaml) |
| Русский | [package.yaml](examples/ru/package.yaml) | [dashboard.yaml](examples/ru/dashboard.yaml) |

**Settings > Devices & services > Hob Programs > Configure** changes the language of dish names and messages. "Same as Home Assistant" follows the system language and uses English for languages that are not here yet. The dashboard has its own file per language.

Apart from English and Serbian, the texts have not been checked by native speakers. Corrections are welcome as an issue or a pull request.

To add a language, copy `texts/en.py` and list it in `texts/__init__.py`, copy `translations/en.json`, and translate the two example files.

## Thanks

To the authors of [homeconnect_local_hass](https://github.com/chris-mc1/homeconnect_local_hass) and [homeconnect-websocket](https://github.com/chris-mc1/homeconnect_websocket). [Pull request 558](https://github.com/chris-mc1/homeconnect_local_hass/pull/558) showed which options have to be sent together.

## Licence

[MIT](LICENSE)
