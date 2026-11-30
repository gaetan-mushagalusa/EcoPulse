from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from datetime import datetime
from .config import APP_NAME, APP_VERSION, DB_PATH
from .engine import MonitoringEngine
from .storage import TelemetryStore

BG='#0b1110'; PANEL='#121d1a'; ALT='#172520'; BORDER='#263b32'; TEXT='#eef7f1'; MUTED='#9bb0a4'; GREEN='#35d07f'; AMBER='#f6bd60'

class EcoPulseApp:
    def __init__(self, root):
        self.root=root; root.title(f'{APP_NAME} {APP_VERSION} — Desktop Monitor'); root.geometry('980x680'); root.minsize(820,580); root.configure(bg=BG)
        self.engine=MonitoringEngine(TelemetryStore(DB_PATH)); self.paused=False; self.history=[]
        self._build(); root.protocol('WM_DELETE_WINDOW', self.close); self.engine.start(); root.after(150,self._poll); root.after(1000,self._clock)

    def label(self,parent,text,size=10,color=MUTED,bold=False):
        return tk.Label(parent,text=text,bg=parent.cget('bg'),fg=color,font=('Segoe UI',size,'bold' if bold else 'normal'))

    def card(self,parent,title,value,hint):
        f=tk.Frame(parent,bg=PANEL,highlightbackground=BORDER,highlightthickness=1)
        self.label(f,title.upper(),9,MUTED,True).pack(anchor='w',padx=14,pady=(12,4))
        v=self.label(f,value,21,TEXT,True); v.pack(anchor='w',padx=14)
        self.label(f,hint,9,MUTED).pack(anchor='w',padx=14,pady=(4,10))
        return f,v

    def _build(self):
        head=tk.Frame(self.root,bg=BG); head.pack(fill='x',padx=26,pady=(20,12))
        tk.Label(head,text='ECOPULSE',bg=BG,fg=GREEN,font=('Segoe UI',22,'bold')).pack(side='left')
        self.clock=self.label(head,'STARTING…',9,MUTED,True); self.clock.pack(side='right')
        hero=tk.Frame(self.root,bg=PANEL,highlightbackground=BORDER,highlightthickness=1); hero.pack(fill='x',padx=26,pady=8)
        self.label(hero,'LIVE ESTIMATED POWER',10,MUTED,True).pack(anchor='w',padx=20,pady=(16,0))
        row=tk.Frame(hero,bg=PANEL); row.pack(anchor='w',padx=20,pady=(0,12))
        self.watts=tk.Label(row,text='—',bg=PANEL,fg=GREEN,font=('Segoe UI',52,'bold')); self.watts.pack(side='left')
        tk.Label(row,text='W',bg=PANEL,fg=MUTED,font=('Segoe UI',18,'bold')).pack(side='left',pady=(18,0),padx=8)
        self.source=self.label(hero,'Software estimate based on CPU and RAM activity',9,MUTED); self.source.pack(anchor='w',padx=20,pady=(0,14))
        cards=tk.Frame(self.root,bg=BG); cards.pack(fill='x',padx=26,pady=10)
        self.cpu_f,self.cpu=self.card(cards,'CPU','—','Utilization'); self.ram_f,self.ram=self.card(cards,'RAM','—','Utilization')
        self.energy_f,self.energy=self.card(cards,'Session energy','0.00000 Wh','Estimated energy'); self.carbon_f,self.carbon=self.card(cards,'Carbon','Disabled','Needs local grid factor')
        for f in (self.cpu_f,self.ram_f,self.energy_f,self.carbon_f): f.pack(side='left',fill='both',expand=True,padx=(0,8),ipady=3)
        middle=tk.Frame(self.root,bg=BG); middle.pack(fill='both',expand=True,padx=26,pady=8)
        graph=tk.Frame(middle,bg=PANEL,highlightbackground=BORDER,highlightthickness=1); graph.pack(side='left',fill='both',expand=True,padx=(0,8))
        self.label(graph,'POWER HISTORY — LAST SAMPLES',9,MUTED,True).pack(anchor='w',padx=14,pady=10)
        self.chart=tk.Canvas(graph,bg=PANEL,highlightthickness=0,height=190); self.chart.pack(fill='both',expand=True,padx=10,pady=8); self.chart.bind('<Configure>',lambda e:self.draw_chart())
        proc=tk.Frame(middle,bg=PANEL,width=270,highlightbackground=BORDER,highlightthickness=1); proc.pack(side='right',fill='y'); proc.pack_propagate(False)
        self.label(proc,'ACTIVE PROCESSES',9,MUTED,True).pack(anchor='w',padx=14,pady=10)
        self.process=tk.Text(proc,bg=PANEL,fg=TEXT,bd=0,font=('Consolas',9),state='disabled'); self.process.pack(fill='both',expand=True,padx=12,pady=4)
        foot=tk.Frame(self.root,bg=BG); foot.pack(fill='x',padx=26,pady=(6,18))
        self.label(foot,'Software estimate only — not a physical power meter.',9,MUTED).pack(side='left')
        self.pause=tk.Button(foot,text='Pause',command=self.toggle,bg=ALT,fg=TEXT,relief='flat',padx=14,pady=7); self.pause.pack(side='right')
        tk.Button(foot,text='Reset session',command=self.reset,bg=ALT,fg=TEXT,relief='flat',padx=14,pady=7).pack(side='right',padx=8)

    def _clock(self):
        self.clock.config(text=datetime.now().strftime('%d/%m/%Y  •  %H:%M:%S')); self.root.after(1000,self._clock)

    def _poll(self):
        try:
            while True:
                ev=self.engine.events.get_nowait()
                if ev['type']=='sample': self.update(ev['data'])
                elif ev['type']=='error': self.source.config(text='Monitoring error: '+ev['message'][:90],fg=AMBER)
        except Exception: pass
        self.root.after(120,self._poll)

    def update(self,d):
        self.watts.config(text=f"{d['watts']:.1f}"); self.cpu.config(text=f"{d['cpu_percent']:.1f}%"); self.ram.config(text=f"{d['ram_percent']:.1f}%")
        self.energy.config(text=f"{d['total_wh']:.5f} Wh")
        self.carbon.config(text='Disabled' if d['total_co2_g'] is None else f"{d['total_co2_g']:.6f} g")
        self.source.config(text=d['source']+' • refresh ~1 s')
        self.history=(self.history+[d['watts']])[-60:]; self.draw_chart()
        self.process.config(state='normal'); self.process.delete('1.0','end')
        for p in d['processes']: self.process.insert('end',f"{p['name'][:25]}\n  CPU {p['cpu']:.1f}% | RAM {p['ram']:.1f}%\n\n")
        if not d['processes']: self.process.insert('end','No notable process activity.')
        self.process.config(state='disabled')

    def draw_chart(self):
        c=self.chart; c.delete('all'); w=max(100,c.winfo_width()); h=max(80,c.winfo_height()); pad=18
        for i in range(4):
            y=pad+i*(h-2*pad)/3; c.create_line(pad,y,w-pad,y,fill=BORDER,dash=(2,4))
        if len(self.history)<2:
            c.create_text(w/2,h/2,text='Collecting samples…',fill=MUTED); return
        top=max(10,max(self.history)*1.2); pts=[]
        for i,val in enumerate(self.history): pts.extend((pad+i*(w-2*pad)/(len(self.history)-1),h-pad-val/top*(h-2*pad)))
        c.create_line(*pts,fill=GREEN,width=2,smooth=True); c.create_text(w-pad,pad-3,text=f'{top:.0f} W',fill=MUTED,anchor='e')

    def toggle(self):
        self.paused=not self.paused; self.engine.set_paused(self.paused); self.pause.config(text='Resume' if self.paused else 'Pause')

    def reset(self):
        self.engine.reset_session(); self.energy.config(text='0.00000 Wh'); self.history=[]; self.draw_chart()

    def close(self): self.engine.stop(); self.root.destroy()

def main():
    root=tk.Tk(); EcoPulseApp(root); root.mainloop()
