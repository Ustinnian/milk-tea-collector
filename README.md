\# 🧋 Milk Tea Collector

> A colorful Python puzzle game built with \*\*pygame\*\*, where players collect and pour milk tea colors into bottles to match the target bags!



---

\## 🎮 Game Description

\*\*Milk Tea Collector\*\* is a casual puzzle game combining logic, timing, and creativity.  

Players must strategically fill bottles with the correct colors to complete the milk tea bags before the time runs out.  

The game features two levels of increasing difficulty and dynamic visual feedback.



---

\## 🧱 Features

\- 🧩 Two levels with progressive difficulty  

\- 🎨 2D graphics rendered using \*\*pygame\*\*  

\- ⏱️ Level 2 includes a real-time countdown timer  

\- 📊 Progress bar showing your completion rate  

\- 🧠 Smart logic system for success/failure evaluation  

\- 🧺 Dynamic milk tea bag color updates  

\- 💾 (Optional) File I/O support for saving progress  



---

\## 🕹️ How to Play

1️⃣ Click on the bottles on the \*\*right\*\* to pour colors into the \*\*empty bottles\*\* on the left.  

2️⃣ Match the color with one of the milk tea bags at the top.  

3️⃣ When a bottle is filled and matches a bag color, it will be automatically packed.  

4️⃣ Clear all bottles to win!  

⚠️ If both empty bottles contain wrong colors, the game will end.



---

\## 🧩 Technical Overview

| Concept | Description |

|----------|-------------|

| \*\*External Library\*\* | Uses `pygame` for GUI rendering, animations, and event handling. |

| \*\*Flow Control (Week 8)\*\* | Complex conditional logic in `\_evaluate\_end\_states()` manages win/loss states. |

| \*\*File I/O (Week 9)\*\* | (Optional) Save and load progress via `progress.txt`. |

| \*\*Testing (Week 10)\*\* | Game logic automatically validates success/failure after each move. |

| \*\*Multi-dimensional Lists (Week 12)\*\* | Each bottle is represented as a list of stacked color layers. |

| \*\*Recursion (Week 11)\*\* | Not required — the game uses iterative logic for simplicity. |



---

\## 🚀 How to Run

Make sure you have \*\*Python 3.9+\*\* and \*\*pygame\*\* installed:

```bash

pip install pygame

python water\_truck\_collector.py

"# milk-tea-collector" 
