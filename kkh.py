import threading
import datetime
from socket import *
from customtkinter import *

set_appearance_mode("dark")


class MainWindow(CTk):
    def __init__(self):
        super().__init__()

        self.title("Мессенджер logika")
        self.geometry("1000x650")
        self.configure(fg_color="#1A1A1B")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.menu_min_w = 60
        self.menu_max_w = 220
        self.current_menu_w = self.menu_min_w
        self.is_menu_open = False
        self.username = "Artem"

        # --- ЛІВА ПАНЕЛЬ ---
        self.side_menu = CTkFrame(
            self,
            width=self.menu_min_w,
            corner_radius=0,
            fg_color="#252526",
            border_color="#333333",
            border_width=1
        )
        self.side_menu.grid(row=0, column=0, sticky="nsew")
        self.side_menu.grid_propagate(False)

        self.toggle_btn = CTkButton(
            self.side_menu,
            text="☰",
            width=40,
            height=40,
            fg_color="transparent",
            hover_color="#3E3E3E",
            text_color="#2FA572",
            font=("Arial", 20, "bold"),
            command=self.toggle_menu
        )
        self.toggle_btn.place(relx=0.5, y=30, anchor="center")

        self.menu_content = CTkFrame(self.side_menu, fg_color="transparent")

        # --- ПРАВА ПАНЕЛЬ (ЧАТ) ---
        self.chat_container = CTkFrame(self, fg_color="transparent")
        self.chat_container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.chat_container.grid_columnconfigure(0, weight=1)
        self.chat_container.grid_rowconfigure(0, weight=1)

        self.chat_field = CTkTextbox(
            self.chat_container,
            font=("Segoe UI", 15),
            fg_color="#2D2D30",
            border_color="#3F3F46",
            border_width=1,
            text_color="#E1E1E1",
            state="disabled",
            corner_radius=15
        )
        self.chat_field.grid(row=0, column=0, columnspan=2, sticky="nsew", pady=(0, 15))

        self.message_entry = CTkEntry(
            self.chat_container,
            placeholder_text="Напишіть повідомлення...",
            height=50,
            fg_color="#333337",
            border_color="#454545",
            corner_radius=10
        )
        self.message_entry.grid(row=1, column=0, sticky="ew", padx=(0, 10))

        # ENTER для відправки
        self.message_entry.bind("<Return>", lambda e: self.send_message())

        self.send_btn = CTkButton(
            self.chat_container,
            text="➤",
            width=60,
            height=50,
            fg_color="#2FA572",
            hover_color="#26835B",
            corner_radius=10,
            command=self.send_message
        )
        self.send_btn.grid(row=1, column=1, sticky="e")

        self.init_network()

    def add_msg(self, text):
        self.chat_field.configure(state="normal")
        time_now = datetime.datetime.now().strftime("%H:%M:%S")
        self.chat_field.insert("end", f"[{time_now}] {text}\n")
        self.chat_field.see("end")
        self.chat_field.configure(state="disabled")

    def toggle_menu(self):
        if not self.is_menu_open:
            self.animate_menu(self.menu_max_w)
            self.toggle_btn.configure(text="✕", text_color="#FF5F5F")
            self.show_menu_widgets()
        else:
            self.hide_menu_widgets()
            self.animate_menu(self.menu_min_w)
            self.toggle_btn.configure(text="☰", text_color="#2FA572")

        self.is_menu_open = not self.is_menu_open

    def animate_menu(self, target_w):
        step = 25

        if self.current_menu_w < target_w:
            self.current_menu_w += step
            if self.current_menu_w > target_w:
                self.current_menu_w = target_w

        elif self.current_menu_w > target_w:
            self.current_menu_w -= step
            if self.current_menu_w < target_w:
                self.current_menu_w = target_w

        self.side_menu.configure(width=self.current_menu_w)

        if self.current_menu_w != target_w:
            self.after(10, lambda: self.animate_menu(target_w))

    def show_menu_widgets(self):
        self.menu_content.place(x=10, y=90, relwidth=0.9, relheight=0.8)

        title = CTkLabel(
            self.menu_content,
            text="ПРОФІЛЬ",
            font=("Arial", 16, "bold"),
            text_color="#AAAAAA"
        )
        title.pack(pady=(10, 20))

        self.name_in = CTkEntry(self.menu_content, placeholder_text="Ім'я")
        self.name_in.pack(fill="x", padx=10, pady=5)
        self.name_in.insert(0, self.username)

        save = CTkButton(
            self.menu_content,
            text="ЗБЕРЕГТИ",
            fg_color="#3E3E3E",
            hover_color="#505050",
            command=self.save_name
        )
        save.pack(pady=20, padx=10, fill="x")

    def hide_menu_widgets(self):
        for w in self.menu_content.winfo_children():
            w.destroy()
        self.menu_content.place_forget()

    def save_name(self):
        self.username = self.name_in.get()
        self.add_msg(f"🔵 Система: Нік змінено на [{self.username}]")

    def send_message(self):
        msg = self.message_entry.get().strip()

        if msg:
            self.add_msg(f"Я: {msg}")
            self.message_entry.delete(0, "end")

            try:
                self.sock.send(f"TEXT@{self.username}@{msg}\n".encode())
            except:
                pass

    def init_network(self):
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.settimeout(0.5)
            self.sock.connect(('localhost', 8080))
            self.sock.settimeout(None)

            threading.Thread(target=self.recv, daemon=True).start()

        except:
            self.add_msg("🔴 Система: Офлайн режим")

    def recv(self):
        while True:
            try:
                d = self.sock.recv(1024).decode()

                if d:
                    self.after(0, lambda: self.add_msg(d))

            except:
                break


if __name__ == "__main__":
    app = MainWindow()
    app.mainloop()