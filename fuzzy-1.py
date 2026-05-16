import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import customtkinter as ctk
import tkinter as tk

fabric = ctrl.Antecedent(np.arange(0, 11, 1), 'fabric')
fabric['delicate'] = fuzz.trimf(fabric.universe, [0, 0, 5])
fabric['normal']   = fuzz.trimf(fabric.universe, [0, 5, 10])
fabric['heavy']    = fuzz.trimf(fabric.universe, [5, 10, 10])

load = ctrl.Antecedent(np.arange(0, 11, 1), 'load')
load['small']  = fuzz.trimf(load.universe, [0, 0, 5])
load['medium'] = fuzz.trimf(load.universe, [3, 5, 7])
load['large']  = fuzz.trimf(load.universe, [5, 10, 10])

dirt = ctrl.Antecedent(np.arange(0, 101, 1), 'dirt')
dirt['low']    = fuzz.trimf(dirt.universe, [0, 0, 50])
dirt['medium'] = fuzz.trimf(dirt.universe, [25, 50, 75])
dirt['high']   = fuzz.trimf(dirt.universe, [50, 100, 100])

wash_time = ctrl.Consequent(np.arange(0, 111, 1), 'wash_time')
wash_time['short']  = fuzz.trimf(wash_time.universe, [0,  0,  40])
wash_time['medium'] = fuzz.trimf(wash_time.universe, [20, 55, 90])
wash_time['long']   = fuzz.trimf(wash_time.universe, [70, 110, 110])

water_level = ctrl.Consequent(np.arange(0, 101, 1), 'water_level')
water_level['low']    = fuzz.trimf(water_level.universe, [0,  0,  40])
water_level['medium'] = fuzz.trimf(water_level.universe, [20, 50, 80])
water_level['high']   = fuzz.trimf(water_level.universe, [60, 100, 100])

rules = [
    ctrl.Rule(load['small'] & dirt['low'],    [wash_time['short'],  water_level['low']]),
    ctrl.Rule(load['small'] & dirt['medium'], [wash_time['medium'], water_level['medium']]),
    ctrl.Rule(load['small'] & dirt['high'],   [wash_time['long'],   water_level['medium']]),

    ctrl.Rule(load['medium'] & dirt['low'],    [wash_time['medium'], water_level['medium']]),
    ctrl.Rule(load['medium'] & dirt['medium'], [wash_time['long'],   water_level['medium']]),
    ctrl.Rule(load['medium'] & dirt['high'],   [wash_time['long'],   water_level['high']]),

    ctrl.Rule(load['large'] & dirt['low'],    [wash_time['medium'], water_level['high']]),
    ctrl.Rule(load['large'] & dirt['medium'], [wash_time['long'],   water_level['high']]),
    ctrl.Rule(load['large'] & dirt['high'],   [wash_time['long'],   water_level['high']]),
]

washing_ctrl = ctrl.ControlSystem(rules)
washing_sim = ctrl.ControlSystemSimulation(washing_ctrl)

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class SmartLaundryApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Smart Laundry Pro")
        self.geometry("850x650")
        self.configure(fg_color="#F2F4F7")

        self.val_labels = {}
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)

        self.left_card = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=25)
        self.left_card.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        self.c_w, self.c_h = 210, 440
        self.y_top, self.y_bot = 80, 380
        self.bar_x, self.bar_w = 85, 70

        self.canvas_water = tk.Canvas(self.left_card, width=self.c_w, height=self.c_h, bg="#FFFFFF", highlightthickness=0)
        self.canvas_water.pack(pady=10, expand=True)
        self.canvas_water.create_text(self.bar_x, 25, text="Water Volume", font=("Impact", 24), fill="#2D3748")
        self.canvas_water.create_line(self.bar_x, self.y_top, self.bar_x, self.y_bot, width=self.bar_w, capstyle=tk.ROUND, fill="#E5E9F0")

        self.water_fill = self.canvas_water.create_line(self.bar_x, self.y_bot, self.bar_x, self.y_bot, width=self.bar_w, capstyle=tk.ROUND, fill="#007AFF")

        font_scale = ("Arial", 12, "bold")
        color_scale = "#9DA4AE"
        text_x = self.bar_x + 60
        self.canvas_water.create_text(text_x, self.y_top, text="HIGH", anchor="w", font=font_scale, fill=color_scale)
        self.canvas_water.create_text(text_x, (self.y_top + self.y_bot)/2, text="MEDIUM", anchor="w", font=font_scale, fill=color_scale)
        self.canvas_water.create_text(text_x, self.y_bot, text="LOW", anchor="w", font=font_scale, fill=color_scale)

        self.r = 38
        self.water_knob = self.canvas_water.create_oval(self.bar_x-self.r, self.y_bot-self.r, self.bar_x+self.r, self.y_bot+self.r, fill="#FFFFFF", outline="#D1D5DB", width=1)
        self.water_text = self.canvas_water.create_text(self.bar_x, self.y_bot, text="LOW", font=("Arial", 13, "bold"), fill="#007AFF")

        self.right_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.right_frame.grid(row=0, column=1, padx=(0, 20), pady=20, sticky="nsew")

        ctk.CTkLabel(self.right_frame, text="Fuzzy Washing", font=("Impact", 36)).pack(anchor="w")
        ctk.CTkLabel(self.right_frame, text="Smart fuzzy washing control", font=("Arial", 16), text_color="#6C757D").pack(anchor="w", pady=(0, 25))

        self.fabric_s = self.create_input_card("Fabric Type", "fabric", 0, 10, 7, ("Delicate", "Normal", "Heavy"))
        self.load_s   = self.create_input_card("Load Size", "load", 0, 10, 8, ("Small", "Medium", "Large"))
        self.dirt_s   = self.create_input_card("Dirt Level", "dirt", 0, 100, 75, ("Low", "Medium", "High"))

        self.res_card = ctk.CTkFrame(self.right_frame, fg_color="#FFFFFF", corner_radius=25, border_width=1, border_color="#E0E5EC")
        self.res_card.pack(fill="x", pady=(15, 0))
        self.res_card.grid_columnconfigure((0, 2), weight=1)

        self.left_res = ctk.CTkFrame(self.res_card, fg_color="transparent")
        self.left_res.grid(row=0, column=0, padx=25, pady=25, sticky="nsew")
        ctk.CTkLabel(self.left_res, text="WASH TIME", font=("Arial", 13, "bold"), text_color="#8A92A6").pack(anchor="w")
        self.lbl_t_val = ctk.CTkLabel(self.left_res, text="SHORT", font=("Arial", 42, "bold"), text_color="#2D3748")
        self.lbl_t_val.pack(anchor="w", pady=(10, 0))

        ctk.CTkFrame(self.res_card, width=2, fg_color="#E2E8F0").grid(row=0, column=1, sticky="ns", pady=30)

        self.right_res = ctk.CTkFrame(self.res_card, fg_color="transparent")
        self.right_res.grid(row=0, column=2, padx=25, pady=25, sticky="nsew")
        ctk.CTkLabel(self.right_res, text="WATER LEVEL", font=("Arial", 13, "bold"), text_color="#8A92A6").pack(anchor="w")
        self.lbl_w_val = ctk.CTkLabel(self.right_res, text="LOW", font=("Arial", 42, "bold"), text_color="#007AFF")
        self.lbl_w_val.pack(anchor="w", pady=(10, 0))

        btn_size = 30
        self.is_power_on = True
        self.btn_close = ctk.CTkButton(self,
                                       text="⏻",
                                       font=("Arial", 16, "bold"),
                                       text_color="white",
                                       fg_color="#FF3B30",
                                       hover_color="#E03025",
                                       width=btn_size,
                                       height=btn_size,
                                       corner_radius=btn_size/2,
                                       command=self.toggle_power)
        self.btn_close.place(relx=0.97, rely=0.04, anchor="center")

        self.update_ui(None)

    def toggle_power(self):
        if self.is_power_on:
            self.is_power_on = False
 
            self.fabric_s.configure(state="disabled")
            self.load_s.configure(state="disabled")
            self.dirt_s.configure(state="disabled")
            self.btn_close.configure(fg_color="#34C759", hover_color="#2EAA4D")
            self.lbl_t_val.configure(text="--", text_color="#A0AEC0")
            self.lbl_w_val.configure(text="--", text_color="#A0AEC0")
            
            self.canvas_water.itemconfig(self.water_fill, fill="#E5E9F0")
            self.canvas_water.itemconfig(self.water_text, text="--", fill="#A0AEC0")
            self.canvas_water.coords(self.water_fill, self.bar_x, self.y_bot, self.bar_x, self.y_bot)
            self.canvas_water.coords(self.water_knob, self.bar_x - self.r, self.y_bot - self.r, self.bar_x + self.r, self.y_bot + self.r)
            self.canvas_water.coords(self.water_text, self.bar_x, self.y_bot)
        else:
            self.is_power_on = True

            self.fabric_s.configure(state="normal")
            self.load_s.configure(state="normal")
            self.dirt_s.configure(state="normal")
            self.btn_close.configure(fg_color="#FF3B30", hover_color="#E03025")

            self.lbl_t_val.configure(text_color="#2D3748")
            self.lbl_w_val.configure(text_color="#007AFF")
            self.canvas_water.itemconfig(self.water_fill, fill="#007AFF")
            self.canvas_water.itemconfig(self.water_text, fill="#007AFF")

            self.update_ui(None)

    def create_input_card(self, title, attr, start, end, default, labels):
        card = ctk.CTkFrame(self.right_frame, fg_color="#FFFFFF", corner_radius=15, border_width=1, border_color="#E0E5EC")
        card.pack(fill="x", pady=(0, 15)) 
        
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 0))
        ctk.CTkLabel(header, text=title, font=("Arial", 15, "bold")).pack(side="left")
        
        val_lbl = ctk.CTkLabel(header, text=str(default), font=("Arial", 16, "bold"), text_color="#007AFF")
        val_lbl.pack(side="right")
        self.val_labels[attr] = val_lbl
        
        s = ctk.CTkSlider(card, from_=start, to=end, height=25, button_length=25, number_of_steps=(end-start), button_color="white", command=self.update_ui)
        s.set(default)
        s.pack(fill="x", padx=15, pady=10)
        
        footer = ctk.CTkFrame(card, fg_color="transparent", height=20)
        footer.pack(fill="x", padx=15, pady=(0, 10))
        ctk.CTkLabel(footer, text=labels[0], font=("Arial", 11, "bold"), text_color="#9DA4AE").place(relx=0.0, rely=0.5, anchor="w")
        ctk.CTkLabel(footer, text=labels[1], font=("Arial", 11, "bold"), text_color="#9DA4AE").place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(footer, text=labels[2], font=("Arial", 11, "bold"), text_color="#9DA4AE").place(relx=1.0, rely=0.5, anchor="e")
        return s

    def update_ui(self, _):
        if not self.is_power_on:
            return

        f, l, d = self.fabric_s.get(), self.load_s.get(), self.dirt_s.get()
        self.val_labels['fabric'].configure(text=f"{f:.0f}")
        self.val_labels['load'].configure(text=f"{l:.0f}")
        self.val_labels['dirt'].configure(text=f"{d:.0f}")
        
        washing_sim.input['load'] = l
        washing_sim.input['dirt'] = d
        
        washing_sim.compute()
        out_t = washing_sim.output['wash_time']
        out_w = washing_sim.output['water_level']

        t_cat = "SHORT" if out_t < 35 else "MEDIUM" if out_t < 70 else "LONG"
        w_cat = "LOW"   if out_w < 35 else "MEDIUM" if out_w < 65 else "HIGH"

        self.lbl_t_val.configure(text=t_cat)
        self.lbl_w_val.configure(text=w_cat)

        visual_pct = min(1.0, out_w / 83.33)

        y_curr = self.y_bot - visual_pct * (self.y_bot - self.y_top)
        
        self.canvas_water.coords(self.water_fill, self.bar_x, y_curr, self.bar_x, self.y_bot)
        self.canvas_water.coords(self.water_knob, self.bar_x - self.r, y_curr - self.r, self.bar_x + self.r, y_curr + self.r)
        self.canvas_water.coords(self.water_text, self.bar_x, y_curr)
        self.canvas_water.itemconfig(self.water_text, text=w_cat)
if __name__ == "__main__":
    app = SmartLaundryApp()
    app.mainloop()
