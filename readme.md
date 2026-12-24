Sup!

# PawPad
I built a cat paw shaped 4 key mechanical macropad (pcb, 3d case and firmware)

<table>
  <tr>
    <td align="center"><img src="assets/images/front-look.png" alt="PawPad front view" width="420"></td>
    <td align="center"><img src="assets/images/back-look.png" alt="PawPad back view" width="420"></td>
  </tr>
  <tr>
    <td align="center"><sub>Front view</sub></td>
    <td align="center"><sub>Back view</sub></td>
  </tr>
</table>

For tailon ysws!

# Why this?

I wanted to make a beautiful hardware project that relates to animal in some way. So i chose to make a pawpad with PAW Shape with some functionalities (most macropad looks simple), it was also simple and cute to make. The toe Beans glow btw!
And that tiny Oled cat vibes with you when u type!

# What it does?

You can plug it in your laptop/pc using usb-c and it starts working (draws power from your device)

It has two modes (use key1 + key4 to flip mode):

| Key | Mode1: Media | Mode2: Shortcut Keys |
| --- | --- | --- |
| key 1: | Previous Track | Copy (Ctrl + C) |
| key 2: | Play/Pause | Paste (Ctrl + V) |
| key 3: | Next Track | Undo (Ctrl + Z) |
| key 4: | Mute/Unmute | Screenshot |

<p align="center">
  <img src="assets/images/keycap-detail.png" alt="Paw-shaped keycap detail" width="180">
</p>


# Hardware and Design

## Pcb (KiCad)

designed the whole schematic, outline and routing in Kicad.

### pinout (XIAO RP2040):
- D0 - D3: 4 Cherry MX switches 
- D4/D5: 0.96" OLED
- D10: 4X LEDs

<table>
  <tr>
    <td align="center"><img src="assets/images/schematic.png" alt="PawPad KiCad schematic" width="430"></td>
    <td align="center"><img src="assets/images/pcb-layout.png" alt="PawPad PCB layout" width="250"></td>
  </tr>
  <tr>
    <td align="center"><sub>KiCad schematic</sub></td>
    <td align="center"><sub>PCB layout</sub></td>
  </tr>
</table>

<p align="center">
  <img src="assets/images/pcb-3d-view.png" alt="PawPad PCB 3D view" width="560">
  <br>
  <sub>PCB 3D view</sub>
</p>

#### Case (onshape)

modeled full custom cat paw bottom case and top and keypads in onshape.

- [Onshape CAD Link](https://cad.onshape.com/documents/1c19fe0bb84bdc4e42cdc566/w/ebb7e0a08974587099ceaa44/e/a10efbef336321da0aa96cca?renderMode=0&leftPanel=false&uiState=6b2cb28123b5f9b02e9f77fa)

### firmware

a small firmware that displays cute pixel art of cat animation on Oled (written using AI)

**quick setup:**

1. hold the `BOOT` button on the XIAO RP2040 and plug it in, then flash the CircuitPython `.uf2` onto `RPI-RP2`.
2. copy the `kmk/` folder into `CIRCUITPY/`.
3. drop `neopixel.mpy`, `adafruit_displayio_ssd1306.mpy`, and `adafruit_display_text/` into `CIRCUITPY/lib/`.
4. copy [`firmware/code.py`](firmware/code.py) onto `CIRCUITPY/` and it reboots ready to go.

<p align="center">
  <img src="assets/images/oled-preview.png" alt="PawPad OLED preview" width="650">
</p>

# BOM

**Cost basis:** Line totals use the purchase quantities/packages listed below (for example, 10 switches and 100 resistors), not only the number installed. Prices are estimates and exclude store shipping.

| Designator | Part | Value / Spec | Purchase Qty | Supplier / Link | Price per Purchase Unit (INR) | Total Price (INR) | Total Price (USD) | Notes |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: | --- |
| U1 | Seeed Studio XIAO RP2040 | Dual-core RP2040 MCU, USB-C | 1 unit | [Robu.in](https://robu.in/product/seeed-studio-xiao-rp2040-v1-0/) | 579.00 | 579.00 | 6.73 | Main controller (D0-D3 switches, D4/D5 I2C, D10 RGB) |
| SW1-SW4 | Gateron 3-Pin Mechanical Switches | MX-compatible switches | 1 pack (10 switches) | [Meckeys](https://meckeys.com/shop/accessories/keyboard-accessories/key-switches/gateron-mechanical-switch/) | 250.00 | 250.00 | 2.91 | Direct-to-GND on D0-D3; 4 used and 6 spare |
| D1-D4 | SK6812MINI-E Addressable RGB LED | 3535 Reverse-Mount SMD RGB LED | 4 LEDs | [LCSC](https://www.lcsc.com/product-detail/C5149201.html) | 7.00 | 28.00 | 0.33 | Per-key RGB underglow chained on D10 |
| R1 | 330 Ohm SMD Resistor | 0603, 1/4W, 1% | 1 pack (100 resistors) | [Robu.in](https://robu.in/product/330-ohm-1-4w-0603-surface-mount-chip-resistor-pack-of-100/) | 24.00 | 24.00 | 0.28 | 100-pack; one resistor used for the SK6812MINI-E data line |
| C1-C4 | 100nF MLCC SMD Capacitor | 0603, X7R, 100V | 4 capacitors | [Robu.in](https://robu.in/product/0603b104k101nt-fh-100v-100nf-x7r%C2%B110-0603-multilayer-ceramic-capacitors-mlcc-smd-smt-rohs/) | 1.00 | 4.00 | 0.05 | Decoupling caps for SK6812MINI-E LEDs |
| OLED1 | 0.96" SSD1306 I2C OLED Display | 128x64 White, 4-Pin (GND/VCC/SCL/SDA) | 1 display | [Robu.in](https://robu.in/product/0-96-inch-i2c-iic-oled-lcd-module-4pin-with-vcc-gnd-white/) | 209.00 | 209.00 | 2.43 | Displays animated 48x40 pixel cat and active mode |
| J1 | 2.54mm 1x40 Female Pin Header Strip | Cut to 1x4 pin socket for OLED | 1 pack (10 strips) | [Robu.in](https://robu.in/product/2-54mm-1x40-pin-female-single-row-header-strip-pack-of-10/) | 33.00 | 33.00 | 0.38 | 4-pin female header socket for OLED module |
| H1-H4 | M2.5 x 5mm Hex CSK Screws (Pack of 10) | High Tensile Steel 10.9 (4 used) | 1 pack (10 screws) | [Robu.in](https://robu.in/product/easymechm25-x-5mm-hex-allen-csk-high-tensile109-black-oxide-screw-dia-25mm-length-5mm/) | 89.00 | 89.00 | 1.03 | Mounts PCB to 4 case standoffs; 6 screws spare |
| KC1-KC4 | 1U MX-Compatible Keycaps | 3D-printed toe-bean or standard 1U MX caps | 4 keycaps | 3D Printed / Spare | 0.00 | 0.00 | 0.00 | Printed alongside case or reused from spare caps |
| PCB1 | Custom 2-Layer Cat-Paw PCB (5 Pcs) | 1.6mm FR4, custom outline | 1 order (5 boards) | [WHYPCB](https://www.whypcb.com/) | 1397.00 | 1397.00 | 16.24 | Custom KiCad PCB order (est. incl. GST/shipping) |
| CASE1 | 3D-Printed Cat-Paw Bottom Case | PLA, 0.2mm layer height | 1 print | [Robu 3D Print](https://robu.in/product/3d-printing-service1/) | 350.00 | 350.00 | 4.07 | Custom Onshape enclosure (estimated) |

**Estimated full purchase total excluding store shipping: INR 2,963.00 (USD 34.45).**

