import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
import json
import os

# --- KONFIGURACJA ---
ctk.set_appearance_mode("System")
ACCENT_BLUE = "#0067c0"

STATUS_COLORS = {
    "DO ZROBIENIA": {"bg": ("#f0f0f0", "#2b2b2b"), "text": ("black", "white"), "check": False},
    "W TOKU": {"bg": ("#fff4e5", "#4d3a00"), "text": ("black", "#ffcc00"), "check": False},
    "GOTOWE": {"bg": ("#e6ffed", "#1e3a21"), "text": ("black", "#90ee90"), "check": True}
}

class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Ustawienia")
        self.geometry("400x350")
        
        # FIX: Poprawne zamykanie okna
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.after(100, self.lift)
        self.attributes("-topmost", True)
        
        ctk.CTkLabel(self, text="Ustawienia wyglądu", font=("Segoe UI Variable Display", 20, "bold")).pack(pady=(25, 20))
        
        self.appearance_mode = ctk.CTkOptionMenu(self, values=["System", "Dark", "Light"], 
                                               command=lambda m: ctk.set_appearance_mode(m))
        self.appearance_mode.pack(pady=10)
        self.appearance_mode.set(ctk.get_appearance_mode())

        ctk.CTkButton(self, text="Zamknij", command=self.destroy).pack(pady=20)

class NoteWindow(ctk.CTkToplevel):
    def __init__(self, master, current_title, current_note, save_callback):
        super().__init__(master)
        self.title("Edycja zadania")
        self.geometry("450x500")
        self.save_callback = save_callback
        
        # FIX: Poprawne zamykanie okna
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.after(100, self.lift)
        self.attributes("-topmost", True)
        
        # Nazwa zadania
        ctk.CTkLabel(self, text="Nazwa zadania:", font=("Segoe UI", 13, "bold")).pack(pady=(20, 0), padx=25, anchor="w")
        self.title_entry = ctk.CTkEntry(self, font=("Segoe UI", 14))
        self.title_entry.pack(fill="x", padx=25, pady=(5, 15))
        self.title_entry.insert(0, current_title)

        # Notatka
        ctk.CTkLabel(self, text="Opis:", font=("Segoe UI", 13, "bold")).pack(padx=25, anchor="w")
        self.textbox = ctk.CTkTextbox(self, font=("Segoe UI", 13), border_width=1)
        self.textbox.pack(expand=True, fill="both", padx=25, pady=(5, 15))
        self.textbox.insert("1.0", current_note)
        
        btn_f = ctk.CTkFrame(self, fg_color="transparent")
        btn_f.pack(fill="x", pady=20)

        ctk.CTkButton(btn_f, text="Anuluj", fg_color="transparent", border_width=1, 
                     command=self.destroy, width=100).pack(side="left", padx=(25, 10))
        
        ctk.CTkButton(btn_f, text="Zapisz zmiany", fg_color=ACCENT_BLUE, 
                     command=self.save_and_close).pack(side="right", padx=(10, 25), expand=True, fill="x")

    def save_and_close(self):
        new_title = self.title_entry.get().strip() or "Bez nazwy"
        new_note = self.textbox.get("1.0", "end-1c")
        self.save_callback(new_title, new_note)
        self.destroy()

class TodoApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Tasks Dashboard Pro")
        self.geometry("1100x700")
        
        # FIX: Główne okno też musi reagować na krzyżyk
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.data_file = "todo_v14.json"
        self.app_data = self.load_data()
        self.todo_data = self.app_data.get("lists", {"Główna": []})
        self.global_notes = self.app_data.get("global_notes", "")

        self.setup_layout()
        self.init_tabs()

    def setup_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # SIDEBAR
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="Notes", font=("Segoe UI", 20, "bold"), 
                     text_color=ACCENT_BLUE).pack(pady=(30, 10), padx=20, anchor="w")
        
        self.notes_area = ctk.CTkTextbox(self.sidebar, fg_color="transparent")
        self.notes_area.pack(expand=True, fill="both", padx=15, pady=15)
        self.notes_area.insert("1.0", self.global_notes)
        self.notes_area.bind("<KeyRelease>", lambda e: self.save_data())

        ctk.CTkButton(self.sidebar, text="⚙ Ustawienia", fg_color="transparent", 
                     command=self.open_settings).pack(side="bottom", fill="x", padx=10, pady=10)

        # CONTENT
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=30, pady=20)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self.content, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        self.new_tab_entry = ctk.CTkEntry(header, placeholder_text="Nowa lista...", height=40)
        self.new_tab_entry.pack(side="left", expand=True, fill="x", padx=(0, 10))
        
        ctk.CTkButton(header, text="+", width=40, height=40, command=self.add_new_tab).pack(side="left")

        self.tabview = ctk.CTkTabview(self.content)
        self.tabview.grid(row=1, column=0, sticky="nsew")

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except: pass
        return {"lists": {"Główna": []}, "global_notes": ""}

    def save_data(self):
        self.global_notes = self.notes_area.get("1.0", "end-1c")
        data_to_save = {"lists": self.todo_data, "global_notes": self.global_notes}
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(data_to_save, f, ensure_ascii=False, indent=4)

    def on_closing(self):
        self.save_data()
        self.destroy()

    def open_settings(self):
        SettingsWindow(self)

    def init_tabs(self):
        for tab_name in self.todo_data.keys():
            self.create_tab_content(tab_name)

    def add_new_tab(self):
        name = self.new_tab_entry.get().strip()
        if name and name not in self.todo_data:
            self.todo_data[name] = []
            self.create_tab_content(name)
            self.tabview.set(name)
            self.new_tab_entry.delete(0, 'end')
            self.save_data()

    def create_tab_content(self, name):
        tab = self.tabview.add(name)
        
        input_f = ctk.CTkFrame(tab, fg_color="transparent")
        input_f.pack(fill="x", padx=20, pady=15)

        e = ctk.CTkEntry(input_f, placeholder_text="Co trzeba zrobić?", height=45)
        e.pack(side="left", expand=True, fill="x", padx=(0, 10))

        def add_task(event=None):
            val = e.get().strip()
            if val:
                self.todo_data[name].append({"task": val, "note": "", "status": "DO ZROBIENIA"})
                self.render_tasks(sf, name)
                e.delete(0, 'end')
                self.save_data()

        ctk.CTkButton(input_f, text="Dodaj", width=80, command=add_task).pack(side="right")
        e.bind("<Return>", add_task)

        sf = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        sf.pack(fill="both", expand=True, padx=10, pady=5)
        self.render_tasks(sf, name)

    def render_tasks(self, frame, list_name):
        for widget in frame.winfo_children(): widget.destroy()
        
        for idx, item in enumerate(self.todo_data[list_name]):
            st = item["status"]
            style = STATUS_COLORS.get(st, STATUS_COLORS["DO ZROBIENIA"])

            card = ctk.CTkFrame(frame, corner_radius=10, height=70, fg_color=style["bg"])
            card.pack(fill="x", pady=4, padx=5)
            card.pack_propagate(False)

            # Checkbox
            check_var = tk.BooleanVar(value=style["check"])
            ctk.CTkCheckBox(card, text="", variable=check_var, width=20, 
                           command=lambda n=list_name, i=idx, f=frame: self.toggle_check(n, i, f)).pack(side="left", padx=15)

            # Text area
            txt_f = ctk.CTkFrame(card, fg_color="transparent")
            txt_f.pack(side="left", fill="both", expand=True)
            
            ctk.CTkLabel(txt_f, text=item["task"], font=("Segoe UI", 13, "bold"), text_color=style["text"], anchor="w").pack(fill="x", pady=(10, 0))
            
            # Actions
            act_f = ctk.CTkFrame(card, fg_color="transparent")
            act_f.pack(side="right", padx=10)

            ctk.CTkButton(act_f, text=st, width=90, height=24, corner_radius=12,
                         command=lambda n=list_name, i=idx, f=frame: self.cycle_status(n, i, f)).pack(side="left", padx=5)

            ctk.CTkButton(act_f, text="✎", width=28, height=28, fg_color=("gray70", "#3d3d3d"),
                         command=lambda n=list_name, i=idx, f=frame: self.open_editor(n, i, f)).pack(side="left", padx=2)
            
            ctk.CTkButton(act_f, text="✕", width=28, height=28, fg_color="transparent", hover_color="red",
                         command=lambda n=list_name, i=idx, f=frame: self.delete_task(n, i, f)).pack(side="left", padx=2)

    def toggle_check(self, list_name, index, frame):
        curr = self.todo_data[list_name][index]["status"]
        self.todo_data[list_name][index]["status"] = "GOTOWE" if curr != "GOTOWE" else "DO ZROBIENIA"
        self.render_tasks(frame, list_name)
        self.save_data()

    def cycle_status(self, list_name, index, frame):
        order = ["DO ZROBIENIA", "W TOKU", "GOTOWE"]
        curr = self.todo_data[list_name][index]["status"]
        self.todo_data[list_name][index]["status"] = order[(order.index(curr) + 1) % len(order)]
        self.render_tasks(frame, list_name)
        self.save_data()

    def open_editor(self, list_name, index, frame):
        it = self.todo_data[list_name][index]
        def save(t, n):
            self.todo_data[list_name][index].update({"task": t, "note": n})
            self.render_tasks(frame, list_name)
            self.save_data()
        NoteWindow(self, it["task"], it["note"], save)

    def delete_task(self, list_name, index, frame):
        self.todo_data[list_name].pop(index)
        self.render_tasks(frame, list_name)
        self.save_data()

if __name__ == "__main__":
    app = TodoApp()
    app.mainloop()