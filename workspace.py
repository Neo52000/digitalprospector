"""Onglets métier de l'application locale."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from crm import initialize, create_campaign, add_lead, update_status, due, STATUSES
from web_intelligence import audit
from email_intelligence import draft

def attach(notebook, db, selected):
    initialize(db)
    campaigns=ttk.Frame(notebook,padding=12)
    notebook.add(campaigns,text="Campagnes et relances")
    name=tk.StringVar()
    choice=tk.StringVar()
    status=tk.StringVar(value="nouveau")
    date=tk.StringVar()
    ttk.Entry(campaigns,textvariable=name).pack(fill="x")
    combo=ttk.Combobox(campaigns,textvariable=choice,state="readonly")
    mapping={}
    def refresh():
        mapping.clear()
        mapping.update({r["name"]:r["id"] for r in db.execute("SELECT * FROM campaigns ORDER BY name")})
        combo["values"]=list(mapping)
        if choice.get() not in mapping:
            choice.set(next(iter(mapping),""))
        listing.delete(0,"end")
        for r in due(db):
            listing.insert("end",f'{r["next_action"]} | {r["campaign"]} | {r["name"]}')
    def action(fn):
        try:
            fn()
            refresh()
        except Exception as exc:
            messagebox.showerror("Opération",str(exc))
    ttk.Button(campaigns,text="Créer une campagne",command=lambda:action(lambda:create_campaign(db,name.get()))).pack()
    combo.pack(fill="x")
    ttk.Button(campaigns,text="Ajouter les prospects sélectionnés",command=lambda:action(lambda:[add_lead(db,mapping[choice.get()],s) for s in selected()])).pack()
    ttk.Combobox(campaigns,textvariable=status,values=STATUSES,state="readonly").pack()
    ttk.Label(campaigns,text="Date de relance (AAAA-MM-JJ)").pack()
    ttk.Entry(campaigns,textvariable=date).pack()
    ttk.Button(campaigns,text="Mettre à jour la sélection",command=lambda:action(lambda:[update_status(db,mapping[choice.get()],s,status.get(),date.get() or None) for s in selected()])).pack()
    ttk.Label(campaigns,text="Relances échues").pack()
    listing=tk.Listbox(campaigns)
    listing.pack(fill="both",expand=True)
    ttk.Button(campaigns,text="Actualiser",command=refresh).pack()
    refresh()
    web=ttk.Frame(notebook,padding=12)
    notebook.add(web,text="Audit HTML")
    url=tk.StringVar(value="https://")
    ttk.Entry(web,textvariable=url).pack(fill="x")
    result=tk.Text(web,height=15)
    def inspect():
        path=filedialog.askopenfilename(filetypes=[("HTML","*.html *.htm")])
        if not path:
            return
        try:
            with Path(path).open("r",encoding="utf-8",errors="replace") as f:
                report=audit(f.read(2_000_001),url.get())
            result.delete("1.0","end")
            result.insert("end",report["scope"]+"\n")
            for key,ok in report["checks"].items():
                result.insert("end",f"{key}: {'OK' if ok else 'À vérifier'}\n")
        except Exception as exc:
            messagebox.showerror("Audit",str(exc))
    ttk.Button(web,text="Analyser un fichier HTML",command=inspect).pack()
    result.pack(fill="both",expand=True)
    mail=ttk.Frame(notebook,padding=12)
    notebook.add(mail,text="Brouillons commerciaux")
    fields=[]
    for label in ("Entreprise","Expéditeur","Offre","Pertinence professionnelle","Mention d'opposition"):
        ttk.Label(mail,text=label).pack(anchor="w")
        v=tk.StringVar()
        fields.append(v)
        ttk.Entry(mail,textvariable=v).pack(fill="x")
    output=tk.Text(mail,height=12)
    def generate():
        try:
            r=draft(*(v.get() for v in fields))
            output.delete("1.0","end")
            output.insert("end",r["subject"]+"\n\n"+r["body"])
        except ValueError as exc:
            messagebox.showerror("Brouillon",str(exc))
    ttk.Button(mail,text="Générer (sans envoi)",command=generate).pack()
    output.pack(fill="both",expand=True)

    from watchtower import health, backup
    dashboard=ttk.Frame(notebook,padding=12)
    notebook.insert(0,dashboard,text="Tableau de bord")
    summary=tk.StringVar()
    ttk.Label(dashboard,textvariable=summary,justify="left").pack(anchor="w")
    def update_dashboard():
        h=health(db)
        summary.set("\n".join(f"{k}: {v}" for k,v in h.items()))
    def backup_dialog():
        path=filedialog.asksaveasfilename(defaultextension=".sqlite3",filetypes=[("SQLite","*.sqlite3")])
        if path:
            try:
                backup(db,path)
                messagebox.showinfo("Sauvegarde","Sauvegarde vérifiée")
            except Exception as exc:
                messagebox.showerror("Sauvegarde",str(exc))
    ttk.Button(dashboard,text="Actualiser les indicateurs",command=update_dashboard).pack(anchor="w")
    ttk.Button(dashboard,text="Sauvegarder la base",command=backup_dialog).pack(anchor="w")
    update_dashboard()
