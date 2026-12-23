# coolledux-pi

Send native scrolling text, colour emoji and pixel animations to a 96 × 16 **CoolLEDUX** sign from a Raspberry Pi. Programs are built locally. The CLI reports size and BLE write count before you decide to transmit.

## Install

Use Python 3.10+ and a Bluetooth LE adapter. On Raspberry Pi OS with BlueZ running, use an account with permission to access Bluetooth.

```sh
sudo apt install git python3-venv bluez
git clone https://github.com/n-haminger/coolledux-pi.git
cd coolledux-pi
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install .
```

Installation downloads Pillow and the pinned [coolledux-ble](https://github.com/CharlesLennon/coolledux-ble) source with Bleak. The sign uses the advanced protocol. Older CoolLEDX devices and other resolutions are outside the tested scope.

## Try it offline

```sh
coolled-pi --text 'Grüße aus dem Süden 🌴' --font jungle --color '#00ff00' --speed 38
coolled-pi --list
coolled-pi --motif N060
coolled-pi --motif N060 --original
coolled-pi --image my-animation.gif
```

Use one source per call. Native text accepts 1–120 normalised code points, left or right (`--direction right`), speed 1–49 and RGB hex colours. Nunito is the default. Jungle is hand-drawn slanted lettering with German umlauts and ß. Unsupported letters fall back to the rounded set, then a question mark. Emoji use their own colours. A 112-column gap after the last symbol clears the entire display between passes.

The catalogue contains 80 T icons, 47 P icons, 62 N animations and 73 S animations. The 4,009 emoji keys work inline. 133 animations have compact sequences with the same loop duration and fewer samples. For instance N060 uses six frames instead of twelve, reducing the program from 331 to 167 writes including the start packet. This is a bandwidth optimisation. The display's memory limit is unknown. Use `--original` for the full **panel** sequence, already downsampled from source art.

Supply your own local PNG, APNG or GIF up to 96 × 16 pixels, maximum 40 frames. Smaller images are centred on black. The minimum delay is 50 ms, the maximum 65 seconds. Use only material you have permission to use. Manufacturer galleries and firmware are excluded.

## Send one program

Identify your own sign in the system Bluetooth settings and disconnect any other controller. Enter its address locally. Only `--send` writes to the panel, replacing its current program.

```sh
read -r COOLLED_ADDRESS
export COOLLED_ADDRESS
coolled-pi --motif N060 --send
```

Alternatively use `--address` with `--send`. The library writes over BLE without a visual acknowledgement. Inspect the panel after each transfer, especially after an interrupted write. There are no automatic retries. Coordinate access with other applications yourself.

## Python

```python
from coolled_pi import animation, frames, packets, scroll

text = scroll("Hello 🌴", font="jungle", direction="left")
snow = animation(frames("N060"))
print(len(packets(text)), len(packets(snow)))
```

Use `await coolled_pi.send(address, packets(text))` from an async application after importing the module. To run the offline suite from the checkout after installation, use `python -m unittest discover -s tests`.

## Licensing

Original code and Jungle lettering are [MIT](LICENSE). The rounded bitmaps, sprite sheets and upstream component have separate terms. See [NOTICE](NOTICE.md) for source links, attribution, changes and licence texts.
