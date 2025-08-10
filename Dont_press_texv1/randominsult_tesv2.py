import tkinter as tk
from tkinter import simpledialog, messagebox
import random
import sys
import os
import json

class DontClickMeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Don't Click Me")

        self.round_count = self.load_round_count()
        self.current_game_name = f"new_game +{self.round_count}" if self.round_count > 0 else "new_game"

        self.click_count = 0
        self.max_frustration = 40
        self.ultimatum_trigger = self.max_frustration + 20  # 60 clicks
        self.chances_left = 3
        self.early_quit_logged = False
        self.button_disabled = False

        self.random_events_enabled = True

        # Track which events have triggered this round (except egg)
        self.events_triggered = {
            "qte": False,
            "math": False,
            "pause": False,
            # input/egg allowed multiple times, so not tracked here
        }

       # Responses per frustration level
        self.response_tiers = {
            1: [
                "I told you, don't click me!",
                "Seriously? Stop clicking!",
                "Are you addicted or what?",
                "You just can't resist, huh?",
                "Why do you keep clicking me?",
                "Alright, one more click won't hurt...",
                "Oops! You clicked me again!",
                "Clicking me won’t solve your problems.",
                "This button knows your secrets.",
                "Keep clicking, maybe something will happen...",
                # Added:
                "Maybe try clicking something else?",
                "You’re persistent, I’ll give you that.",
                "Clicks, clicks, clicks... nonstop.",
                "How many clicks does it take to get bored?",
                "Tick-tock, the clicks keep coming.",
                "The button awaits your next move.",
                "I’m here all day if you want to keep going.",
                "Just one more? Or ten more?",
                "Don’t blame me for your boredom.",
                "Click-click, tapping endlessly."
            ],
            2: [
                "Click once more, if you dare...",
                "Stop it! You're making me dizzy.",
                "You're not getting a prize for this, you know.",
                "Still here? Really?",
                "You're testing my patience...",
                "Clicking again? Wow.",
                "What do you expect to happen?",
                "I'm losing my temper here.",
                "Why. Are. You. Still. Clicking.",
                "This is getting ridiculous!",
                # Added:
                "You’ve got some serious finger stamina.",
                "Don't you have anything better to do?",
                "I might start charging you by the click.",
                "Clicks? I’m getting a headache.",
                "You're like a broken record.",
                "Ever heard of moderation?",
                "At this point, I’m impressed... and annoyed.",
                "Keep going, I'll be here.",
                "Do you really think this is fun?",
                "Patience is a virtue. You're lacking it."
            ],
            3: [
                "Do you just like being annoying?",
                "You must be fun at parties.",
                "You're basically talking to a wall now.",
                "Congratulations, you're the reason we can't have nice things.",
                "What part of *Don't Click Me* was unclear?",
                "I'm filing a complaint with the Button Abuse Bureau.",
                "You need a new hobby.",
                "You must be REALLY bored.",
                "Still clicking? How very original.",
                "I’ve run out of sarcasm. You win. Or lose. I’m not sure anymore.",
                # Added:
                "My circuits are about to fry.",
                "Are you trying to break me?",
                "You’re relentless and slightly terrifying.",
                "This is borderline harassment.",
                "I'm counting down to meltdown.",
                "You could have better things to do, right?",
                "Clicking isn’t going to fix your life.",
                "I'm tempted to self-destruct.",
                "You’ve officially crossed the line.",
                "I’m uninstalling myself mentally."
            ]
        }

        self.ultimatums = [
            "I've had enough. Stop clicking or I'm leaving.",
            "Seriously. Stop now. You’ve been warned.",
            "This is your final warning. Click again and it’s over.",
            "You’ve pushed me too far. One more click and I walk.",
            "STOP. This is your last chance before I shut down."
        ]

        self.return_messages = [
            "Ugh. You again?", "Didn’t I tell you to stop?", "Back so soon? Why?", "Not you again...",
            "I thought we were done with this.", "Round two? Seriously?", "Here we go again...",
            "You're persistent. I'll give you that.", "Sigh... fine. One more time.", "What now?!"
        ]

        self.button = tk.Button(root, text="Don't Click Me", font=("Arial", 16),
                                padx=20, pady=10, command=self.on_button_click)
        self.button.pack(padx=30, pady=30)

        if self.round_count > 0:
            for _ in range(self.round_count):
                msg = random.choice(self.return_messages)
                self.show_timed_popup("...", msg, vibration_level=3)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # --- File I/O ---
    def load_round_count(self):
        try:
            with open("round_count.txt", "r") as f:
                return int(f.read().strip())
        except:
            return 0

    def save_round_count(self):
        with open("round_count.txt", "w") as f:
            f.write(str(self.round_count))

    def log_round_event(self, event_type):
        with open("round_log.txt", "a") as f:
            f.write(f"Round {self.round_count} - {event_type}\n")

    # --- Events ---
    def on_close(self):
        if self.click_count < self.ultimatum_trigger and not self.early_quit_logged:
            self.log_round_event("early_quit")
            self.early_quit_logged = True
        self.root.destroy()
        sys.exit()

    def on_button_click(self):
        if self.button_disabled:
            # Ignore clicks during pause event
            return

        self.click_count += 1

        # Check for ultimatum
        if self.click_count >= self.ultimatum_trigger:
            if self.chances_left > 0:
                msg = random.choice(self.ultimatums)
                self.show_timed_popup("Ultimatum", msg, vibration_level=3)
                self.chances_left -= 1
                if self.chances_left == 0:
                    self.force_close_due_to_abuse()
            else:
                self.force_close_due_to_abuse()
            return

        # Handle random events if enabled
        if self.random_events_enabled:
            possible_events = []
            if not self.events_triggered["qte"]:
                possible_events.append("qte")
            if not self.events_triggered["math"]:
                possible_events.append("math")
            if not self.events_triggered["pause"]:
                possible_events.append("pause")

            # Input/egg can happen anytime, so always included as option
            possible_events.append("input")

            # Random chance to trigger an event each click (e.g. 20%)
            if possible_events and random.random() < 0.2:
                event = random.choice(possible_events)
                if event == "qte":
                    self.events_triggered["qte"] = True
                    self.quick_time_event()
                    return
                elif event == "math":
                    self.events_triggered["math"] = True
                    self.math_puzzle()
                    return
                elif event == "pause":
                    self.events_triggered["pause"] = True
                    self.pause_event()
                    return
                elif event == "input":
                    self.input_reason()
                    return

        # Normal response otherwise
        msg = self.get_unique_response()
        vibration = self.get_vibration_for_clicks()
        self.show_timed_popup("Don't Click Me", msg, vibration_level=vibration)

    # --- Events implementations ---
    def quick_time_event(self):
        self.show_timed_popup("Quick Time Event!", "Press the spacebar within 3 seconds!", vibration_level=2)
        self.qte_success = False

        def on_space(event):
            self.qte_success = True
            self.show_timed_popup("Success!", "You pressed space in time!", vibration_level=1)
            self.root.unbind('<space>')

        self.root.bind('<space>', on_space)

        def check_qte():
            if not self.qte_success:
                self.show_timed_popup("Fail!", "You missed it!", vibration_level=3)
                self.root.unbind('<space>')
            # else success message already shown

        self.root.after(3000, check_qte)

    def math_puzzle(self):
        a = random.randint(1, 10)
        b = random.randint(1, 10)
        answer = a + b

        user_answer = simpledialog.askinteger("Math Puzzle", f"What is {a} + {b}?")
        if user_answer == answer:
            self.show_timed_popup("Correct!", "Good job!", vibration_level=1)
        else:
            self.show_timed_popup("Wrong!", f"The answer was {answer}.", vibration_level=3)

    def input_reason(self):
        reason = simpledialog.askstring("Tell me", "Why do you keep clicking this button?")
        if reason and reason.strip():
            self.save_reason_to_json(reason.strip())
            self.show_timed_popup("Thanks!", "Thanks for sharing! I might ask you about this later.", vibration_level=1)
        else:
            self.show_timed_popup("Hmm...", "You didn't tell me anything... I'll ask later anyway.", vibration_level=2)

    def save_reason_to_json(self, reason):
        filename = "click_reasons.json"
        data = []

        if os.path.exists(filename):
            with open(filename, "r") as f:
                try:
                    data = json.load(f)
                except:
                    data = []

        data.append(reason)

        with open(filename, "w") as f:
            json.dump(data, f, indent=2)

    def pause_event(self):
        self.button_disabled = True
        self.button.config(state="disabled")
        self.show_timed_popup("Pause", "I need a break give me a minute to catch my breath", vibration_level=1)

        def reenable_button():
            self.button_disabled = False
            self.button.config(state="normal")
            self.show_timed_popup("Back!", "I'm ready again!", vibration_level=1)

        self.root.after(60000, reenable_button)  # 60 seconds pause

    # --- Responses and vibration ---

    def get_vibration_for_clicks(self):
        if self.click_count >= 40:
            return 5
        elif self.click_count >= 20:
            return 3
        else:
            return 1

    def get_unique_response(self):
        if self.click_count >= 40:
            tier = 3
        elif self.click_count >= 20:
            tier = 2
        else:
            tier = 1
        if not hasattr(self, "_last_response"):
            self._last_response = None
        available = [r for r in self.response_tiers[tier] if r != self._last_response]
        response = random.choice(available)
        self._last_response = response
        return response

    # --- Force close ---

    def force_close_due_to_abuse(self):
        self.log_round_event("forced_close")
        self.round_count += 1
        self.save_round_count()
        self.show_timed_popup("Goodbye!", "I'm done. Closing now.", vibration_level=5)
        self.root.after(2000, self.force_close_app)

    def force_close_app(self):
        try:
            self.root.destroy()
        except:
            pass
        sys.exit()

    # --- Custom popup with vibration and colored title bar ---

    def show_timed_popup(self, title, message, timeout=60000, vibration_level=1):
        popup = tk.Toplevel(self.root)
        popup.overrideredirect(True)
        popup.geometry("320x160")
        popup.attributes("-topmost", True)

        # Color for ultimatum override
        if title == "Ultimatum":
            bar_color = "#000000"  # black
        else:
            if vibration_level >= 4:
                bar_color = "#d32f2f"  # red
            elif vibration_level >= 2:
                bar_color = "#f57c00"  # orange
            else:
                bar_color = "#388e3c"  # green

        title_bar = tk.Frame(popup, bg=bar_color, relief="raised", height=28)
        title_bar.pack(fill="x")

        title_label = tk.Label(title_bar, text=title, fg="white", bg=bar_color,
                               font=("Arial", 10, "bold"))
        title_label.pack(side="left", padx=8)

        close_btn = tk.Button(title_bar, text="✕", font=("Arial", 10), fg="white", bg=bar_color,
                              relief="flat", command=popup.destroy, activebackground=bar_color)
        close_btn.pack(side="right", padx=8)

        content_frame = tk.Frame(popup, bg="white", bd=2, relief="solid")
        content_frame.pack(expand=True, fill="both")

        label = tk.Label(content_frame, text=message, font=("Arial", 12), wraplength=280,
                         justify="center", bg="white")
        label.pack(expand=True, padx=20, pady=15)

        dismiss = tk.Button(content_frame, text="Close", command=popup.destroy)
        dismiss.pack(pady=(0, 10))

        # Drag support for fake title bar
        def start_move(event):
            popup.x = event.x
            popup.y = event.y

        def do_move(event):
            x = popup.winfo_pointerx() - popup.x
            y = popup.winfo_pointery() - popup.y
            popup.geometry(f"+{x}+{y}")

        title_bar.bind("<ButtonPress-1>", start_move)
        title_bar.bind("<B1-Motion>", do_move)

        # Random position on screen
        popup.update_idletasks()
        w, h = 320, 160
        sw = popup.winfo_screenwidth()
        sh = popup.winfo_screenheight()

        max_x = sw - w
        max_y = sh - h

        rand_x = random.randint(0, max_x)
        rand_y = random.randint(0, max_y)

        popup.geometry(f"{w}x{h}+{rand_x}+{rand_y}")

        def vibrate(cycle=0):
            max_cycles = vibration_level * 10
            intensity = vibration_level * 3
            if cycle >= max_cycles:
                popup.geometry(f"{w}x{h}+{rand_x}+{rand_y}")
                return
            offset_x = random.randint(-intensity, intensity)
            offset_y = random.randint(-intensity, intensity)
            popup.geometry(f"{w}x{h}+{rand_x + offset_x}+{rand_y + offset_y}")
            popup.after(25, lambda: vibrate(cycle + 1))

        vibrate()
        # popup.grab_set()  # Removed to keep main window clickable

        popup.after(timeout, popup.destroy)


if __name__ == "__main__":
    root = tk.Tk()
    app = DontClickMeApp(root)
    root.mainloop()
