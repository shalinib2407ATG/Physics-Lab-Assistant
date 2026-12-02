import tkinter as tk
from tkinter import ttk
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk


class BasePage(tk.Frame):
    def __init__(self, parent, controller, title_text):
        super().__init__(parent)
        self.controller=controller
        header=tk.Label(self, text=title_text, font=('Times New Roman', 16, 'bold'))
        header.pack(pady=15)
    def parse_values(self, text):
        return [float(x) for x in text.replace(',', ' ').split() if x.strip()]


class page1(BasePage):
    def __init__(self, parent, controller):
        super().__init__(parent, controller, 'PN JUNCTION DIODE CHARACTERISTICS')

        # Splitting window inside this page frame (self)
        container=ttk.Frame(self)
        container.pack(fill='both', expand=True)

        frame1=ttk.Frame(container, padding="10")
        frame1.pack(side='left', fill='both', expand=False)
        frame2=ttk.Frame(container, padding="10")
        frame2.pack(side='right', fill='both', expand=True)
       
        # Sample vs custom
        mode=ttk.LabelFrame(frame1, text='Value Mode')
        mode.pack(fill='x', pady=10)

        self.var=tk.StringVar(value='Sample')
        ttk.Radiobutton(mode, text='Sample Values', variable=self.var, value='Sample',
                        command=self.switch).pack(side='left', padx=15)
        ttk.Radiobutton(mode, text='Custom Values', variable=self.var, value='Custom',
                        command=self.switch).pack(side='left', padx=15)

        frameIN=ttk.LabelFrame(frame1, text='Custom Inputs (separated by space or comma)', 
                               padding='10')
        frameIN.pack(fill='x', pady=10)

        sample={'Vf': '0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2',
            'If': '0, 0, 0, 0, 0, 0.2, 0.3, 0.9, 1.2, 1.6, 2, 2.5',
            'Vr': '-1, -2, -3, -4, -5, -6, -7, -8, -9, -10, -11',
            'Ir': '0, 0, 0, -2, -6, -11, -16, -20, -24, -28, -33'}
        self.entries={}
        for key, val in sample.items():
            frameROW=ttk.Frame(frameIN)
            frameROW.pack(fill='x', pady=5)

            ttk.Label(frameROW, text=key, width=15).pack(side='left')
            entry=ttk.Entry(frameROW)
            entry.insert(0, val)
            entry.pack(side='left', fill='x', expand=True)
            self.entries[key]=entry

        ttk.Button(frame1, text='Plot Graph', command=self.data).pack(fill='x', pady=10)

        frameTABLE=ttk.LabelFrame(frame1, text='Recorded Data', padding='5')
        frameTABLE.pack(fill='both', expand=True)

        self.treeF=self.table(frameTABLE, ('Vf (V)', 'If (mA)'))
        self.treeR=self.table(frameTABLE, ('Vr (V)', 'Ir (μA)'))

        # Draw graph
        self.fig, self.plot1 = plt.subplots(constrained_layout=True)
        self.canvas=FigureCanvasTkAgg(self.fig, master=frame2)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)

        toolbar=NavigationToolbar2Tk(self.canvas, frame2)
        toolbar.update()

        self.switch()
        self.data()

    def table(self, parent, column):
        tree=ttk.Treeview(parent, column=column, show='headings', height=10)
        for i in column:
            tree.heading(i, text=i)
            tree.column(i, width=100, anchor='center')
        tree.pack(side='left', fill='both', expand=True, pady=5)
        return tree

    def switch(self):
        state=tk.NORMAL if self.var.get() == "Custom" else tk.DISABLED
        for entry in self.entries.values():
            entry.config(state=state)

    def data(self):
        if self.var.get()=='Sample':
            x1=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2]
            y1=[0, 0, 0, 0, 0, 0.2, 0.3, 0.9, 1.2, 1.6, 2, 2.5]
            x2=[-1, -2, -3, -4, -5, -6, -7, -8, -9, -10, -11]
            y2=[0, 0, 0, -2, -6, -11, -16, -20, -24, -28, -33]
        else:
            x1=[float(a) for a in self.entries["Vf"].get().replace(',',' ').split()]
            y1=[float(b) for b in self.entries["If"].get().replace(',',' ').split()]
            x2=[-abs(float(a)) for a in self.entries["Vr"].get().replace(',',' ').split()]
            y2=[-abs(float(b)) for b in self.entries["Ir"].get().replace(',',' ').split()]

        for row in self.treeF.get_children():
            self.treeF.delete(row)
        for row in self.treeR.get_children():
            self.treeR.delete(row)

        df_for=pd.DataFrame({'Forward Voltage': x1, 'Forward Current': y1})
        df_rev=pd.DataFrame({'Reverse Voltage': x2, 'Reverse Current': y2})

        for _, row in df_for.iterrows():
            self.treeF.insert("", tk.END, values=(row['Forward Voltage'], row['Forward Current']))
        for _, row in df_rev.iterrows():
            self.treeR.insert("", tk.END, values=(row['Reverse Voltage'], row['Reverse Current']))

        self.fig.clear()
        plot1=self.fig.add_subplot(111)
        plot1.axhline(0, color='black', linewidth=1.0)
        plot1.axvline(0, color='black', linewidth=1.0)

        color1='tab:red'
        plot1.plot(x1, y1, color=color1, marker='*')
        plot1.set_title('Diode Characteristics', pad=30)
        plot1.set_xlabel('Forward Voltage (V)', color=color1)
        plot1.set_ylabel('Forward Current (mA)', color=color1)
        plot1.tick_params(axis='both', labelcolor=color1)

        max_x1=max(max(x1), 1.2)
        max_y1=max(max(y1), 3.5)
        plot1.set_ylim(-max_y1, max_y1)
        plot1.set_xlim(-max_x1, max_x1)

        # Reverse Plot
        plot2=plot1.twinx().twiny()
        color2='tab:blue'
        plot2.plot(x2, y2, color=color2, marker='*')
        plot2.set_xlabel('Reverse Voltage (V)', color=color2)
        plot2.set_ylabel('Reverse Current (μA)', color=color2)
        plot2.tick_params(axis='both', labelcolor=color2)
        plot2.spines['top'].set_visible(True)
        plot2.xaxis.set_ticks_position('top')
        plot2.xaxis.set_label_position('top')
        plot2.yaxis.set_label_position('right')
        plot2.yaxis.set_ticks_position('right')
        plot2.yaxis.set_visible(True)

        min_x2=min(min(x2), -11)
        min_y2=min(min(y2), -35)
        plot2.set_ylim(min_y2, -min_y2)
        plot2.set_xlim(min_x2, -min_x2)

        self.canvas.draw()

class page2(BasePage):        
    def __init__(self, parent, controller):
        super().__init__(parent, controller, 'ZENER DIODE')
        container=ttk.Frame(self)
        container.pack(fill='both',expand=True)
        
        frame1=ttk.Frame(container, padding="10")
        frame1.pack(side='left', fill='both', expand=False)
        frame2=ttk.Frame(container, padding="10")
        frame2.pack(side='right', fill='both', expand=True)
       
        # Sample vs custom
        mode=ttk.LabelFrame(frame1, text='Value Mode')
        mode.pack(fill='x', pady=10)

        self.var=tk.StringVar(value='Sample')
        ttk.Radiobutton(mode, text='Sample Values', variable=self.var, value='Sample',
                        command=self.switch).pack(side='left', padx=15)
        ttk.Radiobutton(mode, text='Custom Values', variable=self.var, value='Custom',
                        command=self.switch).pack(side='left', padx=15)

        frameIN=ttk.LabelFrame(frame1, text='Custom Inputs (separated by space or comma)', 
                               padding='10')
        frameIN.pack(fill='x', pady=10)
        sample={'I1':'0,2.5,7.5,25,65,137.5,500,1000',
                'V1':'2.5,3,3.5,4,4.5,5,5.5,6',
                'I2':'0,250,500,1000,1500',
                'V2':'7.5,8,8.5,9,9.5',
                'I3':'0,250,750,1250,1750',
                'V3':'11.5,12,12.5,13,13.5'}
        
        self.entries={}
        for key, val in sample.items():
            frameROW=ttk.Frame(frameIN)
            frameROW.pack(fill='x', pady=5)

            ttk.Label(frameROW, text=key, width=15).pack(side='left')
            entry=ttk.Entry(frameROW)
            entry.insert(0, val)
            entry.pack(side='left', fill='x', expand=True)
            self.entries[key]=entry

        ttk.Button(frame1, text='Plot Graph', command=self.data).pack(fill='x', pady=10)
        frameTable=ttk.LabelFrame(frame1,text='Recorded Data',padding='5')
        frameTable.pack(fill='both',expand=True)
        
        self.tree=self.table(frameTable,('Vr1 (V)','Ir1 (μA)','Vr2 (V)','Ir2 (μA)','Vr3 (V)','Ir (μA)'))
        
        self.fig, self.plot1 = plt.subplots(constrained_layout=True)
        self.canvas=FigureCanvasTkAgg(self.fig, master=frame2)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)

        toolbar=NavigationToolbar2Tk(self.canvas, frame2)
        toolbar.update()

        self.switch()
        self.data()
        
    def table(self, parent, column):
        tree=ttk.Treeview(parent, column=column, show='headings', height=10)
        for i in column:
            tree.heading(i, text=i)
            tree.column(i, width=100, anchor='center')
        tree.pack(side='left', fill='both', expand=True, pady=5)
        return tree

    def switch(self):
        state=tk.NORMAL if self.var.get() == "Custom" else tk.DISABLED
        for entry in self.entries.values():
            entry.config(state=state)
            
    def data(self):
        if self.var.get()=='Sample':
            v1=[-2.5,-3,-3.5,-4,-4.5,-5,-5.5,-6]
            i1=[0,-2.5,-7.5,-25,-65,-137.5,-500,-1000]
            v2=[-7.5,-8,-8.5,-9,-9.5]
            i2=[0,-250,-500,-1000,-1500]
            v3=[-11.5,-12,-12.5,-13,-13.5]
            i3=[0,-250,-750,-1250,-1750]
        else:
            v1=[-abs(float(a)) for a in self.entries["V1"].get().replace(',',' ').split()]
            i1=[-abs(float(b)) for b in self.entries["I1"].get().replace(',',' ').split()]
            v2=[-abs(float(a)) for a in self.entries["V2"].get().replace(',',' ').split()]
            i2=[-abs(float(b)) for b in self.entries["I2"].get().replace(',',' ').split()]
            v3=[-abs(float(a)) for a in self.entries["V3"].get().replace(',',' ').split()]
            i3=[-abs(float(b)) for b in self.entries["I3"].get().replace(',',' ').split()]

        for row in self.tree.get_children():
            self.tree.delete(row)
            
        max_len = max(len(v1), len(v2), len(v3))
        for idx in range(max_len):
            row_vals = (
                v1[idx] if idx < len(v1) else "",
                i1[idx] if idx < len(i1) else "",
                v2[idx] if idx < len(v2) else "",
                i2[idx] if idx < len(i2) else "",
                v3[idx] if idx < len(v3) else "",
                i3[idx] if idx < len(i3) else ""
            )
            self.tree.insert("", "end", values=row_vals)

        self.plot1.clear()
        self.plot1.plot(v1, i1, marker='o', label='Zener 1 (Vz ≈ 5.1V)')
        self.plot1.plot(v2, i2, marker='s', label='Zener 2 (Vz ≈ 8.2V)')
        self.plot1.plot(v3, i3, marker='^', label='Zener 3 (Vz ≈ 12V)')
        self.plot1.axhline(0, color='black', linewidth=1.5)
        self.plot1.axvline(0, color='black', linewidth=1.5)
        self.plot1.set_title('Zener Diode Reverse V-I Characteristics')
        self.plot1.set_xlabel('Reverse Voltage Vr (V)')
        self.plot1.set_ylabel('Reverse Current Ir (μA)')

        self.canvas.draw()
        
class page3(BasePage):
    def __init__(self, parent, controller):
        super().__init__(parent, controller, 'HALF WAVE RECTIFIER')
        container = ttk.Frame(self)
        container.pack(fill='both', expand=True)

        frame1 = ttk.Frame(container, padding="10")
        frame1.pack(side='left', fill='both', expand=False)
        frame2 = ttk.Frame(container, padding="10")
        frame2.pack(side='right', fill='both', expand=True)

        mode = ttk.LabelFrame(frame1, text='Value Mode')
        mode.pack(fill='x', pady=8)
        self.var = tk.StringVar(value='Sample')
        ttk.Radiobutton(mode, text='Sample Values', variable=self.var, value='Sample',
                        command=self.switch).pack(side='left', padx=15)
        ttk.Radiobutton(mode, text='Custom Values', variable=self.var, value='Custom',
                        command=self.switch).pack(side='left', padx=15)

        frameIN = ttk.LabelFrame(frame1, text='Inputs (separated by space or comma)', padding='10')
        frameIN.pack(fill='x', pady=8)
        sample = {
            'RL (Ω)': '100, 200, 300, 500, 800, 1000',
            'Vac_no (V)': '6.2, 6.4, 6.5, 6.6, 6.7, 6.8',
            'Vdc_no (V)': '5.1, 5.3, 5.4, 5.5, 5.6, 5.7',
            'Vac_with (V)': '2.1, 1.8, 1.5, 1.1, 0.8, 0.6',
            'Vdc_with (V)': '7.8, 8.2, 8.5, 8.8, 9.0, 9.2',
        }
        self.entries = {}
        for key, val in sample.items():
            row = ttk.Frame(frameIN)
            row.pack(fill='x', pady=3)
            ttk.Label(row, text=key, width=14).pack(side='left')
            entry = ttk.Entry(row)
            entry.insert(0, val)
            entry.pack(side='left', fill='x', expand=True)
            self.entries[key] = entry

        ttk.Button(frame1, text='Calculate & Plot', command=self.data).pack(fill='x', pady=8)

        self.result_var = tk.StringVar(value='')
        ttk.Label(frame1, textvariable=self.result_var, font=('Times New Roman', 11, 'bold')).pack(pady=4)

        frameTABLE = ttk.LabelFrame(frame1, text='Ripple Factor Data (r = Vac / Vdc)', padding='5')
        frameTABLE.pack(fill='both', expand=True)
        self.tree = self.create_table(
            frameTABLE,
            ('RL (Ω)', 'r (No Filter)', 'r (With Filter)'))

        self.fig, self.ax = plt.subplots(constrained_layout=True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame2)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        toolbar = NavigationToolbar2Tk(self.canvas, frame2)
        toolbar.update()

        self.switch()
        self.data()

    def create_table(self, parent, column):
        tree = ttk.Treeview(parent, column=column, show='headings', height=8)
        for i in column:
            tree.heading(i, text=i)
            tree.column(i, width=105, anchor='center')
        tree.pack(side='left', fill='both', expand=True, pady=5)
        return tree

    def switch(self):
        state = tk.NORMAL if self.var.get() == "Custom" else tk.DISABLED
        for entry in self.entries.values():
            entry.config(state=state)

    def data(self):
        if self.var.get() == 'Sample':
            rl = [100.0, 200.0, 300.0, 500.0, 800.0, 1000.0]
            vac_no = [6.2, 6.4, 6.5, 6.6, 6.7, 6.8]
            vdc_no = [5.1, 5.3, 5.4, 5.5, 5.6, 5.7]
            vac_with = [2.1, 1.8, 1.5, 1.1, 0.8, 0.6]
            vdc_with = [7.8, 8.2, 8.5, 8.8, 9.0, 9.2]
        else:
            rl = self.parse_values(self.entries['RL (Ω)'].get())
            vac_no = self.parse_values(self.entries['Vac_no (V)'].get())
            vdc_no = self.parse_values(self.entries['Vdc_no (V)'].get())
            vac_with = self.parse_values(self.entries['Vac_with (V)'].get())
            vdc_with = self.parse_values(self.entries['Vdc_with (V)'].get())

        r_no = [ac / dc for ac, dc in zip(vac_no, vdc_no)]
        r_with = [ac / dc for ac, dc in zip(vac_with, vdc_with)]

        for row in self.tree.get_children():
            self.tree.delete(row)

        for r_val, rn, rw in zip(rl, r_no, r_with):
            self.tree.insert("", tk.END, values=(r_val, f"{rn:.4f}", f"{rw:.4f}"))

        self.result_var.set(f"Mean r (No Filter) = {np.mean(r_no):.3f} | Mean r (Filter) = {np.mean(r_with):.3f}")

        self.ax.clear()
        self.ax.plot(rl, r_no, marker='o', color='tab:red', label='Without Filter')
        self.ax.plot(rl, r_with, marker='s', color='tab:blue', label='With Capacitor Filter')
        self.ax.axhline(1.21, color='gray', linestyle='--', label='Theoretical HWR (1.21)')
        self.ax.set_title('Half Wave Rectifier: Ripple Factor vs Load Resistance')
        self.ax.set_xlabel('Load Resistance RL (Ω)')
        self.ax.set_ylabel('Ripple Factor (r)')
        self.ax.grid(True, linestyle='--', alpha=0.6)
        self.ax.legend()
        self.canvas.draw()

        
class page4(BasePage):
    def __init__(self, parent, controller):
        super().__init__(parent, controller, 'FULL WAVE RECTIFIER (RIPPLE FACTOR)')
        container = ttk.Frame(self, padding="15")
        container.pack(fill='both', expand=True)

        mode = ttk.LabelFrame(container, text='Value Mode')
        mode.pack(fill='x', pady=8)
        self.var = tk.StringVar(value='Sample')
        ttk.Radiobutton(mode, text='Sample Values', variable=self.var, value='Sample',
                        command=self.switch).pack(side='left', padx=15)
        ttk.Radiobutton(mode, text='Custom Values', variable=self.var, value='Custom',
                        command=self.switch).pack(side='left', padx=15)

        frameIN = ttk.LabelFrame(container, text='Inputs (separated by space or comma)', padding='10')
        frameIN.pack(fill='x', pady=8)
        sample = {
            'RL (Ω)': '50, 100, 150, 200, 300, 500',
            'Vac_no (V)': '5, 5, 5, 5, 5.5, 5.5',
            'Vdc_no (V)': '10, 10.5, 10.5, 10.5, 10.5, 11',
            'Vac_with (V)': '2, 2, 1.5, 1, 1, 0.5',
            'Vdc_with (V)': '12, 13, 14, 14.5, 15, 15.5',
        }
        self.entries = {}
        for key, val in sample.items():
            row = ttk.Frame(frameIN)
            row.pack(fill='x', pady=4)
            ttk.Label(row, text=key, width=16).pack(side='left')
            entry = ttk.Entry(row)
            entry.insert(0, val)
            entry.pack(side='left', fill='x', expand=True)
            self.entries[key] = entry

        ttk.Button(container, text='Calculate Ripple Factor', command=self.data).pack(fill='x', pady=10)

        self.result_var = tk.StringVar(value='')
        ttk.Label(container, textvariable=self.result_var, font=('Times New Roman', 12, 'bold')).pack(pady=6)

        frameTABLE = ttk.LabelFrame(container, text='Calculated Ripple Factor (r = Vac / Vdc)', padding='10')
        frameTABLE.pack(fill='both', expand=True)
        self.tree = self.create_table(
            frameTABLE,
            ('RL (Ω)', 'Vac No Filter (V)', 'Vdc No Filter (V)', 'r (No Filter)',
             'Vac With Filter (V)', 'Vdc With Filter (V)', 'r (With Filter)'))

        self.switch()
        self.data()
    
    def create_table(self, parent, column):
        tree=ttk.Treeview(parent, column=column, show='headings', height=8)
        for i in column:
            tree.heading(i, text=i)
            tree.column(i, width=100, anchor='center')
        tree.pack(side='left', fill='both', expand=True, pady=5)
        return tree

    def switch(self):
        state = tk.NORMAL if self.var.get() == "Custom" else tk.DISABLED
        for entry in self.entries.values():
            entry.config(state=state)

    def data(self):
        if self.var.get() == 'Sample':
            rl = [50.0, 100.0, 150.0, 200.0, 300.0, 500.0]
            vac_no = [5.0, 5.0, 5.0, 5.0, 5.5, 5.5]
            vdc_no = [10.0, 10.5, 10.5, 10.5, 10.5, 11.0]
            vac_with = [2.0, 2.0, 1.5, 1.0, 1.0, 0.5]
            vdc_with = [12.0, 13.0, 14.0, 14.5, 15.0, 15.5]
        else:
            rl = self.parse_values(self.entries['RL (Ω)'].get())
            vac_no = self.parse_values(self.entries['Vac_no (V)'].get())
            vdc_no = self.parse_values(self.entries['Vdc_no (V)'].get())
            vac_with = self.parse_values(self.entries['Vac_with (V)'].get())
            vdc_with = self.parse_values(self.entries['Vdc_with (V)'].get())

        r_no = [ac / dc for ac, dc in zip(vac_no, vdc_no)]
        r_with = [ac / dc for ac, dc in zip(vac_with, vdc_with)]

        for row in self.tree.get_children():
            self.tree.delete(row)

        df = pd.DataFrame({
            'RL': rl,
            'Vac_no': vac_no,
            'Vdc_no': vdc_no,
            'r_no': [round(x, 4) for x in r_no],
            'Vac_with': vac_with,
            'Vdc_with': vdc_with,
            'r_with': [round(x, 4) for x in r_with],
        })
        for _, row in df.iterrows():
            self.tree.insert("", tk.END, values=(
                row['RL'], row['Vac_no'], row['Vdc_no'], row['r_no'],
                row['Vac_with'], row['Vdc_with'], row['r_with']
            ))

        self.result_var.set(
            f"At last RL ({rl[-1]} Ω): Without filter = {r_no[-1]:.4f} | With filter = {r_with[-1]:.4f}"
        )

class page5(BasePage):
    def __init__(self, parent, controller):
        super().__init__(parent, controller, 'SOLAR CELL CHARACTERISTICS')
        container = ttk.Frame(self)
        container.pack(fill='both', expand=True)

        frame1 = ttk.Frame(container, padding="10")
        frame1.pack(side='left', fill='both', expand=False)
        frame2 = ttk.Frame(container, padding="10")
        frame2.pack(side='right', fill='both', expand=True)

        mode = ttk.LabelFrame(frame1, text='Value Mode')
        mode.pack(fill='x', pady=8)
        self.var = tk.StringVar(value='Sample')
        ttk.Radiobutton(mode, text='Sample Values', variable=self.var, value='Sample',
                        command=self.switch).pack(side='left', padx=15)
        ttk.Radiobutton(mode, text='Custom Values', variable=self.var, value='Custom',
                        command=self.switch).pack(side='left', padx=15)

        frameIN = ttk.LabelFrame(frame1, text='Inputs (V in V, I in mA)', padding='10')
        frameIN.pack(fill='x', pady=8)
        sample = {
            'V (V)': '0.0, 0.1, 0.2, 0.3, 0.35, 0.40, 0.44, 0.47, 0.50, 0.52',
            'I (mA)': '42.0, 41.8, 41.5, 40.8, 39.5, 37.0, 31.0, 21.0, 8.0, 0.0'
        }
        self.entries = {}
        for key, val in sample.items():
            row = ttk.Frame(frameIN)
            row.pack(fill='x', pady=4)
            ttk.Label(row, text=key, width=12).pack(side='left')
            entry = ttk.Entry(row)
            entry.insert(0, val)
            entry.pack(side='left', fill='x', expand=True)
            self.entries[key] = entry

        ttk.Button(frame1, text='Plot & Calculate Fill Factor', command=self.data).pack(fill='x', pady=8)

        self.ff_var = tk.StringVar(value='')
        ttk.Label(frame1, textvariable=self.ff_var, font=('Times New Roman', 11, 'bold')).pack(pady=4)

        frameTABLE = ttk.LabelFrame(frame1, text='Solar Cell Data', padding='5')
        frameTABLE.pack(fill='both', expand=True)
        self.tree = self.create_table(frameTABLE, ('Voltage (V)', 'Current (mA)', 'Power (mW)'))

        self.fig, self.ax1 = plt.subplots(constrained_layout=True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame2)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        toolbar = NavigationToolbar2Tk(self.canvas, frame2)
        toolbar.update()

        self.switch()
        self.data()

    def create_table(self, parent, column):
        tree = ttk.Treeview(parent, column=column, show='headings', height=8)
        for i in column:
            tree.heading(i, text=i)
            tree.column(i, width=105, anchor='center')
        tree.pack(side='left', fill='both', expand=True, pady=5)
        return tree

    def switch(self):
        state = tk.NORMAL if self.var.get() == "Custom" else tk.DISABLED
        for entry in self.entries.values():
            entry.config(state=state)

    def data(self):
        if self.var.get() == 'Sample':
            v = [0.0, 0.1, 0.2, 0.3, 0.35, 0.40, 0.44, 0.47, 0.50, 0.52]
            i = [42.0, 41.8, 41.5, 40.8, 39.5, 37.0, 31.0, 21.0, 8.0, 0.0]
        else:
            v = self.parse_values(self.entries['V (V)'].get())
            i = self.parse_values(self.entries['I (mA)'].get())

        p = [round(vv * ii, 3) for vv, ii in zip(v, i)]

        for row in self.tree.get_children():
            self.tree.delete(row)

        for vv, ii, pp in zip(v, i, p):
            self.tree.insert("", tk.END, values=(vv, ii, pp))

        voc = max(v)
        isc = max(i)
        pmax = max(p)
        ff = pmax / (voc * isc) if (voc * isc) > 0 else 0
        self.ff_var.set(f"Voc = {voc:.2f} V | Isc = {isc:.1f} mA | Pmax = {pmax:.2f} mW | FF = {ff:.3f}")

        self.fig.clear()
        ax1 = self.fig.add_subplot(111)
        ax1.plot(v, i, marker='o', color='tab:blue', label='I-V Curve')
        ax1.set_xlabel('Voltage V (V)')
        ax1.set_ylabel('Current I (mA)', color='tab:blue')
        ax1.tick_params(axis='y', labelcolor='tab:blue')
        ax1.grid(True, linestyle='--', alpha=0.6)

        ax2 = ax1.twinx()
        ax2.plot(v, p, marker='s', linestyle='--', color='tab:red', label='Power Curve (mW)')
        ax2.set_ylabel('Power P (mW)', color='tab:red')
        ax2.tick_params(axis='y', labelcolor='tab:red')

        ax1.set_title('Solar Cell I-V & Power Characteristics')
        self.canvas.draw()


class page6(BasePage):
    def __init__(self, parent, controller):
        super().__init__(parent, controller, 'CHARACTERISTICS OF LED')
        container = ttk.Frame(self)
        container.pack(fill='both', expand=True)

        frame1 = ttk.Frame(container, padding="10")
        frame1.pack(side='left', fill='both', expand=False)
        frame2 = ttk.Frame(container, padding="10")
        frame2.pack(side='right', fill='both', expand=True)

        mode = ttk.LabelFrame(frame1, text='Value Mode')
        mode.pack(fill='x', pady=8)
        self.var = tk.StringVar(value='Sample')
        ttk.Radiobutton(mode, text='Sample Values', variable=self.var, value='Sample',
                        command=self.switch).pack(side='left', padx=15)
        ttk.Radiobutton(mode, text='Custom Values', variable=self.var, value='Custom',
                        command=self.switch).pack(side='left', padx=15)

        frameIN = ttk.LabelFrame(frame1, text='Custom Inputs (Vf in V, If in mA)', padding='8')
        frameIN.pack(fill='x', pady=8)
        sample = {
            'Vf_Blue': '2.3, 2.5, 2.7, 2.9, 3.1, 3.3, 3.5',
            'If_Blue': '0.01, 0.11, 0.36, 0.70, 1.06, 1.41, 1.80',
            'Vf_Green': '2.15, 2.3, 2.5, 2.7, 2.9, 3.1, 3.3',
            'If_Green': '0.01, 0.12, 0.43, 0.75, 1.07, 1.42, 1.77',
            'Vf_Yellow': '1.65, 1.8, 2.0, 2.2, 2.4, 2.6, 2.8',
            'If_Yellow': '0.01, 0.12, 0.40, 0.75, 1.12, 1.49, 1.88',
        }
        self.entries = {}
        for key, val in sample.items():
            row = ttk.Frame(frameIN)
            row.pack(fill='x', pady=2)
            ttk.Label(row, text=key, width=12).pack(side='left')
            entry = ttk.Entry(row)
            entry.insert(0, val)
            entry.pack(side='left', fill='x', expand=True)
            self.entries[key] = entry

        ttk.Button(frame1, text='Plot Graph', command=self.data).pack(fill='x', pady=8)

        self.knee_var = tk.StringVar(value='')
        ttk.Label(frame1, textvariable=self.knee_var, font=('Times New Roman', 10, 'bold')).pack(pady=3)

        frameTABLE = ttk.LabelFrame(frame1, text='Recorded LED Data', padding='5')
        frameTABLE.pack(fill='both', expand=True)
        self.tree = self.create_table(
            frameTABLE,
            ('Color', 'Vf (V)', 'If (mA)'))

        self.fig, _ = plt.subplots(constrained_layout=True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame2)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        toolbar = NavigationToolbar2Tk(self.canvas, frame2)
        toolbar.update()

        self.switch()
        self.data()

    def create_table(self, parent, column):
        tree=ttk.Treeview(parent, column=column, show='headings', height=8)
        for i in column:
            tree.heading(i, text=i)
            tree.column(i, width=100, anchor='center')
        tree.pack(side='left', fill='both', expand=True, pady=5)
        return tree

    def switch(self):
        state = tk.NORMAL if self.var.get() == "Custom" else tk.DISABLED
        for entry in self.entries.values():
            entry.config(state=state)

    def data(self):
        if self.var.get() == 'Sample':
            leds = {
                'Blue': ([2.3, 2.5, 2.7, 2.9, 3.1, 3.3, 3.5], [0.01, 0.11, 0.36, 0.70, 1.06, 1.41, 1.80], 'tab:blue'),
                'Green': ([2.15, 2.3, 2.5, 2.7, 2.9, 3.1, 3.3], [0.01, 0.12, 0.43, 0.75, 1.07, 1.42, 1.77], 'tab:green'),
                'Yellow': ([1.65, 1.8, 2.0, 2.2, 2.4, 2.6, 2.8], [0.01, 0.12, 0.40, 0.75, 1.12, 1.49, 1.88], 'tab:orange'),
            }
        else:
            leds = {
                'Blue': (self.parse_values(self.entries['Vf_Blue'].get()), self.parse_values(self.entries['If_Blue'].get()), 'tab:blue'),
                'Green': (self.parse_values(self.entries['Vf_Green'].get()), self.parse_values(self.entries['If_Green'].get()), 'tab:green'),
                'Yellow': (self.parse_values(self.entries['Vf_Yellow'].get()), self.parse_values(self.entries['If_Yellow'].get()), 'tab:orange'),
            }

        for row in self.tree.get_children():
            self.tree.delete(row)

        self.fig.clear()
        ax = self.fig.add_subplot(111)
        knees = []

        for color_name, (vf, if_ma, plot_color) in leds.items():
            vf_arr = np.array(vf, dtype=float)
            if_arr = np.array(if_ma, dtype=float)
            for v, i in zip(vf_arr, if_arr):
                self.tree.insert("", tk.END, values=(color_name, v, i))

            ax.plot(vf_arr, if_arr, marker='o', color=plot_color, label=f'{color_name} LED')
            if len(vf_arr) >= 3:
                slope, intercept = np.polyfit(vf_arr[-3:], if_arr[-3:], 1)
                if slope != 0:
                    v0 = -intercept / slope
                    knees.append(f"{color_name}: {v0:.2f} V")

        self.knee_var.set("Est. Conduction V0 -> " + " | ".join(knees))
        ax.set_title('V-I Characteristics of LEDs')
        ax.set_xlabel('Forward Bias Voltage, $V_F$ (V)')
        ax.set_ylabel('Forward Current, $I_F$ (mA)')
        ax.grid(True, linestyle='--', alpha=0.6)
        ax.legend()
        self.canvas.draw()


class page7(BasePage):
    def __init__(self, parent, controller):
        super().__init__(parent, controller, 'COMPARISON OF V-I CHARACTERISTICS')
        container = ttk.Frame(self)
        container.pack(fill='both', expand=True)

        frame1 = ttk.Frame(container, padding="10")
        frame1.pack(side='left', fill='both', expand=False)
        frame2 = ttk.Frame(container, padding="10")
        frame2.pack(side='right', fill='both', expand=True)

        mode = ttk.LabelFrame(frame1, text='Value Mode')
        mode.pack(fill='x', pady=6)
        self.var = tk.StringVar(value='Sample')
        ttk.Radiobutton(mode, text='Sample Values', variable=self.var, value='Sample',
                        command=self.switch).pack(side='left', padx=15)
        ttk.Radiobutton(mode, text='Custom Values', variable=self.var, value='Custom',
                        command=self.switch).pack(side='left', padx=15)

        frameIN = ttk.LabelFrame(frame1, text='Inputs (V in V, I in mA)', padding='8')
        frameIN.pack(fill='x', pady=6)
        sample = {
            'V_Metal': '0.2, 0.4, 0.6, 0.8, 1.0, 1.2',
            'I_Metal': '2.0, 4.0, 6.0, 8.0, 10.0, 12.0',
            'V_Bulb': '0.5, 1.0, 2.0, 3.0, 4.0, 5.0',
            'I_Bulb': '12.0, 22.0, 36.0, 46.0, 54.0, 60.0',
            'V_Diode': '0.1, 0.3, 0.5, 0.6, 0.7, 0.8',
            'I_Diode': '0.0, 0.0, 0.1, 0.5, 2.5, 8.0'
        }
        self.entries = {}
        for key, val in sample.items():
            row = ttk.Frame(frameIN)
            row.pack(fill='x', pady=2)
            ttk.Label(row, text=key, width=12).pack(side='left')
            entry = ttk.Entry(row)
            entry.insert(0, val)
            entry.pack(side='left', fill='x', expand=True)
            self.entries[key] = entry

        ttk.Button(frame1, text='Plot & Compare', command=self.data).pack(fill='x', pady=6)

        frameTABLE = ttk.LabelFrame(frame1, text='Key Differences', padding='5')
        frameTABLE.pack(fill='both', expand=True)
        cols = ('Feature', 'Metal', 'Filament Bulb', 'PN Diode')
        self.tree = ttk.Treeview(frameTABLE, columns=cols, show='headings', height=5)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=95, anchor='center')
        self.tree.pack(fill='both', expand=True)

        rows = [
            ("Ohm's Law", 'Obeys (Linear)', 'Non-Ohmic', 'Non-Ohmic'),
            ('Resistance (R)', 'Constant', 'Increases w/ Temp', 'Varies w/ Bias'),
            ('Curve Shape', 'Straight Line', 'Bends toward V-axis', 'Exponential (Knee ~0.7V)'),
            ('Symmetry', 'Symmetric', 'Symmetric', 'Unidirectional')
        ]
        for r in rows:
            self.tree.insert('', tk.END, values=r)

        self.fig, self.axes = plt.subplots(1, 3, figsize=(9, 4), constrained_layout=True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame2)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        toolbar = NavigationToolbar2Tk(self.canvas, frame2)
        toolbar.update()

        self.switch()
        self.data()

    def switch(self):
        state = tk.NORMAL if self.var.get() == "Custom" else tk.DISABLED
        for entry in self.entries.values():
            entry.config(state=state)

    def data(self):
        if self.var.get() == 'Sample':
            vm = [0.2, 0.4, 0.6, 0.8, 1.0, 1.2]
            im = [2.0, 4.0, 6.0, 8.0, 10.0, 12.0]
            vb = [0.5, 1.0, 2.0, 3.0, 4.0, 5.0]
            ib = [12.0, 22.0, 36.0, 46.0, 54.0, 60.0]
            vd = [0.1, 0.3, 0.5, 0.6, 0.7, 0.8]
            id_ = [0.0, 0.0, 0.1, 0.5, 2.5, 8.0]
        else:
            vm = self.parse_values(self.entries['V_Metal'].get())
            im = self.parse_values(self.entries['I_Metal'].get())
            vb = self.parse_values(self.entries['V_Bulb'].get())
            ib = self.parse_values(self.entries['I_Bulb'].get())
            vd = self.parse_values(self.entries['V_Diode'].get())
            id_ = self.parse_values(self.entries['I_Diode'].get())

        datasets = [
            (vm, im, 'Metallic Conductor\n(Ohmic / Linear)', 'tab:green'),
            (vb, ib, 'Filament Bulb\n(Resistance ↑ with Temp)', 'tab:orange'),
            (vd, id_, 'PN Junction Diode\n(Non-Linear / Knee)', 'tab:red')
        ]

        for ax, (v, i, title, color) in zip(self.axes, datasets):
            ax.clear()
            ax.plot(v, i, marker='o', color=color, linewidth=2)
            ax.set_title(title, fontsize=10, fontweight='bold')
            ax.set_xlabel('Voltage V (V)')
            ax.set_ylabel('Current I (mA)')
            ax.grid(True, linestyle='--', alpha=0.6)

        self.canvas.draw()


class page8(BasePage):
    def __init__(self, parent, controller):
        super().__init__(parent, controller, 'LASER WAVELENGTH USING DIFFRACTION GRATING')
        container = ttk.Frame(self, padding="15")
        container.pack(fill='both', expand=True)

        mode = ttk.LabelFrame(container, text='Value Mode')
        mode.pack(fill='x', pady=8)
        self.var = tk.StringVar(value='Sample')
        ttk.Radiobutton(mode, text='Sample Values', variable=self.var, value='Sample',
                        command=self.switch).pack(side='left', padx=15)
        ttk.Radiobutton(mode, text='Custom Values', variable=self.var, value='Custom',
                        command=self.switch).pack(side='left', padx=15)

        frameIN = ttk.LabelFrame(container, text='Grating & Observations (D and 2d in cm)', padding='10')
        frameIN.pack(fill='x', pady=8)
        sample = {
            'N (lines/m)': '500000',
            'Order n': '1',
            'D (cm)': '10, 15, 20, 25',
            '2d (cm)': '7.1, 10.3, 14.1, 17.35',
        }
        self.entries = {}
        for key, val in sample.items():
            row = ttk.Frame(frameIN)
            row.pack(fill='x', pady=4)
            ttk.Label(row, text=key, width=16).pack(side='left')
            entry = ttk.Entry(row)
            entry.insert(0, val)
            entry.pack(side='left', fill='x', expand=True)
            self.entries[key] = entry

        ttk.Button(container, text='Calculate Wavelength', command=self.data).pack(fill='x', pady=10)

        self.wl_var = tk.StringVar(value='')
        ttk.Label(container, textvariable=self.wl_var, font=('Times New Roman', 12, 'bold')).pack(pady=6)

        frameTABLE = ttk.LabelFrame(container, text='Diffraction Observations', padding='10')
        frameTABLE.pack(fill='both', expand=True)
        self.tree = self.create_table(
            frameTABLE,
            ('D (cm)', '2d (cm)', 'd (cm)', 'tan θ', 'θ (deg)'))

        self.switch()
        self.data()

    def create_table(self, parent, column):
        tree=ttk.Treeview(parent, column=column, show='headings', height=8)
        for i in column:
            tree.heading(i, text=i)
            tree.column(i, width=100, anchor='center')
        tree.pack(side='left', fill='both', expand=True, pady=5)
        return tree
    
    def switch(self):
        state = tk.NORMAL if self.var.get() == "Custom" else tk.DISABLED
        for entry in self.entries.values():
            entry.config(state=state)

    def data(self):
        if self.var.get() == 'Sample':
            N = 5e5
            n = 1
            d_cap_cm = [10.0, 15.0, 20.0, 25.0]
            two_d_cm = [7.1, 10.3, 14.1, 17.35]
        else:
            N = float(self.entries['N (lines/m)'].get().strip())
            n = float(self.entries['Order n'].get().strip())
            d_cap_cm = self.parse_values(self.entries['D (cm)'].get())
            two_d_cm = self.parse_values(self.entries['2d (cm)'].get())

        d_cm = [x / 2.0 for x in two_d_cm]
        tan_theta = [d / D for d, D in zip(d_cm, d_cap_cm)]
        theta_deg = [float(np.degrees(np.arctan(t))) for t in tan_theta]

        for row in self.tree.get_children():
            self.tree.delete(row)

        df = pd.DataFrame({
            'D': d_cap_cm,
            'two_d': two_d_cm,
            'd': [round(x, 3) for x in d_cm],
            'tan': [round(x, 4) for x in tan_theta],
            'theta': [round(x, 2) for x in theta_deg],
        })
        for _, row in df.iterrows():
            self.tree.insert("", tk.END, values=(row['D'], row['two_d'], row['d'], row['tan'], row['theta']))

        mean_theta_rad = np.radians(np.mean(theta_deg))
        wavelength_m = np.sin(mean_theta_rad) / (N * n)
        self.wl_var.set(
            f"Mean θ = {np.mean(theta_deg):.2f}° | Wavelength λ = {wavelength_m:.3e} m ({wavelength_m * 1e9:.1f} nm)"
        )


class page9(BasePage):
    def __init__(self, parent, controller):
        super().__init__(parent, controller, 'EG GAP')
        container=ttk.Frame(self)
        container.pack(fill='both',expand=True)
        
        frame1=ttk.Frame(container,padding='10')
        frame1.pack(side='left',fill='both',expand=False)
        frame2=ttk.Frame(container,padding='10')
        frame2.pack(side='left',fill='both',expand=True)
        
        mode=ttk.LabelFrame(frame1, text='Value Mode')
        mode.pack(fill='x', pady=10)

        self.var=tk.StringVar(value='Sample')
        ttk.Radiobutton(mode, text='Sample Values', variable=self.var, value='Sample',
                        command=self.switch).pack(side='left', padx=15)
        ttk.Radiobutton(mode, text='Custom Values', variable=self.var, value='Custom',
                        command=self.switch).pack(side='left', padx=15)

        frameIN=ttk.LabelFrame(frame1, text='Custom Inputs (separated by space or comma)', padding='10')
        frameIN.pack(fill='x', pady=10)

        sample={'I':'29.6,25.0,20.2,16.6,13.0,10.6,8.6,6.8,5.3',
                'T':'75,70,65,60,55,50,45,40,35'}
        self.entries={}
        for key, val in sample.items():
            frameROW=ttk.Frame(frameIN)
            frameROW.pack(fill='x', pady=5)

            ttk.Label(frameROW, text=key, width=15).pack(side='left')
            entry=ttk.Entry(frameROW)
            entry.insert(0, val)
            entry.pack(side='left', fill='x', expand=True)
            self.entries[key]=entry
        
        self.result_label = ttk.Label(frame1, text='Calculated Band Gap (Eg): -- eV',
                                      font=('Times New Roman', 12, 'bold'))
        self.result_label.pack(pady=5)
        
        ttk.Button(frame1,text='Plot and Calculate',command=self.data).pack(fill='x',pady=10)
        frameTable=ttk.LabelFrame(frame1,text='Recorded Data',padding='5')
        frameTable.pack(fill='both',expand=True)
        
        self.tree=self.table(frameTable,('T (C)','T (K)','1000/T (1/K)','I0 (μA)','log(I0)'))
    
        self.fig, self.ax = plt.subplots(constrained_layout=True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame2)
        self.canvas.get_tk_widget().pack(fill='both', expand=True,padx=10)

        toolbar = NavigationToolbar2Tk(self.canvas, frame2)
        toolbar.update()
        
        self.switch()
        self.data()
        
    def table(self,parent,column):
        tree=ttk.Treeview(parent,column=column,show='headings',height=10)
        for i in column:
            tree.heading(i,text=i)
            tree.column(i,width=100,anchor='center')
        tree.pack(side='left',fill='both',expand=True,pady=5)
        return tree
        
    def data(self):
        if self.var.get()=='Sample':
            I=[29.6,25.0,20.2,16.6,13.0,10.6,8.6,6.8,5.3]
            T=[75,70,65,60,55,50,45,40,35]
        else:
            I=[float(a) for a in self.entries['I'].get().replace(',', ' ').split()]
            T=[float(a) for a in self.entries['T'].get().replace(',', ' ').split()]
        for row in self.tree.get_children():
            self.tree.delete(row)
        Tk_i=[]
        logi=[]
        for T_c,i0 in zip(T,I):
            T_k=T_c+273.15
            Tki=1000/T_k
            log_i0=math.log10(i0)
            Tk_i.append(Tki)
            logi.append(log_i0)
            self.tree.insert('','end',values=(f'{T_c:.1f}',f'{T_k:.2f}',f'{Tki:.4f}',f'{i0:.2f}',f'{log_i0:.4f}'))
    
        slope, intercept = np.polyfit(Tk_i, logi, 1)
        fit_line = [slope * x + intercept for x in Tk_i]

        eg_ev = 0.1984 * abs(slope)
        self.result_label.config(text=f'Calculated Band Gap (Eg): {eg_ev:.3f} eV')

        self.ax.clear()
        self.ax.scatter(Tk_i, logi, color='tab:blue', label='Experimental Data')
        self.ax.plot(Tk_i, fit_line, color='tab:red', linestyle='--',
                     label=f'Best Fit (Slope = {slope:.3f})')
        self.ax.set_title('log₁₀(I₀) vs 1000/T')
        self.ax.set_xlabel('1000 / T (K⁻¹)')
        self.ax.set_ylabel('log₁₀(I₀)')
        
        self.canvas.draw()
        
    def switch(self):
        state=tk.NORMAL if self.var.get() == "Custom" else tk.DISABLED
        for entry in self.entries.values():
            entry.config(state=state)
 
class page10(BasePage):
    def __init__(self, parent, controller):
        super().__init__(parent, controller, 'CRO MEASUREMENTS & WAVEFORM')
        container = ttk.Frame(self)
        container.pack(fill='both', expand=True)

        frame1 = ttk.Frame(container, padding="10")
        frame1.pack(side='left', fill='both', expand=False)
        frame2 = ttk.Frame(container, padding="10")
        frame2.pack(side='right', fill='both', expand=True)

        frameIN = ttk.LabelFrame(frame1, text='CRO Screen Readings', padding='10')
        frameIN.pack(fill='x', pady=10)

        defaults = {
            'Vertical Divs (div)': '4.0',
            'Volts / Div (V/div)': '2.0',
            'Horizontal Divs (div)': '5.0',
            'Time / Div (ms/div)': '4.0'
        }
        self.entries = {}
        for key, val in defaults.items():
            row = ttk.Frame(frameIN)
            row.pack(fill='x', pady=5)
            ttk.Label(row, text=key, width=20).pack(side='left')
            entry = ttk.Entry(row)
            entry.insert(0, val)
            entry.pack(side='left', fill='x', expand=True)
            self.entries[key] = entry

        ttk.Button(frame1, text='Calculate & Simulate CRO', command=self.data).pack(fill='x', pady=10)

        self.cro_res = tk.StringVar(value='')
        ttk.Label(frame1, textvariable=self.cro_res, font=('Times New Roman', 11, 'bold'),
                  justify='left').pack(pady=10, anchor='w')

        self.fig, self.ax = plt.subplots(constrained_layout=True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame2)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        toolbar = NavigationToolbar2Tk(self.canvas, frame2)
        toolbar.update()

        self.data()

    def data(self):
        try:
            v_div = float(self.entries['Vertical Divs (div)'].get())
            volts_per_div = float(self.entries['Volts / Div (V/div)'].get())
            h_div = float(self.entries['Horizontal Divs (div)'].get())
            time_per_div_ms = float(self.entries['Time / Div (ms/div)'].get())
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numeric CRO readings.")
            return

        v_pp = v_div * volts_per_div
        v_peak = v_pp / 2.0
        v_rms = v_peak / math.sqrt(2)
        period_ms = h_div * time_per_div_ms
        freq_hz = 1000.0 / period_ms if period_ms > 0 else 0

        self.cro_res.set(
            f"Peak-to-Peak Voltage (Vpp): {v_pp:.2f} V\n"
            f"Peak Voltage (Vm): {v_peak:.2f} V\n"
            f"RMS Voltage (Vrms): {v_rms:.2f} V\n"
            f"Time Period (T): {period_ms:.2f} ms\n"
            f"Frequency (f): {freq_hz:.2f} Hz"
        )

        self.ax.clear()
        t = np.linspace(0, 2 * period_ms, 500)
        y = v_peak * np.sin(2 * np.pi * (1.0 / period_ms) * t) if period_ms > 0 else np.zeros_like(t)

        self.ax.set_facecolor('#0b2e13')
        self.ax.plot(t, y, color='#00ff66', linewidth=2.2, label='CRO Trace')
        self.ax.axhline(0, color='#66ff99', linewidth=1.0, alpha=0.7)
        self.ax.axvline(period_ms, color='#66ff99', linewidth=1.0, alpha=0.7)
        self.ax.grid(True, color='#339966', linestyle=':', linewidth=0.8)
        self.ax.set_title('Simulated CRO Display')
        self.ax.set_xlabel('Time (ms)')
        self.ax.set_ylabel('Voltage (V)')
        self.ax.legend(loc='upper right')
        self.canvas.draw()


class Dashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('PHYSICS LAB ASSISTANT')
        self.geometry('1210x620')

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        sidebar=tk.Frame(self, width=200)
        sidebar.grid(row=0, column=0, sticky='ns')
        tk.Label(sidebar, text='EXPERIMENTS', font=('Times New Roman', 15)).pack(pady=20)

        mainpage=tk.Frame(self)
        mainpage.grid(row=0, column=1, sticky='nsew')
        mainpage.grid_rowconfigure(0, weight=1)
        mainpage.grid_columnconfigure(0, weight=1)

        self.frames={}
        pages ={page1: 'PN Junction Diode',page2: 'Zener Diode',
            page3: 'Half wave rectifier',page4: 'Full wave rectifier',
            page5: 'Solar Cell',page6: 'LED',
            page7: 'Comparison',page8: 'Diffraction Grating',
            page9: 'Eg Gap',page10: 'CRO'}

        for pageclass, button_label in pages.items():
            page_name=pageclass.__name__
            frame=pageclass(parent=mainpage, controller=self)
            self.frames[page_name]=frame
            frame.grid(row=0, column=0, sticky='nsew')

            button=tk.Button(
                sidebar, text=button_label, bd=0, pady=10,
                command=lambda name=page_name: self.show_frame(name))
            button.pack(fill='x', padx=10, pady=3)

        self.show_frame('page1')

    def show_frame(self, page_name):
        frame=self.frames[page_name]
        frame.tkraise()


if __name__=='__main__':
    app=Dashboard()
    app.mainloop()
