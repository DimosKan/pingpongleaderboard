
- Each ESP-01 sends a short or long press signal via UDP:
  - Short press = add point (`"R"` or `"Y"`)
  - Long press = remove point (`"RB"` or `"YB"`)
- The Pico W updates the display, buzzer, and LED indicators accordingly.

---

## Schematics

![Schematics](pictures/pingpongbreadboard_bb.png)

## Software Overview

###**Main Controller (Raspberry Pi Pico W)**

**Language:** MicroPython  
**File:** `main.py`

#### Responsibilities
- Hosts Wi-Fi Access Point  
- Receives UDP packets on port **1234**  (yeah I know very creative)
- Manages score logic, serving side, and win/deuce conditions  
- Drives 4× 74HC595 shift registers for 7-segment display output  
- Handles local push buttons and buzzer

#### Main GPIO Pin Mapping

| Function | GPIO | Notes |
|-----------|------|-------|
| SDI (Data) | 14 | Shift register serial data |
| SCLK (Clock) | 15 | Shift clock |
| LOAD (Latch) | 13 | Latch enable |
| Red LED | 28 | Shows Red team serving |
| Yellow LED | 5 | Shows Yellow team serving |
| Red Button | 26 | Local red team control |
| Yellow Button | 7 | Local yellow team control |
| Buzzer (PWM) | 9 | Passive piezo buzzer |

---

### **ESP-01 Wireless Button Module**

**Language:** Arduino C++  
**File:** `esp_button.ino`

#### Responsibilities
- Connects to Pico W access point  
- Sends UDP messages (`"r"`, `"rb"`, `"y"`, `"yb"`)  
- Differentiates **short press (<2 s)** and **long press (>2 s)**  

#### GPIO Pin Mapping (ESP-01)

| Function | GPIO | Direction | Notes |
|-----------|------|------------|-------|
| Button | 2 | Input (with `INPUT_PULLUP`) | Grounded when pressed |
| LED (optional) | 1 | Output | Blinks when signal sent |
| VCC | — | 3.3 V | Do not exceed 3.3 V |
| GND | — | Ground | Common with button |
| CH_PD (EN) | — | Pull HIGH to 3.3 V | Enables ESP module |

---

## Hardware Connections

### **Raspberry Pi Pico W + Display**

| Component | Connection |
|------------|-------------|
| 74HC595 (x4) | Data = GP14, Clock = GP15, Latch = GP13 |
| Display | 4-digit, common-anode (active-low logic) |
| LEDs | Red = GP28, Yellow = GP5 (330 Ω resistor to GND) |
| Buttons | Red = GP26 → GND, Yellow = GP7 → GND |
| Buzzer | GP9 → 100 Ω → passive buzzer → GND |
| Power | USB 5 V or regulated 3.3 V for logic |
| Ground | Common GND across all components |

> Tip: Use **74HCT595 (5 V tolerant)** if powering the display at 5 V.

---

### **ESP-01 Module Wiring**

| Connection | Wire To |
|-------------|----------|
| **VCC** | +3.3 V |
| **GND** | GND |
| **CH_PD / EN** | +3.3 V |
| **GPIO2** | Button → GND (when pressed) |

> Power the ESP-01 from a **stable 3.3 V regulator** (e.g., AMS1117-3.3). It draws up to **300 mA** during Wi-Fi transmission. (I do not have a regulator, it works fine for now, but please purchase one just to be safe)

---

##Power Options

| Component | Voltage | Source |
|------------|----------|--------|
| Pico W + Logic | 5 V or 3.3 V | USB or regulated supply |
| ESP-01 | 3.3 V | Li-ion + AMS1117 or LDO |
| Display | 3.3 V (dim) or 5 V (bright) | Same ground reference |

Always connect **all grounds together**.

---

##Operation

1. Power on the **Pico W** — it creates a Wi-Fi AP:  
   **SSID:** `PingPongAP`  
   **Password:** `12P1ngP0ng21`  
   **IP:** `192.168.4.1`

2. Power the **ESP-01 modules** — they connect automatically to this AP (aprox 2-3 seconds to connect).

3. When a button is pressed:
   - Short press → Add 1 point to team  
   - Long press (>2 s) → Subtract 1 point

4. The Pico updates:
   - 7-segment display  
   - Serving LED  
   - Buzzer tone (melody for +, reversed for -)

5. When a team reaches 11 (or wins by 2 after deuce), a victory message displays.

---

## Showcase Pictures

![Showcase](pictures/4295dd31-0ba1-4770-a513-5647a113f443.jpg)